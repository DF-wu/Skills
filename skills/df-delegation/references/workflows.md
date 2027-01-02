# A pre-review check for the two DF skills

Use direct checks for a short local task. Use a [T3 Workflow](https://t3.codes/docs/workflows) when a batch needs a durable receipt, restart recovery or a handoff. Keep decisions with the owner. A passing preflight means **ready for review**. It never authorizes a change, release or deployment.

This example compares two committed snapshots. It checks that base is an ancestor of head, that the net diff is nonempty and stays inside `skills/df-workflow/`, `skills/df-delegation/` and the root `README.md`, and that Git's `diff-tree --check` passes. A failed ancestry check ends the batch early. Renames count as deletion and addition, and ignored submodule pointers still count. It cannot assess content, intermediate commits, uncommitted edits or the current remote tip. Verify the repo, actual base and candidate separately. Use a different check for a narrower scope.

## Choose one path

Run from a trusted copy of these scripts on Linux with Node 24 and `/usr/bin/git`. Supply two full lowercase SHA-1 commit IDs. Check local permissions first.

```sh
# Direct, in the target Skills checkout
node skills/df-delegation/scripts/verify.mjs "$base" "$head"

# Durable, only on a prepared server
node skills/df-delegation/scripts/verify.mjs "$base" "$head" --workflow

# Collect an existing workflow run on that same server without starting work
node skills/df-delegation/scripts/verify.mjs "$base" "$head" --watch "$runId"
```

**Before durable use**, check the selected server, trusted CLI (`t3 --version`, tested with v0.1.18), Labs switch and loaded definition. Workflows default off. T3 hides the `t3_workflow` MCP tool from agents inside its threads, so check with `t3 workflow list` there. Conversely, an outside client can see the tool while Labs is off. If missing, disabled or unapproved, use direct checks where authorized. Don't change shared settings or silently redirect a pinned task.

Setup is separate. With explicit installation authority, review and pin [the definition](../scripts/df-skills-review.ts) and [its helper](../scripts/lib/review.mjs) from a trusted revision under the server's workflows directory, preserving `lib/`. Never load scripts from a candidate under review. Definitions execute as the server user. Use a dedicated, trusted, complete bare copy of Skills at `$HOME/.local/share/df-skills.git` on that server, with both objects already present, stable config and no hooks, grafts or external helpers. Don't point at a working tree or a partial clone. Keep the helper fixed for unfinished runs. Follow the [versioned authoring rules](https://github.com/pingdotgg/t3code/blob/v0.1.18/skills/t3-workflows/SKILL.md) for changes, including a new key prefix and collector version.

The definition has no agent, trigger, user question, repository write or network step. Only the two IDs select inputs. Each Git invocation has a 10 s timeout and 1 MiB output limit. T3 records step outcomes, never raw diffs. A model step in another workflow would need an eligible pinned provider instance, model, options, workspace and runtime permissions before launch.

## Accept or recover

- Exit 0 returns `{base, head, action: "review", issues: []}`. Exit 1 returns `hold` with aggregated issues. Check the revision and return findings to the owner. A changed pair needs fresh checks.
- Exit 2 means no usable verdict. The durable path writes a receipt to stderr and checks `t3 workflow show` up to six times in code (15 s per CLI call, 2 s between reads). Keep the receipt with the brief. If start was uncertain, reconcile `t3 workflow list --limit 500 --json` and the journal before retry. Follow any `--before` hint on stderr. Without `--limit` the list stops at 500 silently. T3 keys deduplicate even across version changes. Never reuse `v1-BASE-HEAD` for different input.
- For `running` or a timeout, keep the run pending with a named supervisor and next check. Inspect `t3 workflow show "$runId" --json`. On `paused`, correct the prerequisite within authority, confirm the same inputs and resume that run if safe. Automatic retries are disabled here. If Labs is switched off mid-run, T3 refuses even reads and pauses the run until it is switched on again. Treat that as pending, not failed. Use `--watch` after resume or a lost watch. A restart needs the original state and definition.
- Treat unexpected waiting or input as a decision for the actual owner. Stop on retired, stopped, skipped, cancelled, mismatched or unknown results. Never infer success from silence or a terminal status alone. For [Mono](mono.md#return-to-mono), choose one return path.

## Reproduce without a provider

From a reviewed checkout run `python3 -I skills/df-delegation/tests/verify.py` with Python 3, Node 24, Git and T3 v0.1.18. It runs isolated loopback servers with temporary homes, fixture Git objects and a minimal environment. No plugin is needed. Compare the same good and bad pairs in both modes.

| Path | Events for one completed pair | Model calls / external wakes inside the check |
|---|---|---|
| Direct | ancestry → scope → whitespace → one JSON result | 0 / 0 |
| Workflow | keyed start → queue → same three journaled steps → one collected JSON result | 0 / 0 |

These counts cover only the deterministic commands. The workflow adds persistence and CLI overhead. Neither route measures provider usage or saves calls over an already batched direct check. Assuming one model continuation per separate check versus one for the batch, three become one, saving two. That estimate excludes launch, exceptions, independent review and final reporting. A wake can cause additional model calls. No live Mono wake, token or billing measurement is implied.
