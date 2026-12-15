# Skills

df skills in AI era.

Agent Skills for AI coding agents (Claude Code, Codex, Gemini CLI, and friends).
Most skill directories contain **both the skill and the source code of the tool they
document** — the `SKILL.md` an agent loads sits next to the Go/Python/Node
implementation that actually does the work.

## Skills

| Skill | What it does | Ships |
|---|---|---|
| [`df-meta-mcp`](skills/df-meta-mcp/) | Drives the live dfmcp MetaMCP endpoint (121 tools): GitHub, TickTick, HackMD, Grok/Tavily web search, Context7 library docs, DeepWiki repo Q&A. | `scripts/dfmcp` |
| [`nextcloud-use`](skills/nextcloud-use/) | Generic Nextcloud CLI configured entirely from env: WebDAV files, OCS shares/users/apps/search and raw links with an app password, guarded occ (docker exec, custom command or ssh), and an MCP sidecar created and loaded only on demand. | `scripts/ncloud` |
| [`filehost`](skills/filehost/) | Publishes HTML pages, static sites and single assets as public URLs through Nextcloud raw links (`/raw/<token>`, Raw Fileserver app), with CSP presets, same-URL updates and verification. Needs `nextcloud-use`. | `scripts/filehost` |
| [`new-api-manage`](skills/new-api-manage/) | Real operations against a [QuantumNous/new-api](https://github.com/QuantumNous/new-api) admin API — channels, tokens, users, options, models, vendors, subscriptions, deployments. | `scripts/newapi` |
| [`web-reverse-engineering`](skills/web-reverse-engineering/) | Universal RE and anti-bot playbook: web/API/scraping, signed-parameter reversal, 补环境, JS deobfuscation and JSVMP, session mapping, mobile and mini-program RE, protocols, desktop app and binary RE, packers and VM protectors, game engines, firmware/embedded/IoT/automotive, document and format RE, traffic camouflage, TLS/HTTP and device fingerprinting, identity separation, global and Chinese anti-bot vendor identification, plus the compliance/authorization boundaries. | Python + Node templates |
| [`hackmd-browser-crud`](skills/hackmd-browser-crud/) | Manages HackMD notes via a cookie-backed browser session, avoiding the metered public API. | `scripts/hackmd-web-cli` |
| [`vits-tts-hf2api`](skills/vits-tts-hf2api/) | VITS Chinese/Japanese anime + game character TTS (804 voices — Genshin, Honkai Impact 3rd, Uma Musume, plus seiyuu lookup). | Go CLI + Python lib |
| [`qwen3-asr-tts-hf2api`](skills/qwen3-asr-tts-hf2api/) | Qwen3 TTS and ASR through HuggingFace Spaces. | Python lib |
| [`fish-audio-free-api`](#optional-private-skill) | Requires access to the private `DF-wu/df-voice-lab` repository. | Git submodule |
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

### Optional private skill

A normal clone of Skills works with public access. To use
`skills/fish-audio-free-api/`, authenticate Git to GitHub with an account that
can read `DF-wu/df-voice-lab`, then run this from the Skills checkout root:

```sh
./pull-skills
```

Run the same command after cloning and whenever you want updates. It fast-forwards
the Skills branch and then checks out the latest `master` of the private
submodule, even when Skills is already up to date. Git uses a shallow clone for
the initial submodule checkout by default.

The skill path is a relative symlink into `.vendor/df-voice-lab`. It resolves
after the submodule is populated and requires a filesystem and Git checkout
that support symlinks.

The Skills CLI skips symlinked directories during repository-wide discovery.
After `./pull-skills`, pass the skill path directly:

```sh
npx skills add ./skills/fish-audio-free-api
```

Reinstall copied skills after pulling to refresh them, or symlink the checkout's
skill directory into your agent's skills directory for live updates.

A plain `git pull` updates Skills and its recorded submodule commit. To
check out that pinned revision, run
`git submodule update --init --checkout -- .vendor/df-voice-lab`.
The helper uses `--remote` to follow private `master`. When that revision
differs from the pin, expect `git status` in Skills to show the submodule as
modified with new commits.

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
