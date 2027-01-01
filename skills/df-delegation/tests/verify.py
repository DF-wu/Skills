"""Opt-in integration test. Run from a reviewed copy with T3 v0.1.18 on PATH."""
import json
import shutil
import socket
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

scripts = Path(__file__).resolve().parents[1] / "scripts"


def call(*args, code=0):
    result = subprocess.run(args, cwd=repo, env=env, capture_output=True, text=True, timeout=130)
    assert result.returncode == code, (args, result.returncode, result.stderr[:250])
    return result.stdout.strip()


def git(*args):
    return call("/usr/bin/git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", *args)


def commit(text, path="skills/df-workflow/SKILL.md"):
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(text)
    git("add", ".")
    git("commit", "-qm", "fixture")
    return git("rev-parse", "HEAD")


@contextmanager
def server(enabled):
    settings = data / "userdata/settings.json"
    settings.parent.mkdir(exist_ok=True)
    settings.write_text(json.dumps({"workflowsEnabled": enabled}))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    with subprocess.Popen(["t3", "--no-browser", "--host", "127.0.0.1", "--port", port],
                          cwd=root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
        try:
            for _ in range(120):
                assert proc.poll() is None
                runtime = data / "userdata/server-runtime.json"
                if runtime.exists() and json.loads(runtime.read_text())["pid"] == proc.pid:
                    break
                time.sleep(.25)
            else:
                raise TimeoutError("Isolated server did not start")
            yield
        finally:
            proc.terminate()
            proc.wait(20)


def workflow(*args):
    return json.loads(call("t3", "workflow", *args, "--json"))


def verify(head, *args, code=0):
    output = call("node", scripts / "verify.mjs", base, head, *args, code=code)
    return json.loads(output) if output else None


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    repo, data = root / "fixture", root / "t3-home"
    repo.mkdir()
    (root / "t3").symlink_to(Path(shutil.which("t3")).resolve())
    env = {"HOME": directory, "T3CODE_HOME": str(data), "PATH": f"{root}:/usr/bin:/bin"}
    assert call("t3", "--version") == "t3 v0.1.18"
    git("init", "-q")
    (repo / ".gitmodules").write_text('[submodule "other"]\n    path = other\n')
    git("config", "submodule.other.ignore", "all")
    base = commit("original\n")
    good = commit("updated\n")
    blob = git("rev-parse", "HEAD:skills/df-workflow/SKILL.md")
    git("update-index", "--add", "--cacheinfo", f"160000,{base},other")
    git("commit", "-qm", "outside gitlink")
    link = git("rev-parse", "HEAD")
    bad = commit("bad \n", "outside")
    direct = verify(good)
    assert verify(link, code=1)["issues"] == ["inspect 1 out-of-scope paths"]
    noncommit = verify(blob, code=1)
    assert noncommit["issues"] == ["use commit objects"]
    held = verify(bad, code=1)
    assert direct == dict(base=base, head=good, action="review", issues=[])
    assert held["action"] == "hold" and len(held["issues"]) == 2
    assert verify(base, code=1)["issues"] == ["no changes to review"]
    verify("--help", code=2)
    print("direct", direct, held, flush=True)

    definitions = data / "workflows"
    definitions.mkdir(parents=True)
    shutil.copy(scripts / "df-skills-review.ts", definitions)
    shutil.copytree(scripts / "lib", definitions / "lib")
    with server(False):
        verify(good, "--workflow", code=2)
        assert verify(good) == direct
        print("Labs disabled, explicit direct fallback", flush=True)

    with server(True):
        verify(good, "--workflow", code=2)
        paused, = workflow("list")
        assert paused["status"] == "paused" and paused["resumesAt"] is None
        run = paused["runId"]
        print("missing repository, paused", run, flush=True)

    mirror = root / ".local/share/df-skills.git"
    mirror.parent.mkdir(parents=True, exist_ok=True)
    git("clone", "-q", "--bare", "--no-hardlinks", ".", str(mirror))
    with server(True):
        workflow("resume", run)
        assert verify(good, "--watch", run) == direct
        before = workflow("show", run)
        assert verify(good, "--workflow") == direct
        assert workflow("show", run) == before and len(workflow("list")) == 1
        verify(bad, "--watch", run, code=2)
        assert verify(bad, "--workflow", code=1) == held
        assert verify(blob, "--workflow", code=1) == noncommit
        malformed = workflow("start", "df-skills-review", "--key", "invalid",
                             "--input", json.dumps(dict(base=base, head="HEAD")))["run"]
        for _ in range(4):
            if malformed["status"] != "running":
                break
            malformed = workflow("show", malformed["runId"])["run"]
        assert malformed["status"] == "stopped"
        for row in workflow("list"):
            steps = workflow("show", row["runId"])["steps"]
            assert all(s["threadId"] is None and s["kind"] in ("step", "queue") for s in steps)
            trace = [(s["name"], s["attempts"]) for s in steps if s["kind"] == "step"]
            expected = []
            if row["status"] == "completed":
                expected = ["ancestry"]
                if row["result"]["head"] != blob:
                    expected += ["scope", "whitespace"]
            assert [name for name, _ in trace] == expected
            print(row["runId"], row["status"], row["result"], trace)
