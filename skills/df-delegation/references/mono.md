# Working from Catalina Mono

Use a narrow native delegate for separable analysis of supplied evidence and an existing workflow for repeatable checks. Send repository implementation, code review, tests or persistent engineering work to T3. Keep responsibility for integrating the result; don't duplicate the delegated work.

## Optional native profiles (config v3)

Choose capabilities, not a profile per role. These two examples disable delegation for their specific tasks. Merge entries only with separate configuration approval; preserve other entries.

```yaml
agent:
  subagents:
    permissions:
      brief-only:
        level1:
          tools: []
          plugins: []
        level2:
          callables: []
          plugins: []
        network: false
        workspaceWrites: false
        execution: false
        delegation: false
        promptOverlay: "Use only supplied evidence. Report missing inputs."
      local-reader:
        level1:
          tools: [read, glob, grep, fuzzy_search]
          plugins: [builtin-local-tools]
        level2:
          callables: []
          plugins: []
        network: false
        workspaceWrites: false
        execution: false
        delegation: false
        promptOverlay: "Inspect only the named local targets. Report evidence, not edits."
```

For `subagent_delegate`, set `permissions` explicitly. For a workflow `agent()` step, set `profile` instead. Select the model separately. Use `brief-only` for supplied text or `local-reader` for named files. State the selected profile's limits in the brief; native permissions do not travel with a message.

Check the effective capabilities before dispatch. Never assume `restricted` means offline or brief-only. An overlay guides behavior; it cannot sandbox a process or restrict file paths. If a preset is absent, broader than expected or cannot enforce a required boundary, don't substitute a default. Work solo if permitted or report the missing capability.

## Send an engineering unit to T3

Continue a safe existing assignment; start fresh for independent review. For a new launch, check authority, project, workspace and [harness routing](harness-routing.md). With T3 CLI v0.1.17 use the project ID or path, a distinctive task and revision as title, and the approved provider instance ID and model slug. Pass the full sanitized brief via stdin (`-`). Add `--option "id=value"` per supported, approved option; omit it for optionless routes.

```sh
printf '%s\n' "$brief" | t3 thread start "$project" - --title "$title" \
  --provider "$provider" --model "$model" --json
```

Record the project ID and returned thread ID (`thread`). Capture the run or turn ID from the receipt or thread state and tie it to the brief revision and candidate. Inspect privately:

```sh
t3 thread show "$thread" --json
t3 thread configure "$thread" --json
```

`configure` without change flags reads the selection. Verify provider, model, options, effort, workspace, state and latest owner input. Accept only the matching project, thread, turn and artifact, not the latest reply by default. If uncertain, check `t3 thread list --project "$project" --json` by task, revision and launch time. Follow [T3 recovery](t3.md#recovery) before retrying. Don't assume the CLI exposes in-thread child APIs.
