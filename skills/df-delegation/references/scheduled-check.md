# Replace a missing watch with a scheduled check

Use only when Mono offers `schedule`, follow-up is authorized and [recovery](mono.md#thread-runs) confirmed that no watch is active. Look for an existing schedule on the same run first. Use `everyMinutes`, set `expiresAt` past the expected finish and save the schedule ID with the receipt. Before relying on it, name who will check the run themselves and by what deadline. Without that supervisor, report the gap instead.

The `check` only observes the exact run. Set its exit codes yourself:

- **1**: confirmed still working, including on delegated or background work this run owns, with no pending question. No model starts.
- **0**: ended, replaced by another run, needs input or waiting for an unconfirmed cause. The output should say which.
- **2**: could not observe, or the answer was malformed or unknown. Never pass on a command's own code, since `t3` exits 1 on its own errors. Mono reports check errors once, after three in a row.

This example covers one thread run on the T3 server's machine, for a T3 CLI tested with v0.1.18. Set `thread`, `run` and a private temporary file in `out` at the top. In T3, `waiting` also covers delegated and background work, possibly left from an earlier run. Only tasks that all name this run count as its progress. For stale, mixed or unnamed tasks, inspect the thread and settle who owns them. The example cannot see a blocked delegate or a sign-in that background work waits for, so the supervisor still matters.

```sh
state=$(t3 thread show "$thread" --messages 0 --json) || exit 2
printf '%s' "$state" | jq -e --arg t "$thread" --arg r "$run" '
  .thread | select(.threadId == $t and (.pendingRequestCount | type) == "number")
  | (.activeRunId // .latestRunId) as $now | .status as $s
  | if ($now | type) != "string" then empty
    elif $now != $r then "different run"
    elif .pendingRequestCount > 0 then "needs input"
    elif $s == "waiting" then
      [.pendingBackgroundTasks[]? | select(.awaited == true or .kind == "subagent" or .kind == "background_task")]
      | if length > 0 and all(.runId == $r) then "working" else "waiting, cause unconfirmed" end
    elif $s | IN("queued", "preparing", "starting", "running") then "working"
    elif $s | IN("completed", "failed", "interrupted", "cancelled", "rolled_back") then $s
    else empty end' > "$out" || exit 2
grep -qx '"working"' "$out" && exit 1
cat "$out"
```

## End it

- **Exit 0 starts a turn at every interval.** In the first one, verify the run, its delegates and effects, or surface the question. Record that, then delete the schedule before ending the turn. Restore one wait only if work continues, such as after an answer.
- **Don't pause it.** A paused schedule never expires, so it never even tries to follow up.
- **Expiry only attempts a last notice** unless the schedule was deleted first. If the conversation stays unavailable, Mono gives up, records a miss and ends the schedule. If the notice arrives, report what is unresolved and who checks next. Don't restart the work.
- **If the deadline passes in silence**, the supervisor checks the run directly. Report any missed delivery along with the run's actual state.
