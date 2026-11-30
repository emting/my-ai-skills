#!/usr/bin/env python3
"""Import an extracted v0.1 or v0.2 candidate Media Skills Pack into a skills checkout."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

SUPPORT_FILES = [
    Path('schemas/media-assets.schema.json'),
    Path('schemas/media-handoff.schema.json'),
    Path('schemas/media-qa.schema.json'),
    Path('schemas/media-storyboard.schema.json'),
    Path('scripts/validate_media_contracts.py'),
    Path('scripts/smoke_media_fixture.py'),
    Path('tests/test_media_contracts.py'),
]

CLIP_SKILLS = {'video-analyzer', 'podcast-clipper', 'media-qa'}
CLIP_SUPPORT_FILES = [
    Path('examples/media/synthetic-cut.json'),
    Path('tests/test_media_clip_handoff.py'),
]


def checked_path(root: Path, relative: Path) -> Path:
    """Reject symlink components before reading or writing a pack path."""
    for part in relative.parts:
        root /= part
        if root.is_symlink():
            raise ValueError(f'Symlink is not supported: {relative}')
    return root


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def build_plan(source: Path, repo: Path) -> tuple[dict, dict[Path, bytes]]:
    """Validate candidate metadata and load only the files to be imported."""
    registry = read_json(checked_path(repo, Path('skills.json')))
    pack = read_json(checked_path(source, Path('registry-additions.json')))
    version = pack.get('pack_version', '0.1.0')
    if version not in ('0.1.0', '0.2.0'):
        raise ValueError(f'Unsupported media pack version: {version!r}')
    additions = pack['skills']
    ids = [entry['id'] for entry in registry['skills'] + additions]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate skill IDs: stop; review existing package.')
    if len(additions) != 11:
        raise ValueError('Media Skills Pack must contain 11 candidates.')
    if version == '0.2.0' and not CLIP_SKILLS <= {entry['id'] for entry in additions}:
        raise ValueError('Missing v0.2 clip handoff candidates.')

    files = {}
    for entry in additions:
        skill_id = entry['id']
        if not re.fullmatch(r'[a-z0-9_-]+', skill_id):
            raise ValueError(f'Invalid skill ID: {skill_id!r}')
        folder = Path('custom_skills') / skill_id
        instruction = folder / 'SKILL.md'
        manifest_path = folder / 'manifest.json'
        if checked_path(repo, folder).exists():
            raise ValueError(f'Existing destination package: {folder}')
        if (
            entry['manifest'] != manifest_path.as_posix()
            or entry['instruction_file'] != instruction.as_posix()
            or entry['entrypoint'] != instruction.as_posix()
            or entry['location'] != folder.as_posix() + '/'
            or 'recommendation' in entry
            or not {'media', 'candidate', 'instruction-only'} <= set(entry['tags'])
            or entry['activation_policy'] != 'explicit_request'
        ):
            raise ValueError(f'Invalid registry entry for candidate: {skill_id}')
        manifest = read_json(checked_path(source, manifest_path))
        instruction_bytes = checked_path(source, instruction).read_bytes()
        if (
            any(manifest[key] != entry[key] for key in ('id', 'name', 'description', 'runtime', 'risk_level', 'activation_policy'))
            or manifest['entrypoint'] != 'SKILL.md'
            or manifest['runtime'] != 'instruction_only'
            or manifest['version'] != (version if skill_id in CLIP_SKILLS else '0.1.0')
            or manifest['source']['status'] != 'candidate_unverified'
            or manifest['source']['sha256'] != hashlib.sha256(instruction_bytes).hexdigest()
        ):
            raise ValueError(f'Invalid manifest or instruction hash: {skill_id}')
        files[instruction] = instruction_bytes
        files[manifest_path] = checked_path(source, manifest_path).read_bytes()

    for relative in SUPPORT_FILES + (CLIP_SUPPORT_FILES if version == '0.2.0' else []):
        if checked_path(repo, relative).exists():
            raise ValueError(f'Existing destination path: {relative}')
        files[relative] = checked_path(source, relative).read_bytes()
    registry['skills'].extend(additions)
    return registry, files


def apply_plan(repo: Path, registry: dict, files: dict[Path, bytes]) -> None:
    """Write new files exclusively and replace the registry after they succeed."""
    registry_path = repo / 'skills.json'
    created_files = []
    created_dirs = []
    try:
        with NamedTemporaryFile(dir=repo, mode='w', encoding='utf-8', delete=False) as output:
            pending_registry = Path(output.name)
            created_files.append(pending_registry)
            json.dump(registry, output, ensure_ascii=False, indent=2)
            output.write('\n')
        pending_registry.chmod(registry_path.stat().st_mode & 0o777)
        for relative, content in files.items():
            destination = checked_path(repo, relative)
            for parent in reversed(destination.parents):
                if parent.is_relative_to(repo) and not parent.exists():
                    parent.mkdir()
                    created_dirs.append(parent)
            with destination.open('xb') as output:
                created_files.append(destination)
                output.write(content)
        pending_registry.replace(registry_path)
    except OSError:
        for path in reversed(created_files):
            path.unlink()
        for path in reversed(created_dirs):
            path.rmdir()
        raise


def main() -> None:
    """Parse arguments and run the import or its dry-run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path, help='Destination checkout')
    parser.add_argument('--source', type=Path, required=True, help='Extracted pack directory')
    parser.add_argument('--apply', action='store_true', help='Write the import; default is dry-run')
    args = parser.parse_args()
    try:
        repo = args.repo.resolve(strict=True)
        registry, files = build_plan(args.source.resolve(strict=True), repo)
        print(f'{len(files)} files; registry append; apply={args.apply}')
        if args.apply:
            apply_plan(repo, registry, files)
            print('Imported; run repository validation.')
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Import stopped: {error}\n')


if __name__ == '__main__':
    main()
