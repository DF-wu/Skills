import { execFileSync } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";
import { checks, valid, verdict } from "./lib/review.mjs";

const [base, head, mode, receipt, ...extra] = process.argv.slice(2);
const workflow = "df-skills-review";

function cli(...args) {
  return JSON.parse(execFileSync("t3", ["workflow", ...args, "--json"], {
    timeout: 15000, stdio: ["ignore", "pipe", "ignore"],
  })).run;
}

async function verify() {
  if (!valid(base, head) || extra.length || (mode === "--watch" ? !receipt : receipt !== undefined)) {
    throw new Error("Expected BASE HEAD [--workflow | --watch RUN_ID]");
  }
  if (mode === undefined) {
    const results = [];
    for (const [name, check] of Object.entries(checks(base, head))) {
      const issue = await check();
      results.push(issue);
      if (name === "ancestry" && issue) break;
    }
    return verdict(base, head, results);
  }
  if (mode !== "--workflow" && mode !== "--watch") throw new Error("Unknown mode");

  const runId = receipt ?? cli("start", workflow, "--key", `v1-${base}-${head}`,
    "--input", JSON.stringify({ base, head })).runId;
  if (!/^[a-f0-9]{32}$/.test(runId)) throw new Error("Check the workflow receipt");
  console.error(JSON.stringify({ workflow, runId }));
  for (let attempt = 0; attempt < 6; attempt++) {
    if (attempt) await sleep(2000);
    const run = cli("show", runId);
    if (run.runId !== runId || run.workflow !== workflow || run.version !== 1 || run.retired) {
      throw new Error("Wrong or retired workflow run");
    }
    if (run.status === "running") continue;
    if (run.status !== "completed") throw new Error(`Inspect ${run.status} run`);
    const result = run.result;
    if (result?.base !== base || result.head !== head || !Array.isArray(result.issues) ||
        result.action !== (result.issues.length ? "hold" : "review")) {
      throw new Error("Check run input and result");
    }
    return result;
  }
  throw new Error("Still pending, keep the receipt");
}

try {
  const result = await verify();
  console.log(JSON.stringify(result));
  if (result.action === "hold") process.exitCode = 1;
} catch (error) {
  console.error(error.cmd ? "T3 unavailable or uncertain, reconcile before retry" : error.message);
  process.exitCode = 2;
}
