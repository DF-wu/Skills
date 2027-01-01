import { homedir } from "node:os";
import { checks, valid, verdict } from "./lib/review.mjs";

const gitDir = homedir() + "/.local/share/df-skills.git";

T3.workflow(
  "df-skills-review",
  {
    version: 1,
    payload: Schema.Struct({ base: Schema.String, head: Schema.String }),
    concurrency: 1,
    resumeAfter: [],
  },
  Effect.fn(function* ({ base, head }) {
    if (!valid(base, head)) {
      return yield* T3.stop("Expected two full lowercase commit IDs");
    }
    const results = [];
    for (const [name, check] of Object.entries(checks(base, head, gitDir))) {
      const issue = yield* T3.step(name, { returns: Schema.String }, Effect.tryPromise(check));
      results.push(issue);
      if (name === "ancestry" && issue) break;
    }
    return verdict(base, head, results);
  }),
);
