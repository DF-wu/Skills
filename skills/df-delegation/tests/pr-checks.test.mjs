import assert from "node:assert/strict";
import test from "node:test";
import { collect } from "../scripts/pr-checks.mjs";

const head = "1".repeat(40);
const args = ["example/widgets", "42", head, "build", "lint"];
const page = (...nodes) => ({ nodes, pageInfo: { hasNextPage: false } });
const build = (conclusion, status = "COMPLETED") => ({ __typename: "CheckRun", name: "build", status, conclusion });
const lint = state => ({ __typename: "StatusContext", context: "lint", state });

function snapshot(contexts, changes = {}) {
  const commit = { oid: head, statusCheckRollup: contexts && { contexts } };
  const pullRequest = {
    number: 42, state: "OPEN", isDraft: false, headRefOid: head, reviewDecision: null,
    commits: { nodes: [{ commit }] }, latestReviews: page(), reviewThreads: page(), ...changes,
  };
  return JSON.stringify({ data: { repository: { nameWithOwner: args[0], pullRequest } } });
}

const green = page(build("SUCCESS"), lint("SUCCESS"));
const pending = page(build(null, "IN_PROGRESS"), lint("PENDING"));
const immediate = () => {};
const read = (checks, changes) => collect(args, () => snapshot(checks, changes), immediate);

test("12 intermediate snapshots, one return, no model or progress calls", async () => {
  let calls = 0, waits = 0;
  const result = await collect(args, (file, argv, options) => {
    assert.equal(file, "gh");
    assert.deepEqual(argv, ["api", "--hostname", "github.com", "graphql", "--input", "-"]);
    const { query, variables } = JSON.parse(options.input);
    assert.deepEqual(variables, { owner: "example", repo: "widgets", number: 42 });
    assert.doesNotMatch(query, /mutation|title|body|url|description/i);
    assert.equal(options.timeout, 15000);
    calls++;
    if (calls === 1) return snapshot(null);
    if (calls <= 3) return snapshot(page(build(null, "QUEUED")));
    if (calls <= 8) return snapshot(pending);
    if (calls <= 12) return snapshot(page(build("SUCCESS"), lint("PENDING")));
    return snapshot(green);
  }, ms => { assert.equal(ms, 30000); waits++; });
  assert.equal(calls, 13);
  assert.equal(waits, 12);
  assert.deepEqual(result, { target: args[0], number: 42, head, observations: 13,
    next: "inspect-review", states: ["pass", "pass"], review: "no-current-record" });
});

test("head changes, closed PRs and incomplete data stop the wait", async () => {
  let count = 0;
  const drift = await collect(args, () => ++count === 1 ? snapshot(pending)
    : snapshot(green, { headRefOid: "2".repeat(40) }), immediate);
  assert.equal(drift.hold, "head-changed");
  assert.equal(drift.observations, 2);
  for (const change of [{ number: 43 }, { state: "MERGED" }, { isDraft: true },
    { commits: { nodes: [{ commit: { oid: "2".repeat(40) } }] } }]) {
    assert.ok((await read(green, change)).hold);
  }
  assert.ok((await read({ ...green, pageInfo: { hasNextPage: true } })).hold);
});

test("missing and pending expire, duplicate or unsuccessful checks stop immediately", async () => {
  const timeout = await read(page(lint("PENDING")));
  assert.equal(timeout.observations, 20);
  assert.equal(timeout.hold, "wait-limit");
  assert.deepEqual(timeout.states, ["missing", "pending"]);
  for (const state of ["SKIPPED", "CANCELLED", "FAILURE", "NEUTRAL", "TIMED_OUT"]) {
    const result = await read(page(build(state), lint("SUCCESS")));
    assert.equal(result.hold, "inspect-checks");
    assert.equal(result.observations, 1);
    assert.equal(result.states[0], ["SKIPPED", "CANCELLED"].includes(state) ? state.toLowerCase() : "failed");
  }
  assert.equal((await read(page(...green.nodes, build("SUCCESS")))).states[0], "ambiguous");
});

test("review evidence stays separate from CI and is bound to the revision", async () => {
  const reviews = (state, oid = head) => ({ latestReviews: page({ state, commit: { oid } }) });
  assert.equal((await read(pending, reviews("CHANGES_REQUESTED"))).hold, "changes-requested");
  assert.equal((await read(green, { reviewThreads: page({ isResolved: false }) })).hold, "inspect-threads");
  assert.equal((await read(green, { reviewDecision: "REVIEW_REQUIRED" })).hold, "review-required");
  assert.equal((await read(green, reviews("COMMENTED"))).hold, "inspect-comments");
  assert.equal((await read(green, reviews("APPROVED", "2".repeat(40)))).review, "no-current-record");
  assert.equal((await read(green, reviews("APPROVED"))).next, "inspect-review");
});

test("reject untrusted routes, errors and timeouts without echoing input", async () => {
  let calls = 0;
  for (const input of [["other.host/example/widgets", ...args.slice(1)], args.slice(0, 3),
    [args[0], "--help", ...args.slice(2)], [...args, "lint"]]) {
    assert.ok((await collect(input, () => calls++)).hold);
  }
  assert.equal(calls, 0);
  for (const run of [() => '{"errors":[{"message":"private"}]}', () => "private",
    () => { throw Object.assign(new Error("private"), { code: "ETIMEDOUT" }); }]) {
    const result = await collect(args, run);
    assert.ok(result.hold);
    assert.doesNotMatch(JSON.stringify(result), /private/);
  }
});
