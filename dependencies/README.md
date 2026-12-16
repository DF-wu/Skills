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

For a standard public GitHub submodule, use its path as the submodule name
and declare the same branch in Git and the manifest.

```sh
git submodule add -b main https://github.com/example-org/example-repo.git dependencies/example
```

```toml
[[sources]]
kind = "submodule"
path = "dependencies/example"
branch = "main"

[sources.export]
skill = "example-skill"
source_dir = "skills/example-skill"
files = ["SKILL.md", "scripts/example.py"]
```

Omit `[sources.export]` to update only the gitlink. Review and commit the
initial gitlink, `.gitmodules`, and declaration together. Sync stages later
gitlink updates without touching the submodule checkout. After reviewing and
committing an update, run `git submodule update --init -- dependencies/example`
if you also want to update that local checkout.

## Run and recover

**Sync dependencies** runs on `master` every Sunday at 03:17 Asia/Taipei
(Saturday at 19:17 UTC). For a manual run, select that workflow under Actions,
choose **Run workflow**, and select `master`. Changes are committed as
`github-actions[bot]` and pushed by fast-forward. An unchanged run skips the
commit and push.

For the Fish Audio source, set the Actions secrets `FISH_SOURCE_REPOSITORY`
to its GitHub owner/repository and `VOICE_LAB_DEPLOY_KEY` to the dedicated SSH
key. Storing the locator as a secret masks it in the Actions logs. Register
the public key on the source repository with write access disabled.

For local maintenance, use a clean checkout and run `python3 -I dependencies/sync.py`
with Python 3.11 or newer. Supply the source variable and deploy key through an
approved local secret loader if the private source is declared. Review the staged
changes before committing. Run the offline sync tests with
`python3 -B -m unittest discover -s dependencies`.

The sync fetches shallow, blob-filtered Git snapshots into temporary bare
repositories. It reads explicit regular Git blobs without checking out or
executing upstream files. SSH uses GitHub's pinned Ed25519 host key.
Review export declarations and source changes for public suitability. Automated
screening rejects common credentials, private paths, and credential service
identifiers. Fish Audio's credential step is always rewritten to use its
runtime environment variable.

Missing files, changed credential instructions, and screening failures stop
before managed files or gitlinks are changed. Inspect the source privately,
correct the source or declaration, and rerun. If master advances before the
push, start a fresh manual run on `master`. If a published export needs to be
reverted, first correct the upstream source or remove the declaration so the
next run preserves the fix.
