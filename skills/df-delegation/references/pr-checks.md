# Collect one PR result without progress turns

Use the host's required watch first. If all you need is to wait for reported checks, run `gh pr checks NUMBER --repo OWNER/REPO --watch --fail-fast` under a host timeout with progress kept local. Recheck the head and required evidence afterward. A successful command alone cannot establish that a particular check ran.

For an exact head and expected names, use the [collector](../scripts/pr-checks.mjs) with Node 24.2+ and trusted, authenticated `gh` on PATH. No Labs, plugin, subscription or background service is required. Run a reviewed copy in the authorized host. Supply the canonical GitHub.com repository, PR number, full lowercase commit ID and one or more distinct check names from trusted project configuration. Never interpolate PR prose.

```sh
node skills/df-delegation/scripts/pr-checks.mjs example/widgets 42 "$head" build "lint (linux)"
```

One read-only GraphQL query per observation checks the open, non-draft PR, head, last commit, check runs, commit statuses and review signals together. Allow up to 20 observations, 30 seconds between reads and 15 seconds per call. Set supervision for at least 15 minutes or choose a shorter explicit stop. A lost process has no durable receipt. Reconcile the previous job and head before a new wait.

- Require one matching JSON result and the expected exit status. Treat missing or malformed output as a hold. `states` follows argument order. Exit 0 means only the named checks passed. Follow `inspect-review` and verify reviewers, findings, check sources, required policy and current revision before any separately authorized action. `current-record` means a latest approval record references this head. It cannot establish reviewer eligibility or independence.
- Exit 1 means hold. Missing or pending checks can appear later, so they wait up to the limit. A skipped bot, cancellation, failure or duplicate expected name in the rollup needs inspection. Changes requested or unresolved threads interrupt the wait. Inspect current comments and required reviews separately. Stop on a changed head, incomplete page, API error or timeout. Never substitute a different check or request a bot automatically.

The collector matches names exactly and ignores unlisted checks. It cannot authenticate check publishers, read issue comments, judge prose or verify mergeability. Lists over 100 entries require separate inspection. No branch writes or merges.

For several projects, give each authorized target its own pinned inputs. Collect the exit status and JSON for each in one supervised job or existing workflow, retaining holds even when another project passes. Return one summary. Escalate only exceptions that need judgment or block further work. Test locally with `node --test skills/df-delegation/tests/pr-checks.test.mjs`.
