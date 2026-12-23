---
name: df-workflow
description: >-
  Use for DF’s engineering and operations requests, especially fixing or measuring a user-visible path, reviewing or syncing a fork, preparing a PR, creating a myServices service, verifying delivery, changing managers, or planning any UniFi operation. Apply even when DF omits the skill name. Includes feature development, incident diagnosis, CI/CD, release and post-merge closeout. Skip generic questions unrelated to DF’s work.
---

# DF workflow

Start with what DF wants to be true when you stop, and what observation would prove it. A direct question deserves a direct answer. A tiny correction rarely needs a plan. Use only the parts of this workflow that change the work.

## How DF normally takes work from idea to use

Trace a concrete need through its existing owner, find the smallest supported way to satisfy it, compare what users gain and lose, and prove it at the requested boundary. Prefer improving a path DF already operates over adding another thing to maintain. Optimize elapsed time with independent work, not by skipping proof.

| If the work is… | Usual path, only as far as authorized |
|---|---|
| Feasibility or design | Inspect the real constraint → compare supported options against the same case → recommend or show why to leave it alone. |
| A product change | Reproduce or define the behavior → short-lived topic → focused diff, tests and owning docs → PR and review → verify merge and leave a durable record. |
| A service | Verify the published image → prepare a Git recipe and README → validate without starting → hand off. Deployment is a separate decision. |
| An incident or rollout | Compare intended and observed versions → isolate the first mismatch → correct its source → verify the actual user path and recovery. |

## Establish the boundary before acting

Check the special pre-contact rule below before using tools. Read applicable instructions and DF’s previous corrections before planning. Identify who owns the behavior or resource, the effective target, and its baseline. Distinguish observed facts from assumptions. Resolve cheap unknowns directly within scope. If a choice changes the outcome, explain the concrete alternatives, recommend one, and ask only for the missing decision.

Research is not implementation. Preparing a PR is not publishing it. Treat commit, push, PR publication, merge, release, deployment, and cleanup as distinct actions. Check what automation will do **before** triggering it. If publishing would deploy outside scope, prepare the change locally and explain the trigger. “I deployed; measure” means measure that deployment, not replace it.

Proceed with requested small, reversible local work while protecting unrelated edits. Honor explicit end-to-end authority and act when stated conditions are verified; don’t ask twice. Never infer permission from access, examples, or this skill. Without authority, stop before external changes, new deployments, destructive actions, spending, or scope expansion. Continue independent authorized work.

Follow controlling policy and DF’s current explicit scope together. This skill replaces neither local rules nor agent-ops. If instructions cannot both be satisfied, flag the conflict rather than silently overriding either.

### Before any UniFi contact

**Notify DF before every new UniFi operation**, including a read, test, or delegation. State the target, method, scope, and likely impact. Prefer an external observation when it answers the question. For recurring work, disclose frequency, duration, scope, and how to stop it. Report the outcome afterward, including failures and any remaining effects.

Notice is not permission. Obtain explicit permission for changes, installations, log destinations, or enforcement. A read does not cover a follow-up test. If the target or method changes, notify again before proceeding.

## Choose the relevant guide

- Use T3 Code for engineering, including coding and review. If unavailable, say so; continue permissible analysis without silently switching routes. See [Coordination](references/coordination.md) for T3, agent handoffs, GitHub identity, bot capacity, and private versus public artifacts.
- [Engineering](references/engineering.md): fixes, features, performance, review, upstream sync, and contributions.
- [Lifecycle](references/lifecycle.md): choose the owning repo, branch, prepare a reviewable PR, merge conditionally and make outcomes discoverable.
- [Service authoring](references/service.md): prepare a service definition without starting it.
- [Delivery](references/delivery.md): establish what reached users, control rollout risk, or transfer management.

## Report at the requested stopping point

Default to concise Taiwan Traditional Chinese for DF and English for engineering artifacts and documentation, unless directed otherwise or writing localized content. Lead with the result. Give relevant links, including direct PR URLs, exact versions or revisions, what was tested, and what remains unknown. Mention material risk, recovery, and the next decision only when useful. Never turn a local result into a claim about production.
