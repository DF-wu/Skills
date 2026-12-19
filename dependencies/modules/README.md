# Git submodules

GitHub displays each submodule here as a link to a pinned commit. The path,
repository URL, branch and commit ID are public even for private repositories.
Both repositories require source access. You can install their exported
skills without initializing either submodule.

| Submodule | Tracked branch | Public export |
|---|---|---|
| [df-voice-lab](https://github.com/DF-wu/df-voice-lab) | `master` | [Fish Audio](../../skills/fish-audio-free-api/) |
| [hackmd-realtime-cli](https://github.com/DF-wu/hackmd-realtime-cli) | `main` | [HackMD Realtime](../../skills/hackmd-realtime-crud/) |

The [weekly sync](../README.md#run-and-recover) updates each pin and its
export together. Open the gitlink in the directory listing to inspect the
pinned version. The table links to the source repositories.

## Register a module

Use a lowercase slug with letters, digits and hyphens, starting with a letter
or digit. Run this example from the repository root for a public GitHub source.

```sh
git submodule add -b main https://github.com/example-org/example-repo.git dependencies/modules/example
```

Use the full path as the submodule name in `.gitmodules`. Add the same path
and branch to [the manifest](../sources.toml).

```toml
[[sources]]
kind = "submodule"
path = "dependencies/modules/example"
branch = "main"
```

To export a skill, append a [reviewed export declaration](../README.md#declare-sources)
to that source. Sync stages the gitlink and exported files from one fetched
revision. Without an export, only the gitlink advances.

Keep a source as a remote export when its location must stay private.
For an approved private module, convert its existing remote entry in place.
Keep its `repo_env`, branch and export, change `kind` to `"submodule"`, and
add `path`. The HTTPS GitHub URL in `.gitmodules` must match the configured
owner and repository exactly. Sync derives the SSH destination from the
[configured repository](../README.md#private-sources) and uses its dedicated key.

## Review and update

Review the initial gitlink, `.gitmodules` and manifest together with
`git diff --cached --submodule=short`. Later syncs leave local module
checkouts untouched. To check out a reviewed pin locally, run
`git submodule update --init -- dependencies/modules/example`. Installing
exported skills requires no submodule checkout.
