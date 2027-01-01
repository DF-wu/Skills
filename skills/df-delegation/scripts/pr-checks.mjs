import { execFileSync } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";

// Fetch head, review signals and checks together. Never request prose or follow event URLs.
const query = `query($owner:String!, $repo:String!, $number:Int!) {
  repository(owner:$owner, name:$repo) {
    nameWithOwner
    pullRequest(number:$number) {
      number state isDraft headRefOid reviewDecision
      latestReviews(first:100) {
        pageInfo { hasNextPage }
        nodes { state commit { oid } }
      }
      reviewThreads(first:100) {
        pageInfo { hasNextPage }
        nodes { isResolved }
      }
      commits(last:1) { nodes { commit {
        oid
        statusCheckRollup { contexts(first:100) {
          pageInfo { hasNextPage }
          nodes {
            __typename
            ... on CheckRun { name status conclusion }
            ... on StatusContext { context state }
          }
        } }
      } } }
    }
  }
}`;

function nodes(connection) {
  if (connection.pageInfo.hasNextPage !== false || !Array.isArray(connection.nodes)) {
    throw new Error("Incomplete page");
  }
  return connection.nodes;
}

function checkState(checks, name) {
  const matches = checks.filter(c => (c.__typename === "CheckRun" ? c.name : c.context) === name);
  if (!matches.length) return "missing";
  if (matches.length > 1) return "ambiguous";
  const [check] = matches;
  if (check.__typename === "StatusContext") {
    if (check.state === "SUCCESS") return "pass";
    return ["EXPECTED", "PENDING"].includes(check.state) ? "pending" : "failed";
  }
  if (check.__typename !== "CheckRun") return "unknown";
  if (check.status !== "COMPLETED") {
    return ["QUEUED", "PENDING", "WAITING", "REQUESTED", "IN_PROGRESS"].includes(check.status)
      ? "pending" : "unknown";
  }
  switch (check.conclusion) {
    case "SUCCESS": return "pass";
    case "SKIPPED": return "skipped";
    case "CANCELLED": return "cancelled";
    default: return "failed";
  }
}

export async function collect([target, pr, head, ...expected], run = execFileSync, pause = sleep) {
  if (!/^[a-z0-9-]+\/(?!\.{1,2}$)[a-z0-9_.-]+$/i.test(target) || !/^[1-9]\d{0,9}$/.test(pr) ||
      !/^[a-f0-9]{40}$/.test(head) || !expected.length || expected.some(s => !s.trim()) ||
      new Set(expected).size !== expected.length) {
    return { hold: "usage: OWNER/REPO NUMBER HEAD CHECK [CHECK ...]" };
  }
  const [owner, repo] = target.split("/");
  const number = Number(pr);
  const input = JSON.stringify({ query, variables: { owner, repo, number } });
  const limit = 20;
  for (let observations = 1; observations <= limit; observations++) {
    if (observations > 1) await pause(30000);
    const receipt = { target, number, head, observations };
    const hold = reason => ({ ...receipt, hold: reason });
    try {
      const response = JSON.parse(run("gh", ["api", "--hostname", "github.com", "graphql", "--input", "-"],
        { input, timeout: 15000, killSignal: "SIGKILL", stdio: "pipe" }));
      if (response.errors) return hold("api-error");
      const repository = response.data.repository;
      const pull = repository.pullRequest;
      if (repository.nameWithOwner.toLowerCase() !== target.toLowerCase() || pull.number !== number) {
        return hold("wrong-target");
      }
      if (pull.state !== "OPEN" || pull.isDraft !== false) return hold("not-open-for-review");
      const { commit } = pull.commits.nodes[0];
      if (pull.headRefOid !== head || commit.oid !== head) return hold("head-changed");

      const reviews = nodes(pull.latestReviews);
      if (pull.reviewDecision === "CHANGES_REQUESTED" || reviews.some(r => r.state === "CHANGES_REQUESTED")) {
        return hold("changes-requested");
      }
      if (nodes(pull.reviewThreads).some(t => t.isResolved !== true)) return hold("inspect-threads");
      const rollup = commit.statusCheckRollup;
      const checks = rollup === null ? [] : nodes(rollup.contexts);
      const states = expected.map(name => checkState(checks, name));
      if (states.some(s => !["pass", "missing", "pending"].includes(s))) {
        return { ...hold("inspect-checks"), states };
      }
      if (states.every(s => s === "pass")) {
        if (pull.reviewDecision === "REVIEW_REQUIRED") return { ...hold("review-required"), states };
        const current = reviews.filter(r => r.commit?.oid === head);
        if (current.some(r => r.state === "COMMENTED")) return { ...hold("inspect-comments"), states };
        const review = current.some(r => r.state === "APPROVED") ? "current-record" : "no-current-record";
        return { ...receipt, states, next: "inspect-review", review };
      }
      if (observations === limit) return { ...hold("wait-limit"), states };
    } catch (error) {
      return hold(error.code === "ETIMEDOUT" ? "gh-timeout" : "check-gh-access-or-response");
    }
  }
}

if (import.meta.main === undefined) {
  console.log(JSON.stringify({ hold: "use-node-24.2-or-newer" }));
  process.exitCode = 1;
} else if (import.meta.main) {
  const result = await collect(process.argv.slice(2));
  console.log(JSON.stringify(result));
  if (result.hold) process.exitCode = 1;
}
