# skills/

`skills/` is the canonical home for active Agent Skills in this repository.

## Layout policy

- Active skills must live at `skills/<skill-name>/SKILL.md`.
- Do not create parallel top-level `SKILL/`, `SKILLS/`, or scattered skill directories.
- Deprecated skill names should not remain as active duplicates.
- If a retired skill should remain recoverable, move it to `skills/_ARCHIVE/<skill-name>/` and keep its original `SKILL.md` plus a short archive note.
- If a skill is obsolete and not worth preserving, remove it instead of leaving duplicate copies under another directory name.

## Skill-with-source layout

Skills that ship a real tool keep the tool's source alongside the skill body, so
one directory is both the skill and its implementation:

```
skills/<skill-name>/
├── SKILL.md          # the skill body loaded by the agent
├── references/       # supporting docs the skill points at
├── scripts/          # runnable entrypoints
├── src/              # tool source code (go/, python/, ...)
└── tests/            # tests for the tool source
```

Prompt-only skills carry just `SKILL.md` plus `references/`.

## Current active skills

- [`skills/df-delegation/`](df-delegation/)
- `skills/df-meta-mcp/`
- [`skills/df-ticktick-skill/`](df-ticktick-skill/)
- [`skills/df-workflow/`](df-workflow/)
- `skills/filehost/`
- `skills/fish-audio-free-api/`
- `skills/hackmd-realtime-crud/`
- `skills/new-api-manage/`
- `skills/nextcloud-use/`
- `skills/qwen3-asr-tts-hf2api/`
- `skills/vits-tts-hf2api/`
- `skills/web-reverse-engineering/`
- `skills/zhenhuan-elegant-chinese/`

## Imported skills

[HackMD Realtime](../README.md#hackmd-realtime) includes `SKILL.md` and two guides
under `docs/`. Install `hackmd-rt` 3.0.1 separately.

Install Fish Audio with `npx skills add DF-wu/Skills -s fish-audio-free-api`.
Both exports are included in a standard clone or pull without initializing
the [source submodules](../dependencies/modules/). If you used the old Fish
submodule setup, preserve your old checkout and its Git metadata, then use a
fresh clone for the public skill. [Install and migration](../README.md#fish-audio)

Make edits to imported skills in their upstream sources. Sync overwrites the
managed files according to the manifest. It runs Sundays at 03:17 Asia/Taipei
(Saturdays at 19:17 UTC) and supports manual runs on `master`. The maintainer
guide covers remote and submodule examples, credential scope, and recovery.
[Dependency sync](../dependencies/README.md)

## Migration note

These skills were migrated from `DF-wu/TreasureBox` (`SKILLS/`) on 2026-08-19 with
full commit history preserved via `git subtree split`. Tool source for the two
`hf2api` skills was consolidated from a separate upstream repository.

The deprecated `qwen3-hf2api` and `vits-hf2api` directory names were previously
retired in favor of the canonical `qwen3-asr-tts-hf2api` and `vits-tts-hf2api`.
