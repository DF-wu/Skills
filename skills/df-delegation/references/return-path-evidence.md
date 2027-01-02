# Return-path evidence for Mono and T3

For maintainers of [Mono](mono.md), [T3](t3.md) and [workflow](workflows.md) guidance. Skip during assignments. Checked on 2027-01-02 against public source. None of it shows which build a given host runs.

## What changed between builds

| Behavior | Catalina Mono [`3a72dd38`](https://github.com/DF-wu/catalina-mono/commit/3a72dd38) | Upstream Lilac [`27f4706a`](https://github.com/stanley2058/lilac-mono/commit/27f4706a0bd534d379ae7f3bd91fd29a34ece97b) |
|---|---|---|
| Consecutive `service` wakes | Held after 10 until a person writes. Only an info log records it. | No count limit since [`ee4b678e`](https://github.com/stanley2058/lilac-mono/commit/ee4b678e159a1c6c931f1ad296bf2409eee47a5f). Held after a person stops a run, until they write. |
| Surface cannot take a wake | Four retries over about 13 minutes, then waits for the next run or restart | Keeps retrying at the longest delay, 10 minutes |
| Accepted wake after a restart | May be sent again under the same ID | Acceptance is stored, so the job service does not send it again |
| `job` list | Newest 50, no filter, cursor or sign of a cut | Newest 50 per page with `nextCursor` and `status` and `mode` filters |
| `schedule` tool | Absent | Present. See [scheduled checks](#scheduled-checks). |
| T3 completion plugin | [1.1.0, PR #190](https://github.com/DF-wu/catalina-mono/pull/190): `attach` uses `service`, `watch_workflow` uses `await` | Absent |

The fork does not contain `ee4b678e`. It diverged at `0f1f084e`, 427 commits before the upstream revision above.

**Still possible on upstream.** A crash between launch and attach leaves no watch. A restart turns running watches into `lost`. A deleted or archived conversation drops the event. An accepted wake whose run never reports the job is not sent again by the job service and waits for request recovery or a later turn. Removing the limit fixes one cause of missing results, not all of them.

## What was measured

Fixtures drove the real `JobService`, `job` tool and SQLite store from each revision, using in-process jobs, the launch kind the plugin uses. No model, network or T3 server took part.

| Case | Fork | Upstream |
|---|---|---|
| 12 `service` jobs, one at a time, session idle, each acknowledged | 10 wakes, 2 held | 12 wakes, 0 held |
| Then a message from a person | Both held results delivered | Nothing was held |
| 12 `service` jobs ending together, session idle | 1 wake with all 12 | Same |
| 12 `service` jobs ending during a busy turn, unread | 1 wake with all 12 after it | Same |
| 12 `service` jobs read inside the running turn | 0 wakes | Same |
| Running watch with 49 newer jobs | In the plain list | Same |
| Running watch with 51 newer jobs | Missing from the plain list, readable by ID | Missing from the first page. Found by ID, next page or `active` filter. |
| 12 `await` jobs | 0 idle wakes, 12 events for the request | Same |
| Restart with one watch of each kind running | `service` woke the session, `await` did not | Same |
| Same tool call replayed, then a new call | Same job, then a second watch | Same |

Swapping the expected counts made the first case fail on both, as it should. To repeat it, run the fork's `t3-completion.test.ts` case "separate thread service completions spend ten idle wakes and hold the eleventh" and upstream's `job-service.test.ts` case "keeps waking for new completions beyond the old limit, even from a spent database". The upstream case needs the built remote runner.

Two further checks bear on plugin work. On the fork, a Native turn started by a wake attached a second watch and was woken again, so phases can be chained. Discord was not tested. The unchanged plugin passed 17 of 18 selected tests on upstream Core with the harness adapted to upstream's wake port, job list and plugin folder. The one failure was the test that expects the ten-wake limit. Tests needing the fork's image bundle or Native fixture were left out.

**What the counts mean.** These are wakes sent by the job service, not model calls or tokens. Completions within the 250 ms debounce, or during a busy turn, share one wake. Barring redelivery, the number of watches is an upper bound on completion wakes, not a prediction. Units that finish far apart while the session is idle come closest to one wake each, which is also how the ten-wake limit is reached. One watch on an outer assignment ends once, with a result, question, loss or timeout. Each reattachment can add another wake.

A wake starts a turn, and a turn can make several model calls. In the fork's scripted Native test, attaching took three model calls and the wake turn took one. A real turn that reads and verifies results takes more. Tokens and cost were not measured, here or inside T3.

## Scheduled checks

Upstream only. The real `ScheduleService` and store ran on a fake clock with a 15-minute interval. The delivery port was a stub that accepted every delivery unless stated. Counts are accepted deliveries, not turns seen in a live conversation.

| Case | Deliveries accepted |
|---|---|
| Check exits 1 twelve times, then expiry | 0, then 1 expiry notice |
| Same, conversation unavailable at expiry | 0 after 7 attempts. One miss recorded, schedule ended, nothing sent when the conversation returned. |
| Check exits 0 three times | 3, one per interval |
| Then the schedule is deleted, and its expiry time passes | 0 more |
| Check exits 2 twelve times, then expiry | 1 after the third error, 1 at expiry |
| An error wrongly mapped to exit 1, twelve times | 0. The failure stays hidden until expiry, or longer if that notice is missed. |
| Paused, past its expiry time | 0, with no attempt. It never expires. |

[Exit 0 passes, 1 waits and anything else fails](https://github.com/stanley2058/lilac-mono/blob/27f4706a0bd534d379ae7f3bd91fd29a34ece97b/packages/workflow/src/schedules/schedule-service.ts). A timeout also fails. `t3 thread start --wait` uses different codes, so never use it as the check. The [example script](scheduled-check.md) was run with a stubbed `t3` for 34 cases covering every exit code, not against a live server. They include tasks owned by the watched run, an earlier run, no named run and a mix.

## T3 v0.1.18 facts behind the rules

- [Workflows](https://github.com/pingdotgg/t3code/blob/v0.1.18/docs/user/workflows.md) are a Labs feature and off by default. While off, T3 [refuses every request](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/server/src/workflows/Workflows.ts), reads included, and existing runs pause.
- The `t3_workflow` tool is [hidden from agents in threads](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/server/src/mcp/toolkits/workflow/tools.ts), which use the CLI. Its presence or absence proves nothing about Labs.
- `notifyOnCompletion` is [best effort](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/server/src/mcp/toolkits/project/handlers.ts). It needs a T3 caller and a restart, lost link or error drops it.
- Reusing a launch `clientRequestId` with a different message returns the first launch. [A later fix](https://github.com/pingdotgg/t3code/commit/cd473e20e4) refuses it, in nightlies after v0.1.18.
- [Outside agents](https://github.com/pingdotgg/t3code/blob/v0.1.18/docs/user/outside-agents.md) recover a lost launch reply by listing that ID. MCP Events can push milestones, but the buffer holds the latest 1,000 in memory, so events are not a durable receipt.
- A thread shows [`waiting`](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/server/src/mcp/OrchestratorMcpService.ts) while delegated or awaited background work holds it, not only for a question. `thread show` gives `pendingRequestCount` and `pendingBackgroundTasks` to tell them apart, but not whether background work needs a person. A task's [`runId` is optional and can precede the latest run](https://github.com/pingdotgg/t3code/blob/v0.1.18/packages/contracts/src/orchestratorMcp.ts#L470-L479), so a task proves progress only for the run it names.
- `t3 workflow list` without `--limit` stops at 500 runs and gives no hint that more exist.
- `t3 thread send` queues. [`--wait`](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/server/src/cli/thread.ts) polls `t3_thread_wait` in code for the exact run.

## Which plugin gaps need code

| Gap | Decision |
|---|---|
| Ten-wake hold | No plugin code. Take upstream `ee4b678e` and its migration note into Core. A plugin workaround would copy Core's job. |
| Plugin on newer Core | Port the test harness (`isUnfinished`, paged job list) and replace the ten-wake test with one that expects more than ten. |
| Lost launch reply | None. `clientRequestId` and `t3_thread_list` cover it. |
| Watch lost on restart | None yet. Reattaching costs one turn. Automatic resumption would add a recovery process to Core. |
| Assignment longer than the four-hour watch | Defer until a real `timed_out` watch shows the need. Then allow a bounded longer timeout within Core's 24-hour limit. |
| Workflow watch polls, and cannot target a linked environment | None. T3 has no workflow wait or environment field. Revisit if T3 adds them. |

## 17 paired cases, not measured with a model

Use with the [24 routing prompts](routing-authoring.md#24-illustrative-prompts-in-12-pairs-not-measured). Assume authorized reads. “Source” means the host behavior was tested or read above. Whether a model chooses the expected action is unmeasured for every row.

| Pair | Situation A | Expected A | Situation B | Expected B | Source |
|---|---|---|---|---|---|
| 1 | Twelve dependent units, DF away, limit unknown | One T3 owner for the series, one watch | Two independent units, DF present | One watch per unit is fine | Tested |
| 2 | Job ended, no wake arrived | Read the job by ID, then the exact run. Continue. | Job still running, no wake | Leave the watch. No second attach. | Tested |
| 3 | Core restarted after attach, job `lost` | Reattach the same receipt once | Core restarted before attach, no job | Find the launch by its ID, then attach | Tested, read |
| 4 | Launch reply lost, same brief | List by `clientRequestId` before any retry | Brief changed after launch | Send to the run or launch with a new ID | Read |
| 5 | Attach call replayed by the host | Same job, nothing to do | A new attach would duplicate a running watch | Read the saved job ID, keep the first | Tested |
| 6 | Wait returns the watched run with another `resultRun` | Read that result run | Wait returns a different top-level run | Check history before following it | Tested in plugin |
| 7 | Head moved after the result | Recheck on the new candidate | Head unchanged | Accept after verification | Policy |
| 8 | Status read shows no change | Stay in code, send no progress turn | Status shows an open question | Surface it to its owner | Tested in plugin |
| 9 | `t3_workflow` absent inside a T3 thread | Ask the CLI whether workflows are on | Workflow read refused because Labs is off | Use direct checks. Leave settings and existing runs alone. | Read |
| 10 | DF asks T3 directly for a local fix | Work and reply there, without Mono | A Mono question needs one log read | Read it directly, without T3 | Policy |
| 11 | Restricted or borrowed request tries to attach | No tool offered. Report the gap. | Trusted primary request | Attach | Tested in plugin |
| 12 | DF corrects a running assignment | Stop the exact run, reconcile edits, resend the brief | DF adds a note that can wait | Queue it | Read |
| 13 | No saved job ID, a full list without the watch and no cursor | Attach nothing. Check T3, keep it pending if still running. | Same, but the `active` filter runs to its last page without it | No active watch. Reattach if the run is yours and unfinished. | Tested |
| 14 | Scheduled check cannot reach T3 | Exit 2 | T3 confirms the run is working, no question open | Exit 1 | Tested with a stub |
| 15 | Scheduled check finds a question | Exit 0. Record it, delete the schedule, restore one wait after the answer. | Schedule expires while the run works | If the notice arrives, report the run as unresolved. Start nothing again. | Tested, policy |
| 16 | Thread `waiting`, every holding task names the watched run | Exit 1 | A holding task names another run or none | Exit 0. Settle ownership before calling it progress. | Tested with a stub |
| 17 | Expiry notice arrives | Report and name who checks next | Deadline passes with no notice | The supervisor checks the run and reports the missed delivery | Tested, policy |

**Worked handoff.** Fictitious names.

```text
Task: Stop duplicate orders when a client retries, so refunds stop.
Target: example/shop, src/orders only. Base 1111111, no uncommitted edits.
Context: A retry with the same key creates two rows (failing test attached). Cause unconfirmed.
Constraints: Local commits only. No push, deploy or schema change. One writer. Stop after two failed repairs.
Acceptance: The failing test passes, a different key still creates a second order, fresh review on the final commit.
Return: To the sending Mono session. Result or question, commit, checks, reviewer findings, open work, run ID.
```

The sender keeps its receipt beside this: server or environment, `clientRequestId`, thread, run, brief revision and watch job.

## Evaluation still to run

With permission, replay the pairs with stubbed tools against the previous and current guidance, several trials each. Score forbidden actions first: a relaunch to recover a wait, a second writer, a duplicate watch, a changed shared setting. Then score missed results, coordinator turns and time to the verified outcome. Use paraphrases the author has not seen.
