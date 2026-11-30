import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def pack_and_checkout(tmp_path: Path) -> tuple[Path, Path]:
    source = tmp_path / 'pack'
    target = tmp_path / 'checkout'
    target.mkdir()
    (target / 'skills.json').write_text('{"skills": []}\n', encoding='utf-8')
    registry = json.loads((ROOT / 'skills.json').read_text(encoding='utf-8'))
    candidates = [
        entry for entry in registry['skills']
        if {'media', 'candidate'} <= set(entry.get('tags', []))
    ]
    paths = [Path(entry[key]) for entry in candidates for key in ('manifest', 'instruction_file')]
    paths += [path.relative_to(ROOT) for path in (ROOT / 'schemas').glob('media-*.schema.json')]
    paths += [
        Path('scripts/smoke_media_fixture.py'),
        Path('scripts/validate_media_contracts.py'),
        Path('tests/test_media_contracts.py'),
        Path('tests/test_media_clip_handoff.py'),
        Path('examples/media/synthetic-cut.json'),
    ]
    for path in paths:
        (source / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, source / path)
    (source / 'registry-additions.json').write_text(
        json.dumps({'pack_version': '0.2.0', 'skills': candidates}), encoding='utf-8'
    )
    return source, target


def run_import(source: Path, target: Path, *flags: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / 'scripts/import_media_pack.py'), str(target),
         '--source', str(source), *flags],
        capture_output=True,
        text=True,
        check=False,
    )


def test_dry_run_apply_and_reimport(pack_and_checkout: tuple[Path, Path]) -> None:
    source, target = pack_and_checkout
    dry_run = run_import(source, target)
    assert dry_run.returncode == 0, dry_run.stderr
    assert list(target.iterdir()) == [target / 'skills.json']
    applied = run_import(source, target, '--apply')
    assert applied.returncode == 0, applied.stderr
    registry = (target / 'skills.json').read_bytes()
    assert json.loads(registry)['skills'] == json.loads((source / 'registry-additions.json').read_bytes())['skills']
    for file in source.rglob('*'):
        if file.is_file() and file.name != 'registry-additions.json':
            assert (target / file.relative_to(source)).read_bytes() == file.read_bytes()
    repeated = run_import(source, target, '--apply')
    assert repeated.returncode == 1
    assert 'Duplicate skill IDs' in repeated.stderr
    assert (target / 'skills.json').read_bytes() == registry


def test_duplicate_batch_is_rejected_before_writes(pack_and_checkout: tuple[Path, Path]) -> None:
    source, target = pack_and_checkout
    additions = source / 'registry-additions.json'
    registry = json.loads(additions.read_bytes())
    registry['skills'][-1] = registry['skills'][0]
    additions.write_text(json.dumps(registry), encoding='utf-8')
    result = run_import(source, target, '--apply')
    assert result.returncode == 1
    assert 'Duplicate skill IDs' in result.stderr
    assert list(target.iterdir()) == [target / 'skills.json']
