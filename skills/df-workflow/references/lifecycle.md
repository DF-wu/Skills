# From a change to a result DF can find again

## Choose the home first

| What must change? | Where it belongs | What would fool you? |
|---|---|---|
| Product behavior or a missing accelerator in the distributed runtime | Product source, tests, build and published variant | A local build works, but users still pull the old artifact. |
| Which supported feature the service selects | Service definition and the manager's effective inputs | A documented default is overridden or never reaches the process. |
| A shared bug also present upstream | Small neutral patch staged on DF's fork, separate from fork features | The fork is fixed, so the upstream tip must need the same diff. |
| A fork-only product choice | Narrow downstream change using current upstream extension points | Keeping the old implementation when the new core already supplies most of it. |
| A reusable tool exported as a skill | Maintained source first, then distribution and the installed copy as separate steps | Hot-editing a mounted copy until the next sync overwrites it. |

If two repositories must change, order by compatibility. For example, publish and verify a backward-compatible producer before switching its consumer. Keep the old consumer supported through the rollback window. If only one stage is authorized, hand off the next dependency by exact artifact or link.

## The usual feature path, not a blanket mandate

1. Read the repo's current contribution guide, PR template, automation triggers and required checks. Verify the actual development branch. Check existing topics, open PRs and worktrees before creating anything. For authorized branch work, use a short-lived topic based on the intended current base. Continue an existing branch for the same change. Isolate unrelated dirty work; never reset it.
2. Set one observable outcome. For a larger inventory, group by user capability and classify **keep, adapt, upstream already covers, retire, needs DF**. Put discussion in one authorized tracking issue when useful, and deliver a cohesive fork-only PR. Avoid rewriting shared upstream code during a local feature refresh.
3. Work in reviewable increments. Before a requested push, inspect the entire branch including generated files, new files and documentation. Reconcile base drift; rerun affected checks and required gates on the candidate. When DF asks for the diff first, show it and stop there.
4. Use the PR template. Explain the symptom and cause, the narrow change, how to reproduce before/after, checks and limits. Link details rather than pasting logs. Supply the direct PR URL. If DF will open the upstream PR, provide a verified compare link (upstream base versus **DF's published head**) and paste-ready body; never invent a remote head or open it for DF.
5. Follow the repository’s review process. Record the base and head SHAs and link CI and review results to the exact revision each covered. Verify disputed findings with evidence, never by counting AI votes. Escalate product choices and overlapping fork changes to the maintainer. Have the original writer batch confirmed major fixes and regression tests, then obtain an independent recheck on the new head.
6. For an authorized conditional merge, confirm the current head, requested review actually concluded, required CI passed, mergeability, no material unresolved findings, and permitted automatic effects. A missing review, stale approval or review request alone does not meet the condition. Use the project merge strategy and guard against a head change. Verify the merged commit on the intended base. A green PR is not a release receipt.

## Give each result one durable home

Keep current usage in its guide, migrations with upgrade instructions, architectural decisions in the owning design record, and historical outcomes in the project's existing history. Preserve why a feature was retired and where to recover it. Keep unresolved work discoverable without retaining obsolete plans as instructions. Check links, relevant translations and indexes. Do not introduce a new paperwork system for every repository.

**Catalina Mono example:** check `DEVELOPMENT.md` and the current template. For authored changes, including docs, update the owning guide and a short `CHANGELOG.md` entry in the same PR. Replace temporary commit references with real PR links once available. Update fork-difference records where applicable. Pure automatic upstream imports follow sync history; manual integration changes follow normal recording. Verify the record survived the merge. Follow project rules for selected milestones and workflow-owned release tags, not one tag per ordinary PR.

**Cleanup is a separate check.** When authorized, compare the current remote tip with the merged head, account for squash merges, later commits, active sessions, protected branches and dirty worktrees. Preserve ambiguous or workflow-owned refs. If cleanup is outside scope, say what remains. Do not infer deletion authority from a merge.
