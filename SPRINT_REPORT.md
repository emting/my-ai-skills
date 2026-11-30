# Media Skills Pack v0.2 candidate

This offline candidate targets v0.1 commit `984686a8c8628ddf1bc357c243bdacc61a171bbc`. It connects one analyzed source, one constant-speed cut, its subtitles and the QA evidence for that output version. Verification used synthetic geometry, text and silent video.

## Install the candidate patch

Place `media-skills-v0.2.patch` in the root of a separate clean v0.1 checkout. From that checkout run the following command. It applies the candidate to the working tree.

```sh
test "$(git rev-parse HEAD)" = 984686a8c8628ddf1bc357c243bdacc61a171bbc &&
  git apply --check --whitespace=error ./media-skills-v0.2.patch &&
  git apply --whitespace=error ./media-skills-v0.2.patch
```

To roll back a clean application, run `git apply --reverse --check ./media-skills-v0.2.patch && git apply --reverse ./media-skills-v0.2.patch`. Use the patch for a checkout that already contains v0.1. The pack importer retains its duplicate-ID guard for fresh imports.

## Scope

- Three skills advance to `0.2.0` — `video-analyzer`, `podcast-clipper` and `media-qa`. The other eight media candidates retain v0.1. Exactly three registry descriptions change. All 11 are instruction-only candidates with explicit activation.
- The assets, handoff and QA schemas add optional fields. A clip handoff resolves source and output IDs to versioned file references. Source-time cut bounds and clip-local subtitle bounds use integer milliseconds. Adjacent cues may touch. The rendered length must equal the cut length in this single-cut contract.
- Scoped QA binds the output version to its project and run. Measured pass/fail rows carry an observed value and the SHA-256 of a local evidence file. Handoffs preserve every QA row, including unknown results and required flags. The validator checks evidence identity. Interpretation of the evidence belongs to the individual check.
- The reproducible input is [synthetic-cut.json](examples/media/synthetic-cut.json). Media tools, tests, the pack importer and usage documentation accompany the schema changes. The snapshot includes the original storyboard contract and historical evaluation metadata.

## Verification results

Python 3.13.13, jsonschema 4.26.0, pytest 9.2.0, Pillow 13.0.0 and PyYAML 6.0.4 came from an existing local environment. FFmpeg and FFprobe were both 8.1.1. The commands below use `python` for that interpreter. Tests ran with `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`.

| Verification | Observed result |
|---|---|
| Baseline media tests and smoke at `984686a` | 14 tests passed. The original smoke decoded a 400 ms clip. |
| `python scripts/validate_repo.py` | Passed on the patched baseline with 119 manifests and 129 registry entries, plus OpenAPI, MCP and referenced paths. The supplied sparse submodule directories caused nine missing Cloudflare references on the baseline. For verification, the clean export used the locally available pinned Cloudflare commit `7c449def4e0c63daa27212d853094e4c8e37bbe8` and awesome-agent-skills commit `de9056857eb0e96da833469d2ee3ac392058225d`. |
| `python -m pytest -p no:cacheprovider -q tests/test_media_contracts.py tests/test_media_pack_import.py tests/test_media_clip_handoff.py` | 59 passed. Cases cover empty, reversed and out-of-bounds cuts, cue overlap and ordering, stale or missing references, omitted or promoted checks, missing or replaced evidence, and malformed JSON. |
| `python -m pytest -p no:cacheprovider -q` | 74 passed across the repository. |
| v0.1 compatibility against the v0.2 validator | All 11 original v0.1 behavioral contract tests passed. The separate package-version assertion is covered by the current mixed-version registry test. The original v0.1 smoke also passed against the new validator. A dry-run of the original extracted pack planned 29 files. Its source ZIP matched the documented SHA-256, `c4265d6562e6c0194317998a38499436ab51b2d940444c096b97df9af424e45f`. |
| Patch replay | Forward whitespace check and application, candidate validation, and reverse application checked against a clean export of the pinned base. |

## Reproduce the FFmpeg proof

Use a fresh output directory. Omitting `--output-dir` runs the same fixture in a temporary directory.

```sh
python scripts/smoke_media_fixture.py --output-dir outputs/media-v02
python scripts/validate_media_contracts.py qa outputs/media-v02/qa.json
python scripts/validate_media_contracts.py handoff outputs/media-v02/handoff.json \
  --assets outputs/media-v02/assets.json --qa outputs/media-v02/qa.json
```

The real encode produced a 64 × 64, 800 ms source and a 400 ms MP4 from source interval [200, 600). FFmpeg decoded two video frames. Two muxed subtitle cues survived extraction with matching text and intervals [0, 200) and [200, 400). The sprite sheet and GIF each contained four frames. Both CLI contract checks exited 0.

Four measured QA rows passed. The fifth, required subtitle legibility review is `unknown`, so `required_checks_passed` is `false`. Audio, ASR and editorial review are outside this fixture's coverage. Replaying the smoke produces `clip.mp4`, `roundtrip.srt`, `clip.framemd5`, probe JSON and the three exchange documents together.
