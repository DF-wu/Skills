# Engineering

## Find the behavior that decides success

Start at the caller DF actually uses. Record the target revision, relevant configuration, inputs, and observed result. Trace the request through routing, validation, storage or upstream calls, response shaping, client state, and rendering as applicable. Look for the first point where actual behavior diverges from the contract. A correct response in isolation does not prove the client received or displayed it.

Make the failure repeatable before editing. State the expected result and choose a negative control that would catch an overbroad fix. For a feature, demonstrate the missing behavior and an existing use case that must remain unchanged. If reproduction is blocked, identify the missing condition; distinguish a plausible diagnosis from a verified cause.

For example, if a cleared filter returns after refresh, compare the outgoing query, persisted preference, and rendered selection. If the client drops an explicit empty value, preserve it at serialization rather than changing the server default. Verify that clearing survives a reload **and** that a first visit without a preference still gets the default.

## Make the smallest complete change

Apply ponytail judgment: reuse the existing path before adding another. Fix the owning layer. Don’t invent a setting, adapter, or framework to avoid a direct correction. “Simple” still includes affected consumers, types, fixtures, tests, and documentation. If a contract changes, check older clients and saved state, including what happens if the previous build returns.

Prefer the maintained official upstream implementation when adequate. Verify the behavior in the version actually available to the target, not just in unreleased documentation. If adoption would break a supported consumer, show the incompatibility and choose a compatible path or surface the decision. Preserve a way back.

Rerun the witness and control. For UI changes, exercise the actual interaction at relevant widths, with keyboard and pointer where applicable. Check loading, empty, error, retry, and refresh behavior where they differ. A disabled button that never recovers after failure is still a defect even if duplicate submissions stopped.

## Compare equivalent work

For performance, hold input, environment, cache state, concurrency, and output quality constant. Repeat comparable runs, separating cold from warm. Measure what DF notices as well as total completion, failures, and recovery. Report the sample size and variability, not just the best run.

If streaming shows the first result sooner but extends completion, report both. Check cancellation and retry for duplicate work. If a faster path silently returns fewer records, reject the comparison. If DF asked only for measurement, stop with the evidence.

## Review and close the loop

Read the full diff against the intended base at the exact head. Check changed behavior, omitted consumers, and relevant test coverage. Seek independent review through the authorized route where risk warrants it. Investigate material findings yourself against that revision; don’t equate bot approval with correctness or let cosmetic nits displace defects. Recheck the affected evidence if the head moves. Use this project’s branch, review, and merge rules only here.

Return findings to the actual issue or PR when authorized. Independently verify acceptance before closing a closeable issue. Keep unresolved defects and test debt open with reproduction, the needed fix, and a concrete acceptance check. Never merge or close a PR unilaterally to tidy a review queue.

## Sync or contribute

For a fork sync, refresh both sides and check what was superseded, reverted, or already incorporated. Prefer upstream behavior on shared paths. Resolve conflicts by comparing intent and testing retained differences. If a resolution would discard consequential fork-only behavior, show the concrete loss and ask before choosing.

For a contribution, reproduce on current upstream and search for an existing fix or active proposal first. If already fixed, link the change and identify whether the target release contains it. Otherwise prepare a minimal, generally useful patch and a concise draft linking the problem, reproduction, and verification. Write upstream only when that destination and action are explicitly authorized.
