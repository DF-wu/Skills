# Optional Catalina Mono permissions

For native work, choose the smallest capability set that can complete the brief. Keep the role in the brief: the same reviewer might need only supplied text today and local files tomorrow. For an external T3 assignment, use the [T3 route](t3.md) instead. Native permissions do not travel with the message.

## Config v3 fragment

Example only. Merge these named entries into the existing permissions map only with separate configuration approval. Preserve other entries.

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

## Select explicitly

For `subagent_delegate`, set `permissions` to `brief-only` or `local-reader`. For a workflow `agent()` step, set `profile` to the chosen name instead. Select the authorized model separately. Send the complete brief in either case, including no onward delegation.

Check the effective capabilities before dispatch. Never assume `restricted` means offline or brief-only. An overlay guides behavior; it cannot sandbox a process or restrict file paths. If a preset is absent, broader than expected or cannot enforce a required boundary, don't substitute a default. Work solo if permitted or report the missing capability.
