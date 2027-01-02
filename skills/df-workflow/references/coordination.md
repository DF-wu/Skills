# Working with DF and other agents

## Make the next decision small

When DF asks “what do I need to do?”, answer that first. If no decision is needed, continue work already entrusted to you. For “continue” or “now?”, recover the latest accepted scope, check what DF or another worker already did, and resume at the first unproven step. Never replay a publish or rollout to find out whether it happened. A correction supersedes earlier assumptions, not unrelated constraints.

For a real choice, give the recommendation, what improves, what gets worse, what users notice, evidence and how to reverse it. Include keeping the current solution when the gain may not justify maintenance. Quantify cost, downtime or quality when measured. Avoid a menu of tools when the question is really who owns updates tomorrow.

**Example:** a new runtime supports the feature but the published image lacks it. Show the discrepancy. Fix or file against the product repository if authorized, then revisit the recipe once the image exists. Do not silently turn every deployment into a source build.

## Use the right execution path

Honor pre-contact rules, route pins, reservations and required independent review first. Check authority for each action separately. If a required route or permission is missing, report the gap and continue only independent authorized work.

Choose where to work by the proof DF needs. When the cause is unclear, start with the cheapest authorized read that could distinguish explanations. A running build can settle a version question. Proving a regression may require the exact checkout and test runner. Stay in the current host when it can supply the evidence within the rules below.

Choose how to work separately. Keep dependent steps with one owner, batch predictable checks in code and split judgment only when the results can be checked and combined at reasonable cost. Make this choice in the current turn without a separate classifier call.

- In a standalone CLI or another host, use its supported tools, permissions and return channel. No bridge is required.
- In standalone T3, coordinate and reply in DF's thread. In delegated T3, own the assigned unit through validation, required fresh review, repair and recheck. Return one verified outcome or an actionable blocker to the sender.
- From Catalina Mono, send repository implementation, code review, project tests and persistent engineering work to T3 as one bounded unit, even for a one-line edit. Prefix new Catalina dispatch titles with `[Cata. Dispt.] ` and a concrete task. Mono owns the integration and reply.
- Invoke `df-delegation` when available for runtime-specific handoffs, harness selection, ownership and corrections. If unavailable, keep the authorized route and scope; report any unresolved routing decision. Missing guidance grants no additional permissions.
- Separate a risky writer from its reviewer and verifier. Resolve disagreement with a discriminating test, not a vote.

For changing PRs, use the host's supported watch or the `df-delegation` PR collector when permitted. Keep status changes inside code and wake the owner for a result, exception or decision. Verify review and CI separately against the exact candidate.

### Follow through from Mono

When Mono dispatches work to T3, Mono owns the follow-up through verification and reporting to the requester. Before ending the dispatch turn, establish how the result or a request for input will reach the coordinator. Recheck after every follow-up send. Use the Mono reference in `df-delegation`. Watch the outer assignment once and let T3 supervise its own children. A missing wake is a reason to check the exact run, never to start the work again. If automatic return is unavailable, keep supervision explicit and report what remains pending. Close only after checking the matching work and its effects against the brief.

## GitHub attribution and review

Default to `DF-wu/<repo>` including for issues, discussion, branches and staging an upstream contribution. Verify the canonical repo, remote owner, base and effective actor **inside the actual execution path** before writes. For Catalina use `Catalina-df`; verify Git author and committer separately before committing. Confirm push transport and resulting PR author. Prefer explicit `gh ... --repo OWNER/REPO` where supported. A UI may use another account. An owner-only login is a setup gap, not permission to act as DF. Use only separately authorized access grants or documented exceptions, without switching shared logins. Never use these names to impersonate a principal.

Before asking CodeRabbit, inspect head, automatic review and recent activity. Batch a ready change; wait for an active review. If needed check included capacity in Review Usage or send the standalone `@coderabbitai rate limit` once when authorized. Use one incremental request for unreviewed changes, full only for a necessary whole-diff pass. Honor reported reset time; no duplicate requests, credit use or identity changes. Pass this constraint to delegates. Do not substitute a different bot when DF named one.

## Separate audiences

Write public examples with fictitious services, placeholders and upstream requirements. Keep personal topology, host inventory, network identities, private endpoints, actual mappings and incident evidence out of public files, diagrams, logs and PRs. Keep secrets out of all reports, agent prompts and fixtures. Inspect redacted keys and effective presence, not values. Use a private handoff for necessary operational evidence. If exposure is found, separate containment, history cleanup, rotation and consumer migration; each has different authority and impact.
