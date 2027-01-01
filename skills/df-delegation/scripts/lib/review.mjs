import { execFile } from "node:child_process";
import { promisify } from "node:util";

export function valid(base, head) {
  return [base, head].every(id => typeof id === "string" && /^[0-9a-f]{40}$/.test(id));
}

// T3 pins a trusted bare repository. Direct use runs in the caller's checkout.
export function checks(base, head, gitDir) {
  if (!valid(base, head)) throw new Error("Expected two full lowercase commit IDs");

  async function git(args, negative) {
    const prefix = gitDir ? ["--git-dir=" + gitDir] : [];
    try {
      const { stdout } = await promisify(execFile)("/usr/bin/git", [...prefix, ...args], {
        timeout: 10000, maxBuffer: 1024 * 1024,
        env: {
          GIT_CONFIG_NOSYSTEM: "1", GIT_CONFIG_GLOBAL: "/dev/null",
          GIT_NO_REPLACE_OBJECTS: "1", GIT_NO_LAZY_FETCH: "1", GIT_ALLOW_PROTOCOL: "",
        },
      });
      return stdout;
    } catch (error) {
      if (negative && error.code === negative && !error.killed) return null;
      // Never journal raw paths, diff contents or stderr.
      throw new Error(`Check local objects and Git limits for ${args[0]}`);
    }
  }

  const diff = ["diff-tree", "-r", "--ignore-submodules=none", "--no-renames", "--no-ext-diff", "--no-textconv"];
  return {
    async ancestry() {
      for (const id of [base, head]) {
        if (await git(["cat-file", "-t", id]) !== "commit\n") return "use commit objects";
      }
      return await git(["merge-base", "--is-ancestor", base, head], 1) === null
        ? "reconcile base drift" : "";
    },
    async scope() {
      const paths = await git([...diff, "--name-only", "-z", base, head]);
      if (!paths) return "no changes to review";
      const outside = paths.slice(0, -1).split("\0").filter(path =>
        path !== "README.md" && !/^skills\/df-(workflow|delegation)\//.test(path));
      return outside.length ? `inspect ${outside.length} out-of-scope paths` : "";
    },
    async whitespace() {
      return await git([...diff, "--check", base, head], 2) === null
        ? "inspect git diff-tree -r --no-renames --check" : "";
    },
  };
}

export function verdict(base, head, results) {
  const issues = results.filter(Boolean);
  return { base, head, action: issues.length ? "hold" : "review", issues };
}
