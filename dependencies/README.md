# Dependency sync

[sources.toml](sources.toml) declares the upstream branches, managed skill
directories, and exact exported files. Imported skills are committed as regular
files so public installation uses the Skills repository alone. Edit imported
skills upstream. Sync replaces the listed files and removes stale tracked files
in each managed skill directory. Keep local work outside these directories.

## Declare sources

Add a public GitHub source by repository, branch, and upstream directory. Paths
in `files` are relative to `source_dir`, and each export includes `SKILL.md`.
Use `source_dir = "."` for a skill at the source repository root.

```toml
[[sources]]
kind = "remote"
repo = "example-org/example-repo"
branch = "main"

[sources.export]
skill = "example-skill"
source_dir = "skills/example-skill"
files = ["SKILL.md", "scripts/example.py"]
```

### Private sources

Fish Audio and HackMD Realtime use [pinned submodules](modules/README.md)
with regular-file exports. Set these four Actions
secrets before running the sync. Each repository value must be an exact
GitHub `owner/repository` from [`.gitmodules`](../.gitmodules) without a URL
prefix or `.git` suffix.

| Source | Repository secret (`repo_env`) | SSH private key secret |
|---|---|---|
| Fish Audio | `FISH_SOURCE_REPOSITORY` | `VOICE_LAB_DEPLOY_KEY` |
| HackMD Realtime | `HACKMD_SOURCE_REPOSITORY` | `HACKMD_DEPLOY_KEY` |

Use a separate key pair per source. Register each public key as a read-only
deploy key on its source repository. The workflow passes both pairs only to
the staging step. Each `repo_env` selects its fixed key. A missing pair stops
the run before any fetch. Every export is screened for both repository names.

### Git submodules

Use [`dependencies/modules/<slug>`](modules/README.md) for new gitlinks.
Existing `dependencies/<slug>` paths still work. The module guide covers
registration, optional exports, and what becomes public.

## Run and recover

**Sync dependencies** runs on `master` every Sunday at 03:17 Asia/Taipei
(Saturday at 19:17 UTC). For a manual run, select that workflow under Actions,
choose **Run workflow**, and select `master`. Changes are committed as
`github-actions[bot]` and pushed by fast-forward. An unchanged run skips the
commit and push.

For local maintenance, use a clean checkout and run `python3 -I dependencies/sync.py`
with Python 3.11 or newer. Supply the variables above through an approved
local secret loader for each declared private source. Review the staged
changes before committing. Run the offline sync tests with
`python3 -B -m unittest discover -s dependencies`.

The sync fetches shallow, blob-filtered Git snapshots into temporary bare
repositories. It reads explicit regular Git blobs without checking out or
executing upstream files. SSH uses GitHub's pinned Ed25519 host key.
Review export declarations and source changes for public suitability. Automated
screening rejects common credentials, private paths, and credential service
identifiers. Fish Audio's credential step is always rewritten to use its
runtime environment variable.

The `hackmd-docs` transform keeps the root `SKILL.md` unchanged. It replaces
the example restore path in `docs/backup.md` and removes the upstream revision
and literal note ID from `docs/compatibility.md` before screening. Only these
three files belong in the HackMD Realtime export.

Missing files, changed credential instructions, and screening failures stop
before managed files or gitlinks are changed. Inspect the source privately,
correct the source or declaration, and rerun. If master advances before the
push, start a fresh manual run on `master`. If a published export needs to be
reverted, first correct the upstream source or remove the declaration so the
next run preserves the fix.
