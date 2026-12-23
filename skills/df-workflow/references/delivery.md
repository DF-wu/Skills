# Delivery

## Find the last proven boundary

Start at the outcome DF requested. If the question is whether CI produced a build, stop there. If it is whether users have the fix, distinguish each boundary and follow the evidence until the requested path is verified or the trail breaks.

1. **Source:** identify the intended repository, ref, revision, and effective configuration change.
2. **CI:** match the run to that revision and relevant job. A passing test job need not publish anything.
3. **Artifact:** identify the output by build ID, image digest, or equivalent immutable evidence. A mutable tag alone cannot identify the running build.
4. **Manager:** establish which revision and configuration the controller actually fetched, including overrides. A successful webhook only proves receipt.
5. **Runtime:** compare the active build fingerprint and effective non-sensitive settings with the intended result. Check for mixed replicas when applicable.
6. **User path:** exercise a representative request through the route and client DF uses. Choose a result that the previous build would not produce.

If the manager fetched the right source but the old image still runs, investigate image resolution and recreation policy rather than pushing an empty commit. If the running build is correct but the client disagrees, isolate routing, cached assets, and client state before proposing a rollout.

## Distinguish delivery channels

A working web preview proves that preview. Check the production alias destination and the build served there. For example, verify that a hard reload through the alias still exposes the corrected action and that using it persists the expected result. A green health endpoint cannot prove that.

For Skills, distinguish canonical source, the synchronized physical export, and the installed consumer. Compare content and referenced files at each boundary. Confirm which copy the consumer discovers. A current source and stale export indicate a synchronization gap; a current export and stale installed copy indicate a different problem. Don’t patch a running container to make them appear aligned.

For a site with a separate production branch, trace development → preview → promoted commit → deployment status → tag and aliases → public route. Check protection and any deliberately pinned preview separately. If the project requires a back-merge, verify ancestry and avoid duplicating content. Do not impose this branch model on an image pipeline.

For `DF-wu/Skills`, maintain prompt-only skills under `skills/<name>/`. For an imported tool, identify the real source, dependency revision and export rules. Verify the regular exported files can be consumed without private dependency access. Updating source, moving a pin, publishing an export and updating a host installation are different actions. Preserve the host-managed installation path.

## When designing CI/CD, not executing it

Prefer existing GitHub Actions and registry outputs over maintaining a new build system. Check actual included capacity; do not silently use paid overage or build locally on exhaustion. Keep desired non-secret configuration in Git and operational approvals and secret values in the appropriate manager. Trace code changes, definition-only changes and image-only updates separately.

DF's preferred design separates bounded parallel image prefetch from deployment. Evaluate eligible, reversible stateless changes when ready rather than imposing a nightly window. Gate major versions, migrations, databases and unknown risks. Revalidate the current candidate and policy after an offline period; never skip required intermediate migrations. These are design preferences, **not** evidence of enabled automation or permission to enable it, pull images or deploy.

## Establish ownership and impact before triggering work

Identify the single controller. If TrueNAS Apps owns the workload, leave it there; a request to update a service does not authorize a takeover. For Git-managed services, determine the actual watched ref, paths, automation, and refresh behavior before publishing or merging. Don’t assume a timer, branch, tool, or approval rule. Never bypass the owner with live Compose commands.

An image-only refresh may leave changed Compose settings untouched. A Git sync may change the definition without replacing a cached image. Compare desired and fetched definitions, managed environment overrides, host files, and persistent state separately. If drift changes the impact, stop and explain what would be overwritten. Don’t copy secrets into the report.

Scale preflight to consequences, not line count. A one-line environment edit can recreate an entire stack. Identify affected users, interruption, dependency order, recovery owner, and the observation that would stop the change. If the actual blast radius exceeds authority, keep the prepared work and ask about that difference.

## Recover deliberately

Distinguish rollback of code or configuration from restoration of data. Before a migration, verify a usable recovery point, compatibility with the prior build, and how writes before and after cutover will be preserved or reconciled. Restoring yesterday’s snapshot can erase today’s writes. If recovery depends on unapproved data loss, stop before migration. Agree on a bounded verification window and failure threshold appropriate to the workload.

For an explicitly authorized manager transfer, pilot one bounded workload without an incidental upgrade. Preserve names, storage, identity, and configuration. Quiesce the old controller before enabling the new one; never allow both to reconcile the same workload. Verify existing records, an authorized write and readback if appropriate, and a repeatable next sync without unexpected replacement or data loss.

On a mismatch, halt expansion. Within the approved runbook, prevent further conflicting writes, preserve evidence, and return control only if the authorized recovery path remains safe. Otherwise report the last good state and the decision needed. Keep old resources intact until cleanup is separately authorized.
