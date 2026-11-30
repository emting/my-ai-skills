#!/usr/bin/env python3
"""Build a synthetic cut and verify its subtitle stream, media and QA handoff."""

import argparse
import json
import shutil
import subprocess
import tempfile
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from validate_media_contracts import Document, ROOT, evidence_digest, handoff_check, read_json, release_ready, validate

EXAMPLE = ROOT / 'examples' / 'media' / 'synthetic-cut.json'


def run(*args: str) -> str:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f'{args[0]} exited {result.returncode}: {result.stderr.strip()}')
    return result.stdout


def write_json(path: Path, value: Document) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def make_source(root: Path) -> None:
    sheet = Image.new('RGBA', (256, 64))
    for index in range(4):
        frame = Image.new('RGBA', (64, 64))
        x = 8 + index * 8
        ImageDraw.Draw(frame).rectangle((x, 20, x + 15, 35), fill=(30, 120, 200, 255))
        sheet.paste(frame, (index * 64, 0))
    sheet.save(root / 'sheet.png')
    frames = [sheet.crop((i * 64, 0, (i + 1) * 64, 64)) for i in range(4)]
    for index, frame in enumerate(frames):
        assert frame.size == (64, 64) and frame.getpixel((0, 0))[3] == 0
        frame.save(root / f'frame{index}.png')
    frames[0].save(root / 'motion.gif', save_all=True, append_images=frames[1:], duration=200,
                   loop=0, disposal=2)
    with Image.open(root / 'motion.gif') as gif:
        assert gif.n_frames == 4 and gif.info['loop'] == 0
    run('ffmpeg', '-v', 'error', '-framerate', '5', '-i', str(root / 'frame%d.png'),
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(root / 'source.mp4'))


def srt_timestamp(milliseconds: int) -> str:
    seconds, ms = divmod(milliseconds, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def render_cut(root: Path, clip: Document) -> str:
    blocks = []
    for index, cue in enumerate(clip['cues'], 1):
        timing = f"{srt_timestamp(cue['start_ms'])} --> {srt_timestamp(cue['end_ms'])}"
        blocks.append(f"{index}\n{timing}\n{cue['text']}")
    subtitles = '\n\n'.join(blocks)
    (root / 'captions.srt').write_text(subtitles + '\n', encoding='utf-8')
    run('ffmpeg', '-v', 'error', '-ss', f"{clip['start_ms'] / 1000:.3f}",
        '-i', str(root / 'source.mp4'), '-i', str(root / 'captions.srt'),
        '-t', f"{(clip['end_ms'] - clip['start_ms']) / 1000:.3f}",
        '-map', '0:v:0', '-map', '1:s:0', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
        '-c:s', 'mov_text', str(root / 'clip.mp4'))
    run('ffmpeg', '-v', 'error', '-xerror', '-i', str(root / 'clip.mp4'), '-map', '0:v:0',
        '-f', 'framemd5', str(root / 'clip.framemd5'))
    run('ffmpeg', '-v', 'error', '-xerror', '-i', str(root / 'clip.mp4'), '-map', '0:s:0',
        str(root / 'roundtrip.srt'))
    return subtitles


def probe_asset(root: Path, filename: str, asset_id: str, role: str) -> Document:
    metadata = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format',
                              '-of', 'json', str(root / filename)))
    write_json(root / f'{filename}.ffprobe.json', metadata)
    video = next(stream for stream in metadata['streams'] if stream['codec_type'] == 'video')
    return {'asset_id': asset_id, 'role': role, 'path': filename, 'version': '1',
            'dimensions': {'width': video['width'], 'height': video['height']},
            'duration_ms': round(Decimal(metadata['format']['duration']) * 1000),
            'format': 'mp4', 'alpha': False, 'source': 'synthetic squares',
            'license': 'original', 'model': None, 'status': 'draft'}


def handoff_ref(asset: Document) -> Document:
    return {key: asset[key] for key in ('path', 'version', 'source', 'status')}


def verify_cut(root: Path, clip: Document, source: Document, output: Document, subtitles: str) -> Document:
    decoded = (root / 'clip.framemd5').read_text(encoding='utf-8').splitlines()
    frames = sum(bool(line.strip()) and not line.startswith('#') for line in decoded)
    extracted = (root / 'roundtrip.srt').read_text(encoding='utf-8').strip()
    duration = clip['end_ms'] - clip['start_ms']
    observations = [
        ('duration_ms', duration, output['duration_ms'], 'clip.mp4.ffprobe.json'),
        ('dimensions', {'width': 64, 'height': 64}, output['dimensions'], 'clip.mp4.ffprobe.json'),
        ('decoded_frames', 2, frames, 'clip.framemd5'),
        ('subtitle_roundtrip', subtitles, extracted, 'roundtrip.srt'),
    ]
    checks = [{'file': output['path'], 'check': name, 'expected': expected, 'actual': actual,
               'status': 'pass' if expected == actual else 'fail', 'required': True,
               'evidence': evidence, 'evidence_sha256': evidence_digest(root / evidence)}
              for name, expected, actual, evidence in observations]
    checks.append({'file': output['path'], 'check': 'subtitle_visual_review', 'expected': 'legible',
                   'actual': None, 'status': 'unknown', 'evidence': 'Awaiting visual review', 'required': True})
    run_ids = {'project_id': 'synthetic-squares', 'run_id': 'fixture-1'}
    qa = {'subject': {**run_ids, 'asset_id': output['asset_id'], 'version': output['version']}, 'checks': checks}
    assets = {'assets': [source, output]}
    handoff = {**run_ids, 'skill_version': '0.2.0', 'input_refs': [handoff_ref(source)],
               'outputs': [handoff_ref(output)], 'clip': clip, 'next_skill': 'media-qa',
               'checks': [handoff_check(row) for row in checks],
               'blockers': ['Subtitle legibility awaits visual review.']}
    for name, document in [('assets', assets), ('qa', qa), ('handoff', handoff)]:
        write_json(root / f'{name}.json', document)
    validate('handoff', handoff, assets=assets, qa=qa, evidence_root=root)
    if any(row['status'] == 'fail' for row in checks) or release_ready(handoff['checks']):
        raise ValueError(f'unexpected synthetic QA outcome: {checks}')
    return {'fixture': 'synthetic squares', 'sprite_frames': 4, 'gif_frames': 4,
            'source_duration_ms': source['duration_ms'], 'clip_duration_ms': output['duration_ms'],
            'decoded_frames': frames, 'subtitle_cues': len(clip['cues']), 'subtitle_roundtrip': 'pass',
            'decode': 'pass', 'qa_contract': 'pass', 'full_creative_review': 'not performed',
            'audio_asr': 'not tested',
            'handoff_contract': 'pass', 'subtitle_visual_review': 'unknown', 'required_checks_passed': False}


def smoke(root: Path) -> Document:
    clip = read_json(EXAMPLE)
    make_source(root)
    subtitles = render_cut(root, clip)
    source = probe_asset(root, 'source.mp4', clip['source_asset_id'], 'source')
    output = probe_asset(root, 'clip.mp4', clip['output_asset_id'], 'cut')
    return verify_cut(root, clip, source, output, subtitles)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, help='Keep media, reports and proof in a new directory')
    args = parser.parse_args()
    for tool in ('ffmpeg', 'ffprobe'):
        if not shutil.which(tool):
            parser.exit(1, f'{tool} unavailable\n')
    if args.output_dir:
        if args.output_dir.exists():
            parser.exit(1, '--output-dir must be a new directory\n')
        args.output_dir.mkdir(parents=True)
        result = smoke(args.output_dir)
    else:
        with tempfile.TemporaryDirectory() as temporary:
            result = smoke(Path(temporary))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
