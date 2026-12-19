"""Stage the reviewed exports and gitlinks declared in sources.toml."""

import os
import re
import shlex
import subprocess
import sys
import tempfile
import tomllib
import unicodedata
from contextlib import contextmanager
from functools import partial
from pathlib import Path


GITHUB_HOST_KEY = (
    "github.com ssh-ed25519 "
    "AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl\n"
)
PRIVATE_KEYS = {
    "FISH_SOURCE_REPOSITORY": "VOICE_LAB_DEPLOY_KEY",
    "HACKMD_SOURCE_REPOSITORY": "HACKMD_DEPLOY_KEY",
}
REPOSITORY = r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+"
NAME = r"[a-z0-9][a-z0-9-]*"
FILE = r"[A-Za-z0-9][A-Za-z0-9_.-]*"
REGULAR = {"100644", "100755"}
PRIVATE_CONTENT = re.compile(
    r"infisical|vault|\.vendor[/\\]|file://|/(?:home|users|root|private|mnt|run/secrets)/"
    r"|(?:~|%USERPROFILE%)[/\\]\.|[A-Z]:\\(?:Users|Documents and Settings)\\"
    r"|[a-z]+://[^/\s@]+:[^/\s@]+@|-----BEGIN [^-\n]*PRIVATE KEY-----"
    r"|\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
    r"|sk-[A-Za-z0-9_-]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}|eyJ[\w-]+\.[\w-]+\.[\w-]+)\b"
    r"""|\b[\w-]*(?:api[_-]?key|access[_-]?token|password|secret)[\w-]*["']?\s*[:=]\s*["'][^"'\n]{12,}["']"""
    r"|\b[\w-]*(?:api[_-]?key|access[_-]?token|password|secret)[\w-]*\s*=\s*[A-Za-z0-9._~+/-]{16,}\b"
    r"|\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b"
    r"|\bBearer [A-Za-z0-9._~+/-]{16,}",
    re.IGNORECASE,
)


class SyncError(Exception):
    """An error whose message is safe for the public workflow log."""


def git(cwd, *args, data=None, transport=None):
    env = {
        "PATH": os.environ["PATH"],
        "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_LITERAL_PATHSPECS": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_ALLOW_PROTOCOL": "",
    }
    env.update(transport or {})
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
         "-c", "credential.helper=", "-c", "http.followRedirects=false", *args],
        cwd=cwd, env=env, input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    if result.returncode:
        raise SyncError("Git command failed (" + args[0] + ").")
    return result.stdout


def safe_path(value):
    return isinstance(value, str) and all(
        re.fullmatch(FILE, part) for part in value.split("/")
    )


def valid_repo(value):
    return re.fullmatch(REPOSITORY, value) and not value.endswith(".git") and (
        value.split("/")[1] not in {".", ".."}
    )


def load_sources(root, env):
    manifest = tomllib.loads((root / "dependencies/sources.toml").read_text(encoding="utf-8"))
    sources = manifest["sources"]
    targets = set()
    used_repos = set()
    for source in sources:
        kind = source["kind"]
        git(root, "check-ref-format", "refs/heads/" + source["branch"])
        if "repo_env" in source:
            name = source["repo_env"]
            if name not in PRIVATE_KEYS or "repo" in source:
                raise SyncError("Invalid private repository declaration.")
            repo = env.get(name, "")
            if not valid_repo(repo) or repo.casefold() in used_repos:
                raise SyncError("Missing, invalid or duplicate private repository.")
            if not env.get(PRIVATE_KEYS[name], "").strip():
                raise SyncError("The read-only deploy key is missing.")
            used_repos.add(repo.casefold())
        if kind == "remote":
            if ("repo" in source) == ("repo_env" in source) or "export" not in source:
                raise SyncError("A remote source requires one repository and an export.")
            if "repo" in source and not valid_repo(source["repo"]):
                raise SyncError("A source repository is missing or invalid.")
        elif kind == "submodule":
            path = source["path"]
            if not re.fullmatch("dependencies/(?:modules/)?" + NAME, path) or path in targets:
                raise SyncError("Invalid or duplicate submodule path.")
            targets.add(path)
        else:
            raise SyncError("Unknown source kind.")
        if "export" in source:
            export = source["export"]
            skill = export["skill"]
            files = export["files"]
            if (not re.fullmatch(NAME, skill) or "skills/" + skill in targets
                    or (export["source_dir"] != "." and not safe_path(export["source_dir"]))
                    or not isinstance(files, list) or "SKILL.md" not in files
                    or not all(safe_path(file) for file in files)
                    or len({file.casefold() for file in files}) != len(files)
                    or export.get("transform") not in (None, "fish-env", "hackmd-docs")):
                raise SyncError("Invalid export declaration.")
            targets.add("skills/" + skill)
    return sources


@contextmanager
def fetch_source(url, branch, key=None):
    with tempfile.TemporaryDirectory(prefix="skills-source-") as temp:
        transport = {"GIT_ALLOW_PROTOCOL": "ssh" if key else "https"}
        if key:
            key_file = Path(temp) / "key"
            fd = os.open(key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="ascii") as handle:
                handle.write(key.rstrip("\r\n") + "\n")
            known_hosts = Path(temp) / "known_hosts"
            known_hosts.write_text(GITHUB_HOST_KEY, encoding="ascii")
            transport["GIT_SSH_COMMAND"] = shlex.join([
                "ssh", "-F", "/dev/null", "-i", str(key_file), "-o", "IdentitiesOnly=yes",
                "-o", "IdentityAgent=none", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
                "-o", "GlobalKnownHostsFile=/dev/null", "-o", f"UserKnownHostsFile={known_hosts}",
                "-o", "HostKeyAlgorithms=ssh-ed25519",
            ])
        bare = Path(temp) / "repo.git"
        bare.mkdir()
        source_git = partial(git, bare, transport=transport)
        source_git("init", "--bare", "--template=")
        source_git("config", "remote.origin.url", url)
        source_git("config", "remote.origin.promisor", "true")
        source_git("config", "remote.origin.partialclonefilter", "blob:none")
        source_git("fetch", "--no-tags", "--no-recurse-submodules", "--depth=1",
                   "--filter=blob:none", "origin", "refs/heads/" + branch)
        yield source_git, source_git("rev-parse", "FETCH_HEAD").decode().strip()


def fish_credentials(text):
    # Replace the whole credential step, including any continuation lines.
    section, marker, steps = text.partition("## 送出與儲存\n")
    step = re.search(r"(?ms)^2\. .*?(?=^3\. )", steps)
    if not marker or not step or "FISH_API_KEY" not in step[0]:
        raise SyncError("The Fish credential step changed. Review the source privately.")
    replacement = (
        "2. 從環境變數 `FISH_API_KEY` 讀取 Fish Audio API 金鑰。"
        "送出前請在環境中設定金鑰，避免將金鑰寫入指令或檔案。\n"
    )
    return section + marker + steps[:step.start()] + replacement + steps[step.end():]


def export_skill(source_git, revision, export, private_names):
    files = {}
    for file in export["files"]:
        path = (Path(export["source_dir"]) / file).as_posix()
        entry = source_git("ls-tree", "-z", revision, "--", path)
        if not entry or not entry.endswith(b"\0") or entry.count(b"\0") != 1:
            raise SyncError("An allowlisted file is missing or ambiguous.")
        metadata, name = entry[:-1].split(b"\t", 1)
        mode, kind, oid = metadata.decode().split()
        if name != path.encode() or mode not in REGULAR or kind != "blob":
            raise SyncError("An allowlisted path is not a regular Git blob.")
        text = source_git("cat-file", "blob", oid).decode("utf-8")
        if file == "SKILL.md" and export.get("transform") == "fish-env":
            text = fish_credentials(text)
        if export.get("transform") == "hackmd-docs":
            if file == "docs/backup.md":
                text = text.replace("/path/to/private/restore.md", "/path/to/secure/restore.md")
            elif file == "docs/compatibility.md":
                text = re.sub(r"基準為原專案 `[0-9a-f]{7,40}`、", "基準為", text, count=1)
                text = re.sub(r"`/[A-Za-z0-9_-]{22}`", "`/NOTE_ID`", text)
        scan = unicodedata.normalize("NFKC", file + "\n" + text)
        if ("\0" in text or PRIVATE_CONTENT.search(scan)
                or any(name in scan.casefold() for name in private_names)):
            raise SyncError("An export failed screening. Review the source privately.")
        files[file] = (mode, text.encode("utf-8"))
    return files


def indexed_paths(repo_git, path):
    entries = {}
    output = repo_git("ls-files", "--stage", "-z", "--", path)
    for record in output.rstrip(b"\0").split(b"\0") if output else ():
        metadata, name = record.decode().split("\t", 1)
        mode, oid, stage = metadata.split()
        if stage != "0":
            raise SyncError("Resolve index conflicts before syncing.")
        entries[name] = (mode, oid)
    return entries


def submodule_url(root, repo_git, source):
    path = source["path"]
    entries = indexed_paths(repo_git, path)
    if entries.keys() != {path} or entries[path][0] != "160000":
        raise SyncError("A declared submodule needs a tracked gitlink.")
    config = root / ".gitmodules"
    if config.is_symlink() or not config.is_file():
        raise SyncError("A declared submodule needs a regular .gitmodules file.")
    values = {}
    for key in ("path", "branch", "url"):
        output = repo_git("config", "--file", ".gitmodules", "--no-includes",
                          "-z", "--get-all", f"submodule.{path}.{key}")
        if output.count(b"\0") != 1:
            raise SyncError("A declared submodule has ambiguous configuration.")
        values[key] = output[:-1].decode()
    url = values["url"]
    if (values["path"] != path or values["branch"] != source["branch"]
            or not url.startswith("https://github.com/")
            or not valid_repo(url.removeprefix("https://github.com/").removesuffix(".git"))):
        raise SyncError("A declared submodule needs a matching branch and HTTPS GitHub URL.")
    return url


def parent_dirs(files):
    return {parent for file in files for parent in Path(file).parents if parent != Path(".")}


def raise_walk_error(error):
    raise error


def managed_files(root, repo_git, target):
    path = root / target
    if path.parent.is_symlink() or not path.parent.is_dir() or path.is_symlink():
        raise SyncError("Unsafe managed skill directory.")
    indexed = {}
    for name, entry in indexed_paths(repo_git, target).items():
        relative = name.removeprefix(target + "/")
        if name == target or entry[0] not in REGULAR or not safe_path(relative):
            raise SyncError("Unsafe path in the managed skill index.")
        indexed[relative] = entry
    dirs = parent_dirs(indexed)
    if path.exists() and not path.is_dir():
        raise SyncError("Unsafe managed skill directory.")
    if path.exists():
        for current, directories, files in os.walk(path, onerror=raise_walk_error):
            for name in directories:
                item = Path(current) / name
                if item.is_symlink() or item.relative_to(path) not in dirs:
                    raise SyncError("Unexpected content in a managed skill directory.")
            for name in files:
                item = Path(current) / name
                if item.is_symlink() or not item.is_file() or str(item.relative_to(path)) not in indexed:
                    raise SyncError("Unexpected content in a managed skill directory.")
    return indexed


def apply_exports(root, repo_git, exports, gitlinks):
    records = []
    for target, old, files in exports:
        path = root / target
        for file in old.keys() - files.keys():
            (path / file).unlink()
            records.append(f"0 {len(old[file][1]) * '0'}\t{target}/{file}\0")
        for directory in sorted(parent_dirs(old) - parent_dirs(files), reverse=True):
            (path / directory).rmdir()
        for file, (mode, data) in files.items():
            oid = repo_git("hash-object", "--stdin", data=data).decode().strip()
            if old.get(file) == (mode, oid):
                continue
            blob = repo_git("hash-object", "-w", "--stdin", data=data).decode().strip()
            destination = path / file
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
                temporary = Path(handle.name)
                try:
                    handle.write(data)
                    handle.close()
                    temporary.chmod(0o755 if mode == "100755" else 0o644)
                    temporary.replace(destination)
                finally:
                    temporary.unlink(missing_ok=True)
            records.append(f"{mode} {blob}\t{target}/{file}\0")
    for path, revision in gitlinks.items():
        records.append(f"160000 {revision}\t{path}\0")
    if records:
        repo_git("update-index", "-z", "--index-info", data="".join(records).encode())
    return bool(records)


def sync(root, env=None):
    repo_git = partial(git, root)
    if repo_git("status", "--porcelain", "--untracked-files=all", "--ignore-submodules=dirty"):
        raise SyncError("Sync requires a clean checkout and index.")
    exports = []
    gitlinks = {}
    env = env or {}
    private_repos = {env[name].casefold() for name in PRIVATE_KEYS if env.get(name)}
    private_names = {repo.rsplit("/", 1)[-1] for repo in private_repos}
    for source in load_sources(root, env):
        path = source["path"] if source["kind"] == "submodule" else None
        url = submodule_url(root, repo_git, source) if path else None
        key = None
        if "repo_env" in source:
            name = source["repo_env"]
            repo = env[name]
            if path and url.removesuffix(".git") != f"https://github.com/{repo}":
                raise SyncError("Submodule URL does not match its private repository.")
            url = f"git@github.com:{repo}.git"
            key = env[PRIVATE_KEYS[name]]
        else:
            url = url or f"https://github.com/{source['repo']}.git"
            if url.removeprefix("https://github.com/").removesuffix(".git").casefold() in private_repos:
                raise SyncError("The private source requires its dedicated repository variable.")
        export = source.get("export")
        if export is not None:
            target = "skills/" + export["skill"]
            old = managed_files(root, repo_git, target)
        with fetch_source(url, source["branch"], key) as (source_git, revision):
            if path and indexed_paths(repo_git, path)[path][1] != revision:
                gitlinks[path] = revision
            if export is not None:
                exports.append((target, old, export_skill(source_git, revision, export, private_names)))
    return apply_exports(root, repo_git, exports, gitlinks)


if __name__ == "__main__":
    try:
        env = {name: os.environ.pop(name, "") for pair in PRIVATE_KEYS.items() for name in pair}
        changed = sync(Path(__file__).resolve().parents[1], env)
        print("Dependency updates staged." if changed else "Dependencies are current.")
    except SyncError as error:
        sys.exit(str(error))
    except Exception:
        sys.exit("Dependency sync failed. Check the manifest or reproduce privately.")
