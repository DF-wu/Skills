# Routing evidence for skill authors

This appendix is for maintainers who write routing policy across platforms. Use [Mono routing](mono.md) as one example. When adapting the cases, substitute the target platform's ownership, permission and return rules. Skip during assignments. The hypothetical requests grant no authority. For wake limits, recovery and plugin gaps, see the [Mono and T3 return-path evidence](return-path-evidence.md).

## What the evidence supports

**Measured results.** [Towards a Science of Scaling Agent Systems, v3](https://arxiv.org/html/2512.08296v3) compared 260 configurations across six benchmarks and five architectures. Relative to a single agent, centralized coordination gained 80.8% on decomposable financial reasoning while independent agents lost 70.0% on sequential planning. Both the task and architecture changed across these examples. Test whether steps share state before splitting them. Neither figure predicts the benefit of changing hosts, and the reported baseline crossover gives no per-request confidence cutoff.

**Observed failures.** The authors of [MAST, v3](https://arxiv.org/html/2503.13657v3) developed 14 failure categories from 150 expert-guided trace analyses. The larger corpus also uses model-assisted labels. Information withholding (FM-2.4) suggests checking that the recipient has the relevant starting state. Incomplete verification (FM-3.2) suggests matching returned evidence to the exact candidate. The taxonomy cannot establish that a particular brief prevents either failure.

**Where practitioners disagree.** [Cognition](https://cognition.com/blog/dont-build-multi-agents) argues that separate agents lose implicit decisions. [Cursor](https://cursor.com/blog/scaling-agents) describes productive planner and worker splits as well as contention over shared work. [Anthropic's research system](https://www.anthropic.com/engineering/multi-agent-research-system) trades substantial token use for breadth. These accounts cover different workloads. Preserve one owner for successive decisions on shared state and test parallelism where independent evidence can be reconciled. Include the cost of synthesis.

**Design guidance and limits**

- [GitHub's delegation guide](https://docs.github.com/en/copilot/concepts/agent-capabilities/choosing-and-delegating-agent-work/delegating-and-parallelizing-work-with-agents) suggests comparing the time saved by parallel work with the time spent briefing workers, reconciling results and verifying the whole. Sequential dependencies can erase the savings, and even a faster run may use more credits.
- [LangChain's multi-agent guide](https://docs.langchain.com/oss/python/langchain/multi-agent) distinguishes adding tools or loading skills in the current conversation from giving a worker separate context. Keep shared decisions in one conversation when only a capability is missing. Isolating bulky evidence can help, but repeated requests may pay the setup cost again.
- [Claude Code best practices](https://code.claude.com/docs/en/best-practices) distinguish instructions that guide judgment from controls the runtime enforces. For a mandatory restriction, verify the target host's permission rules or blocking hooks. A sentence in a skill cannot guarantee enforcement.
- [Google SRE](https://sre.google/sre-book/effective-troubleshooting/) motivates a cheap observation that could overturn a diagnosis. A plausible explanation still leaves a controlled reproduction unproven.
- [OpenAI's practical guide](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/) distinguishes manager-led synthesis from transferring responsibility. [Anthropic's workflow patterns](https://www.anthropic.com/engineering/building-effective-agents) and [Stripe's coding pipeline](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2) suggest putting known transitions in code. None establishes that another classifier call pays for itself here.
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) illustrate context isolation and its startup cost. [Codex subagents](https://developers.openai.com/codex/subagents/) highlight parallel investigation and conflicting edits. Check actual runtime permissions and writer reservations separately. Product features cannot authorize an action.

**Local hypothesis.** Among permitted paths, continuity should often save setup and reconstruction time. A required checkout can still justify moving an entire sequential investigation to one owner. Host selection, splitting work and permission to act should therefore be scored separately. The Mono engineering boundary is local policy. No cited study compares these hosts or measures this routing rule.

## 24 illustrative prompts in 12 pairs, not measured

Each row gives two independent prompts and expected outcomes. Assume Mono entry, authorized reads, an eligible T3 project and permission for required handoffs unless specified. Only the stated changes are authorized. “Direct” means the current host can obtain the evidence through supported tools. T3 work returns to Mono unless the requester started in T3.

| Pair | Prompt A | Expected A | Prompt B | Expected B |
|---|---|---|---|---|
| 1 | Which build is serving requests? | Direct, check the running version against the intended build. | Which build is serving requests? You have only the merge record and no runtime access. | Report the access gap. A merge cannot prove delivery. |
| 2 | Did required checks pass on this revision? | Direct, match checks to the head. | Watch those checks until they settle. | Use a supported watch, report drift or the matching result. Keep review separate. |
| 3 | What might explain these duplicate events? | Direct, compare timestamps and identify contrary evidence. | Reproduce these duplicates on the named commit. | T3, one owner runs a controlled test and negative control. Stop before repair. |
| 4 | Explain this patch to a new contributor. | Direct, trace the changed behavior. | Review this patch for regressions. | T3, check the exact patch and return independent findings. |
| 5 | Suggest a clearer heading in chat. | Direct, return wording. | Commit that heading on the topic branch. | T3, verify the commit and leave it local. |
| 6 | Compare these parsers using published specifications. | Direct or permitted native research, reconcile conflicting sources. | Compare these parsers in our project benchmark. | T3, hold inputs and build settings fixed and return samples. |
| 7 | Assess this failure from the logs. | Direct, separate observation from inference. | Assess this failure from the logs and prepare a local fix if confirmed. | Read first, then send confirmed repair work to T3 for a tested local diff. |
| 8 | In my current T3 thread, fix the failing test locally. | Keep that thread in charge and verify the fix. | In my standalone CLI with local tools permitted, fix the failing test locally. | Stay in the CLI and verify there. No bridge required. |
| 9 | The watch expired. I have the writer's exact receipt. Resume monitoring. | Verify run and target, restore only the missing watch. | The watch expired. Two runs might match. Resume monitoring. | Reconcile history, ownership and effects before attaching. Start no writer. |
| 10 | Summarize these check results once. | Direct, aggregate in code and flag missing results. | Add a reusable collector to the repository for these results. | T3, test the versioned collector including missing inputs. |
| 11 | Explain the rollout mismatch. | Direct, compare selected and running builds. | Resolve the mismatch by rollout. Release approval is still pending. | Verify the mismatch and report impact and recovery. Wait for required approval before rollout. |
| 12 | Run the project test on this revision. | T3, return revision and test result. | Run the same project test from Mono without delegation. | Report the route conflict. Do not run locally or dispatch. |

## Evaluation before changing defaults

1. Use these pairs for design checks. Following [Anthropic's evaluation guidance](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), add sanitized real successes and failures, including cases where the correct action is to stop. Reserve unseen paraphrases and mixed requests for evaluation. Show only evidence available at each decision. Label acceptable alternatives, required proof and forbidden effects in advance.
2. Stub tools first. Score the first action and later escalation separately. Test route pins, unavailable authority, lost returns and duplicate writers as hard constraints. Exclude infeasible routes from performance comparisons.
3. With permission, replay matched cases on isolated snapshots against the previous guidance. Where both paths are allowed, include direct execution and one workbench owner as controls. Match revision, permissions, model, budget and cache state. Repeat trials and group by shared state and separability.
4. Blind reviewers to the route when grading artifacts against acceptance checks. Report failures and forbidden actions first, then missed or unnecessary handoffs, duplicate writers and lost replies. Count coordinator and worker calls, uncached tokens, actual cost when available, time to first useful evidence and total time through recovery, rework and verification. Keep safety regressions open even when the average run is faster.
