# Skills

df skills in AI era.

Agent Skills for AI coding agents (Claude Code, Codex, Gemini CLI, and friends).
Most skill directories contain **both the skill and the source code of the tool they
document** — the `SKILL.md` an agent loads sits next to the Go/Python/Node
implementation that actually does the work.

## Skills

| Skill | What it does | Ships |
|---|---|---|
| [`df-delegation`](skills/df-delegation/) | Coordinates bounded work across hosts. Includes a [PR check collector](skills/df-delegation/references/pr-checks.md) and an optional [Skills preflight](skills/df-delegation/references/workflows.md). | Node.js, gh and optional T3 Workflow |
| [`df-meta-mcp`](skills/df-meta-mcp/) | Drives the live dfmcp MetaMCP endpoint (121 tools): GitHub, TickTick, HackMD, Grok/Tavily web search, Context7 library docs, DeepWiki repo Q&A. | `scripts/dfmcp` |
| [`df-ticktick-skill`](skills/df-ticktick-skill/) | Normalizes TickTick titles in Traditional Chinese, checks dates and duplicates, and guards writes during manual scheduling or approved triage. | Prompt-only |
| [`df-workflow`](skills/df-workflow/) | Guides DF’s engineering and operations work from scoping through review, delivery, and verification. | Prompt-only |
| [`nextcloud-use`](skills/nextcloud-use/) | Generic Nextcloud CLI configured entirely from env: WebDAV files, OCS shares/users/apps/search and raw links with an app password, guarded occ (docker exec, custom command or ssh), and an MCP sidecar created and loaded only on demand. | `scripts/ncloud` |
| [`filehost`](skills/filehost/) | Publishes HTML pages, static sites and single assets as public URLs through Nextcloud raw links (`/raw/<token>`, Raw Fileserver app), with CSP presets, same-URL updates and verification. Needs `nextcloud-use`. | `scripts/filehost` |
| [`new-api-manage`](skills/new-api-manage/) | Real operations against a [QuantumNous/new-api](https://github.com/QuantumNous/new-api) admin API — channels, tokens, users, options, models, vendors, subscriptions, deployments. | `scripts/newapi` |
| [`web-reverse-engineering`](skills/web-reverse-engineering/) | Universal RE and anti-bot playbook: web/API/scraping, signed-parameter reversal, 补环境, JS deobfuscation and JSVMP, session mapping, mobile and mini-program RE, protocols, desktop app and binary RE, packers and VM protectors, game engines, firmware/embedded/IoT/automotive, document and format RE, traffic camouflage, TLS/HTTP and device fingerprinting, identity separation, global and Chinese anti-bot vendor identification, plus the compliance/authorization boundaries. | Python + Node templates |
| [`hackmd-realtime-crud`](skills/hackmd-realtime-crud/) | Reads and edits HackMD notes through the realtime protocol. | Skill and guides only. Requires external `hackmd-rt` 3.0.1. |
| [`vits-tts-hf2api`](skills/vits-tts-hf2api/) | VITS Chinese/Japanese anime + game character TTS (804 voices — Genshin, Honkai Impact 3rd, Uma Musume, plus seiyuu lookup). | Go CLI + Python lib |
| [`qwen3-asr-tts-hf2api`](skills/qwen3-asr-tts-hf2api/) | Qwen3 TTS and ASR through HuggingFace Spaces. | Python lib |
| [`fish-audio-free-api`](skills/fish-audio-free-api/) | Fish Audio free-tier character speech and offline request previews. | Python CLI |
| [`zhenhuan-elegant-chinese`](skills/zhenhuan-elegant-chinese/) | Generates understated, elegant Traditional Chinese prose in the register of 《甄嬛傳》. | Prompt-only |

## Layout

```
skills/<skill-name>/
├── SKILL.md          # the skill body the agent loads
├── references/       # supporting docs SKILL.md points at
├── scripts/          # runnable entrypoints
├── src/              # tool source code (go/, python/, ...)
└── tests/            # tests for that source
```

Prompt-only skills carry just `SKILL.md` and `references/`.
See [`skills/README.md`](skills/README.md) for the layout policy.

## Git submodules

The [module directory](dependencies/modules/) shows the pinned commits for
Fish Audio and HackMD Realtime. Both source repositories require access.
The exported skills are regular files included in a standard clone or pull.
Leave submodules uninitialized to install the skills without source access.

## Deployment

[`deploy/hf2api/`](deploy/hf2api/) holds the Docker Compose stack that serves the
two `hf2api` skills as OpenAI-compatible local endpoints behind a gluetun VPN.
It mounts the skill source directly out of `skills/`, so the skill, its source,
and its deployment all live together:

```bash
cd deploy/hf2api && cp .env.example .env && docker compose up -d
```

## Install

Point your skill manager at this repo, or symlink a skill straight into your
agent's skills directory:

```bash
git clone https://github.com/DF-wu/Skills.git ~/src/Skills
ln -s ~/src/Skills/skills/df-meta-mcp ~/.claude/skills/df-meta-mcp
```

Claude Code also reads `~/.claude/skills/`; most other agents take a directory
of `SKILL.md` files the same way.

`filehost` imports `nextcloud-use`'s `scripts/ncloud`, so install the two into the
same skills directory (then configure with `scripts/ncloud config init --url ... --user ...`):

```bash
npx skills add DF-wu/Skills -s nextcloud-use -s filehost -g -a '*' -y
```

### HackMD Realtime

Install `hackmd-rt` 3.0.1 separately and make sure it is on your `PATH`.
This skill includes the [backup](skills/hackmd-realtime-crud/docs/backup.md)
and [compatibility](skills/hackmd-realtime-crud/docs/compatibility.md) guides.
The CLI and backup service are external.

```sh
npx skills add DF-wu/Skills -s hackmd-realtime-crud
```

### Fish Audio

Install the standalone skill directly from this public repository.

```sh
npx skills add DF-wu/Skills -s fish-audio-free-api
```

A standard `git clone` or `git pull` includes the skill. Reinstall copied skills
after pulling to refresh them. Configure `FISH_API_KEY` in your environment
when you are ready to send requests. Offline previews work without a key.

If you used the old Fish submodule setup, keep your entire old checkout, including
its Git metadata, in a separate directory. Clone the public repository into a
new directory and reinstall the skill from there. Keep the old checkout until
you have recovered any local changes or unpublished commits you need.

### Updating imported skills

Edit Fish Audio and HackMD Realtime in their upstream repositories. The sync
updates each gitlink and its allowlisted skill files together on Sundays at 03:17
Asia/Taipei (Saturdays at 19:17 UTC) and can also be run manually on `master`.
See the maintainer guide for the manifest examples, access setup, and recovery.
[Dependency sync](dependencies/README.md)

## Building the tools

`vits-tts-hf2api` ships a prebuilt `vits-tts` binary. To rebuild from source:

```bash
cd skills/vits-tts-hf2api/src/go
go build -o ../../vits-tts ./cmd/vits-tts
```

The Python libraries use standard `pyproject.toml` layouts:

```bash
cd skills/vits-tts-hf2api && uv sync && uv run pytest
```

## Provenance

These skills were migrated out of [`DF-wu/TreasureBox`](https://github.com/DF-wu/TreasureBox)
on 2026-08-19 with full commit history preserved. Tool source for the two
`hf2api` skills was consolidated in from a separate private repository, so this
repo is now the single source of truth for both the skills and their tooling.
