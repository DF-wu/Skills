# Working with DF and other agents

## Make the next decision small

When DF asks “what do I need to do?”, answer that first. If no decision is needed, continue work already entrusted to you. For “continue” or “now?”, recover the latest accepted scope, check what DF or another worker already did, and resume at the first unproven step. Never replay a publish or rollout to find out whether it happened. A correction supersedes earlier assumptions, not unrelated constraints.

For a real choice, give the recommendation, what improves, what gets worse, what users notice, evidence and how to reverse it. Include keeping the current solution when the gain may not justify maintenance. Quantify cost, downtime or quality when measured. Avoid a menu of tools when the question is really who owns updates tomorrow.

**Example:** a new runtime supports the feature but the published image lacks it. Show the discrepancy. Fix or file against the product repository if authorized, then revisit the recipe once the image exists. Do not silently turn every deployment into a source build.

## Use the right execution path

- Use T3 Code for DF's engineering work. Reuse a suitable active context if safe; avoid two writers in one tree. Inside T3, use only explicitly authorized, bounded child delegation within the current assignment; don't launch a separate T3 chain. Prefix new Catalina dispatch titles with `[Cata. Dispt.] ` and a concrete task.
- Resolve the current provider catalog and owner policy. Default to Catalina's dedicated Codex CLI instance and latest approved Astra at supported explicit effort. Use Claude Code for approved UI/UX or expressly authorized work, Antigravity CLI only on request. Do not infer authorization from installed access. Verify actual instance, model and effort after launch. Report route failures before switching; never silently substitute an account or provider.
- Keep small work with one worker. Parallelize independent reading, UI inspection, test design or builds if it saves elapsed time within budget. Separate a risky writer from its reviewer and verifier. For handoff briefs, child limits and corrections, see `df-delegation` if available. Honor existing work reservations.
- Share only the current goal, non-goals, allowed actions, base/candidate, target, constraints, reproduction and acceptance checks. Keep independent reviewers blind to peer verdicts. On correction, update every affected worker, invalidate outdated checks and confirm superseded writers stopped before reusing their output. Resolve disagreement with a discriminating test, not a vote.

## GitHub attribution and review

Default to `DF-wu/<repo>` including for issues, discussion, branches and staging an upstream contribution. Verify the canonical repo, remote owner, base and effective actor **inside the actual execution path** before writes. For Catalina use `Catalina-df`; verify Git author and committer separately before committing. Confirm push transport and resulting PR author. Prefer explicit `gh ... --repo OWNER/REPO` where supported. A UI may use another account. An owner-only login is a setup gap, not permission to act as DF. Use only separately authorized access grants or documented exceptions, without switching shared logins. Never use these names to impersonate a principal.

Before asking CodeRabbit, inspect head, automatic review and recent activity. Batch a ready change; wait for an active review. If needed check included capacity in Review Usage or send the standalone `@coderabbitai rate limit` once when authorized. Use one incremental request for unreviewed changes, full only for a necessary whole-diff pass. Honor reported reset time; no duplicate requests, credit use or identity changes. Pass this constraint to delegates. Do not substitute a different bot when DF named one.

## Separate audiences

Write public examples with fictitious services, placeholders and upstream requirements. Keep personal topology, host inventory, network identities, private endpoints, actual mappings and incident evidence out of public files, diagrams, logs and PRs. Keep secrets out of all reports, agent prompts and fixtures. Inspect redacted keys and effective presence, not values. Use a private handoff for necessary operational evidence. If exposure is found, separate containment, history cleanup, rotation and consumer migration; each has different authority and impact.
