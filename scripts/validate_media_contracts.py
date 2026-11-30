#!/usr/bin/env python3
"""Validate local media contracts and the evidence carried by clip handoffs."""

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1]
KINDS = ('handoff', 'storyboard', 'assets', 'qa')
Document = dict[str, Any]


def read_json(path: Path) -> Document:
    return json.loads(path.read_text(encoding='utf-8'))


def validate_storyboard(board: Document) -> None:
    previous_end = 0
    seen = set()
    for shot in board['shots']:
        if shot['shot_id'] in seen or shot['start_ms'] != previous_end or shot['end_ms'] <= previous_end:
            raise ValueError('duplicate shot ID, gap, overlap, or nonpositive duration')
        previous_end = shot['end_ms']
        seen.add(shot['shot_id'])
    if previous_end != board['duration_ms']:
        raise ValueError('storyboard duration mismatch')


def evidence_digest(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def validate_evidence_file(reference: str, digest: str | None, root: Path | None) -> None:
    path = Path(reference)
    if root is None or path.is_absolute() or '..' in path.parts:
        raise ValueError(f'expected local evidence relative to the QA directory: {reference!r}')
    directory = root.resolve()
    evidence = (directory / path).resolve()
    if not evidence.is_relative_to(directory) or not evidence.is_file() or evidence.stat().st_size == 0:
        raise ValueError(f'missing, empty, or out-of-directory evidence: {reference!r}')
    if digest is None or evidence_digest(evidence) != digest:
        raise ValueError(f'missing or mismatched evidence SHA-256: {reference!r}')


def validate_scoped_qa(report: Document, evidence_root: Path | None) -> None:
    checks = report['checks']
    if len({item['file'] for item in checks}) != 1:
        raise ValueError('scoped QA checks must name one output file')
    if len({item['check'] for item in checks}) != len(checks):
        raise ValueError('duplicate scoped QA check')
    for item in checks:
        if item['status'] in ('pass', 'fail'):
            if item['actual'] is None or not item['evidence'].strip():
                raise ValueError(f"{item['check']}: measured result requires actual and evidence")
            validate_evidence_file(item['evidence'], item.get('evidence_sha256'), evidence_root)
        elif item['actual'] is not None:
            raise ValueError(f"{item['check']}: unknown or not_applicable requires null actual")
        elif 'evidence_sha256' in item:
            raise ValueError(f"{item['check']}: only measured results carry an evidence digest")


def handoff_check(row: Document) -> Document:
    fields = ('check', 'status', 'evidence', 'required', 'evidence_sha256')
    return {key: row[key] for key in fields if key in row}


def resolve_asset(asset_id: str, catalog: Document, refs: list[Document]) -> Document:
    asset = catalog.get(asset_id)
    if asset is None or 'duration_ms' not in asset:
        raise ValueError(f'{asset_id}: missing asset or measured duration')
    matches = [ref for ref in refs if ref['path'] == asset['path'] and ref['version'] == asset['version']]
    if len(matches) != 1 or matches[0]['status'] in ('blocked', 'missing') or asset['status'] in ('blocked', 'missing'):
        raise ValueError(f'{asset_id}: expected one available handoff reference matching path and version')
    return asset


def validate_clip_times(clip: Document, source_ms: int, output_ms: int) -> None:
    start, end = clip['start_ms'], clip['end_ms']
    if not 0 <= start < end <= source_ms:
        raise ValueError('clip range must lie within source duration')
    if output_ms != end - start:
        raise ValueError('output duration must equal the length of the cut')
    previous_end = 0
    for index, cue in enumerate(clip['cues']):
        if not previous_end <= cue['start_ms'] < cue['end_ms'] <= output_ms:
            raise ValueError(f'cue {index + 1}: reversed, empty, overlapping, or outside clip duration')
        previous_end = cue['end_ms']


def validate_clip_handoff(handoff: Document, assets: Document, qa: Document, evidence_root: Path | None) -> None:
    validate('assets', assets)
    validate('qa', qa, evidence_root=evidence_root)
    catalog = {asset['asset_id']: asset for asset in assets['assets']}
    clip = handoff['clip']
    source = resolve_asset(clip['source_asset_id'], catalog, handoff['input_refs'])
    output = resolve_asset(clip['output_asset_id'], catalog, handoff['outputs'])
    if source['path'] == output['path']:
        raise ValueError('source and clip must have distinct paths')
    validate_clip_times(clip, source['duration_ms'], output['duration_ms'])

    subject = {'project_id': handoff['project_id'], 'run_id': handoff['run_id'],
               'asset_id': output['asset_id'], 'version': output['version']}
    if qa.get('subject') != subject or any(item['file'] != output['path'] for item in qa['checks']):
        raise ValueError('QA must match the handoff project, run, output asset, version and file')

    # 可調整交接順序，但每項 QA 結果、證據與必檢標記都要完整保留。
    expected = [handoff_check(row) for row in qa['checks']]
    if sorted(handoff['checks'], key=lambda row: row['check']) != sorted(expected, key=lambda row: row['check']):
        raise ValueError('handoff checks must preserve all scoped QA results, evidence and required flags')


def validate(kind: str, data: Document, *, assets: Document | None = None,
             qa: Document | None = None, evidence_root: Path | None = None) -> bool:
    """Validate one contract. Clip handoffs also require their asset catalog and QA report."""
    if kind not in KINDS:
        raise ValueError(f'unsupported media contract: {kind}')
    schema = read_json(ROOT / 'schemas' / f'media-{kind}.schema.json')
    Draft202012Validator(schema).validate(data)
    if kind == 'storyboard':
        validate_storyboard(data)
    if kind == 'assets':
        ids = [asset['asset_id'] for asset in data['assets']]
        if len(set(ids)) != len(ids):
            raise ValueError('duplicate asset ID')
    if kind in ('handoff', 'qa'):
        for check in data['checks']:
            if check['status'] == 'pass' and not check['evidence'].strip():
                raise ValueError('pass requires evidence')
            if 'evidence_sha256' in check and 'subject' not in data and 'clip' not in data:
                raise ValueError('evidence digest requires a scoped QA report or clip handoff')
    if kind == 'qa' and 'subject' in data:
        validate_scoped_qa(data, evidence_root)
    if kind == 'handoff' and 'clip' in data:
        if assets is None or qa is None:
            raise ValueError('clip handoff requires both --assets and --qa')
        validate_clip_handoff(data, assets, qa, evidence_root)
    elif assets is not None or qa is not None:
        raise ValueError('--assets and --qa apply only to a handoff containing clip')
    return True


def release_ready(checks: list[Document]) -> bool:
    """Return the v0.1 required-check result for previously validated checks."""
    required = [check for check in checks if check['required']]
    return bool(required) and all(check['status'] == 'pass' and check['evidence'].strip() for check in required)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=KINDS)
    parser.add_argument('file', type=Path)
    parser.add_argument('--assets', type=Path, help='Asset manifest for a clip handoff')
    parser.add_argument('--qa', type=Path, help='Scoped QA report for a clip handoff')
    args = parser.parse_args()
    try:
        validate(args.kind, read_json(args.file),
                 assets=read_json(args.assets) if args.assets else None,
                 qa=read_json(args.qa) if args.qa else None,
                 evidence_root=(args.qa or args.file).parent)
    except ValidationError as exc:
        parser.exit(1, f'Invalid contract at {exc.json_path}: {exc.message}\n')
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Invalid contract: {exc}\n')
    print('Contract valid; this is not a media or publication approval.')


if __name__ == '__main__':
    main()
