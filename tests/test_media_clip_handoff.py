"""Cross-stage regressions for the optional v0.2 single-cut exchange."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from validate_media_contracts import Document, release_ready, validate


@pytest.fixture
def exchange(tmp_path: Path) -> tuple[Document, Document, Document]:
    clip = json.loads((ROOT / 'examples/media/synthetic-cut.json').read_text())
    assets = []
    for asset_id, file, duration in [(clip['source_asset_id'], 'source.mp4', 800),
                                     (clip['output_asset_id'], 'clip.mp4', 400)]:
        assets.append({'asset_id': asset_id, 'path': file, 'duration_ms': duration, 'role': 'video',
                       'dimensions': {'width': 64, 'height': 64}, 'format': 'mp4', 'alpha': False,
                       'source': 'synthetic', 'license': 'original', 'model': None,
                       'version': '1', 'status': 'draft'})
    refs = [{key: asset[key] for key in ('path', 'source', 'version', 'status')} for asset in assets]
    checks = [
        {'check': 'duration', 'status': 'pass', 'evidence': 'probe.json', 'required': True},
        {'check': 'review', 'status': 'unknown', 'evidence': 'awaiting review', 'required': True},
    ]
    evidence = b'{"duration_ms":400}'
    (tmp_path / 'probe.json').write_bytes(evidence)
    checks[0]['evidence_sha256'] = hashlib.sha256(evidence).hexdigest()
    ids = {'project_id': 'demo', 'run_id': 'run'}
    handoff = {**ids, 'skill_version': '0.2.0', 'clip': clip, 'input_refs': refs[:1],
               'outputs': refs[1:], 'checks': checks, 'blockers': ['pending review']}
    qa = {'subject': {**ids, 'asset_id': clip['output_asset_id'], 'version': '1'},
          'checks': [{**checks[0], 'file': 'clip.mp4', 'expected': 400, 'actual': 400},
                     {**checks[1], 'file': 'clip.mp4', 'expected': 'legible', 'actual': None}]}
    return handoff, {'assets': assets}, qa


def test_adjacent_clip_local_cues_and_unknown(exchange: tuple, tmp_path: Path) -> None:
    handoff, assets, qa = exchange
    handoff['checks'].reverse()
    assert validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)
    assert not release_ready(handoff['checks'])


@pytest.mark.parametrize(('start', 'end'), [(200, 200), (600, 200), (401, 801), (-1, 399), (False, 400), ('0', 400)])
def test_malformed_cut(exchange: tuple, tmp_path: Path, start: object, end: object) -> None:
    handoff, assets, qa = exchange
    handoff['clip'].update(start_ms=start, end_ms=end)
    with pytest.raises((ValueError, ValidationError)):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


@pytest.mark.parametrize(('index', 'start', 'end'), [(1, 199, 300), (1, 0, 100), (0, 20, 20),
                                                      (1, 350, 300), (1, 300, 401), (0, -1, 10)])
def test_malformed_cues(exchange: tuple, tmp_path: Path, index: int, start: int, end: int) -> None:
    handoff, assets, qa = exchange
    handoff['clip']['cues'][index].update(start_ms=start, end_ms=end)
    with pytest.raises((ValueError, ValidationError)):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


@pytest.mark.parametrize('cues', [[], [{'start_ms': 10, 'end_ms': 390, 'text': 'gap'}]])
def test_source_boundary_and_optional_cues(exchange: tuple, tmp_path: Path, cues: list) -> None:
    handoff, assets, qa = exchange
    handoff['clip'].update(start_ms=400, end_ms=800, cues=cues)
    assert validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


def test_context_is_required(exchange: tuple) -> None:
    handoff, assets, qa = exchange
    for context in [{}, {'assets': assets}, {'qa': qa}]:
        with pytest.raises(ValueError, match='both --assets and --qa'):
            validate('handoff', handoff, **context)


@pytest.mark.parametrize(('key', 'value'), [('source_asset_id', 'absent'), ('output_asset_id', 'absent')])
def test_unresolved_assets(exchange: tuple, tmp_path: Path, key: str, value: str) -> None:
    handoff, assets, qa = exchange
    handoff['clip'][key] = value
    with pytest.raises(ValueError, match='missing asset'):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


@pytest.mark.parametrize(('key', 'value'), [('path', 'stale.mp4'), ('version', '2'), ('status', 'missing')])
def test_stale_handoff_ref(exchange: tuple, tmp_path: Path, key: str, value: str) -> None:
    handoff, assets, qa = exchange
    handoff['input_refs'][0][key] = value
    with pytest.raises(ValueError, match='matching path and version'):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


def test_duration_disagreement(exchange: tuple, tmp_path: Path) -> None:
    handoff, assets, qa = exchange
    assets['assets'][1]['duration_ms'] += 1
    with pytest.raises(ValueError, match='length of the cut'):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


@pytest.mark.parametrize('key', ['project_id', 'run_id', 'asset_id', 'version'])
def test_stale_qa(exchange: tuple, tmp_path: Path, key: str) -> None:
    handoff, assets, qa = exchange
    qa['subject'][key] = 'other'
    with pytest.raises(ValueError, match='QA must match'):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


@pytest.mark.parametrize('field', ['status', 'evidence', 'required', 'omit', 'duplicate'])
def test_handoff_cannot_rewrite_or_drop_qa(exchange: tuple, tmp_path: Path, field: str) -> None:
    handoff, assets, qa = exchange
    if field == 'omit':
        handoff['checks'].pop()
    elif field == 'duplicate':
        handoff['checks'].append(handoff['checks'][0])
    else:
        handoff['checks'][1][field] = {'status': 'pass', 'evidence': 'probe.json', 'required': False}[field]
    with pytest.raises(ValueError, match='preserve all'):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


@pytest.mark.parametrize(('status', 'actual'), [('pass', None), ('fail', None), ('unknown', 0), ('not_applicable', True)])
def test_measured_and_unknown_states(exchange: tuple, tmp_path: Path, status: str, actual: object) -> None:
    qa = exchange[2]
    qa['checks'][0].update(status=status, actual=actual)
    with pytest.raises(ValueError, match='actual'):
        validate('qa', qa, evidence_root=tmp_path)


@pytest.mark.parametrize('reference', ['missing.json', 'empty.json', '../probe.json', '/probe.json', ' '])
def test_invalid_evidence(exchange: tuple, tmp_path: Path, reference: str) -> None:
    qa = exchange[2]
    (tmp_path / 'empty.json').touch()
    qa['checks'][0]['evidence'] = reference
    with pytest.raises(ValueError, match='evidence'):
        validate('qa', qa, evidence_root=tmp_path)


def test_evidence_symlink_escape(exchange: tuple, tmp_path: Path) -> None:
    root = tmp_path / 'qa'
    root.mkdir()
    (root / 'probe.json').symlink_to(tmp_path / 'probe.json')
    with pytest.raises(ValueError, match='out-of-directory'):
        validate('qa', exchange[2], evidence_root=root)


def test_evidence_replaced_after_measurement(exchange: tuple, tmp_path: Path) -> None:
    handoff, assets, qa = exchange
    (tmp_path / 'probe.json').write_text('{"duration_ms":500}')
    with pytest.raises(ValueError, match='mismatched evidence SHA-256'):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


def test_handoff_must_pin_measured_evidence(exchange: tuple, tmp_path: Path) -> None:
    handoff, assets, qa = exchange
    del handoff['checks'][0]['evidence_sha256']
    with pytest.raises(ValueError, match='preserve all'):
        validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)


def test_measured_failure_and_legacy_qa(exchange: tuple, tmp_path: Path) -> None:
    handoff, assets, qa = exchange
    qa['checks'][0].update(status='fail', actual=0)
    handoff['checks'][0]['status'] = 'fail'
    assert validate('handoff', handoff, assets=assets, qa=qa, evidence_root=tmp_path)
    assert not release_ready(handoff['checks'])
    legacy = {'checks': [{**qa['checks'][0], 'actual': 400, 'status': 'pass', 'evidence': 'ffprobe fixture'}]}
    del legacy['checks'][0]['evidence_sha256']
    assert validate('qa', legacy) and release_ready(legacy['checks'])


def test_cli_rejects_malformed_json(tmp_path: Path) -> None:
    fixture = tmp_path / 'broken.json'
    fixture.write_text('{"checks": [')
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/validate_media_contracts.py'), 'qa', str(fixture)],
                            text=True, capture_output=True)
    assert result.returncode == 1
    assert 'Invalid contract' in result.stderr and 'Traceback' not in result.stderr
