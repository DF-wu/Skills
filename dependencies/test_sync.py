"""Offline integration tests using local Git repositories."""

import os
import shlex
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sync


REMOTE = "https://github.com/example-org/example-repo.git"
PRIVATE_ENV = {
    "FISH_SOURCE_REPOSITORY": "example-org/restricted-sample",
    "VOICE_LAB_DEPLOY_KEY": "fixture-fish",
    "HACKMD_SOURCE_REPOSITORY": "example-org/restricted-docs",
    "HACKMD_DEPLOY_KEY": "fixture-docs",
}
SUBMODULE = '[[sources]]\nkind = "submodule"\npath = "{path}"\nbranch = "main"\n'
TARGET = "skills/example"
EXPORT = """
[sources.export]
skill = "example"
source_dir = "upstream"
files = ["SKILL.md", "scripts/run.py"]
"""
MANIFEST = """
[[sources]]
kind = "remote"
repo = "example-org/example-repo"
branch = "main"
""" + EXPORT


class SyncTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "public"
        self.upstream = Path(temporary.name) / "upstream"
        self.git = sync.git
        for repo in (self.root, self.upstream):
            repo.mkdir()
            self.git(repo, "init", "-b", "main", "--template=")
            self.git(repo, "config", "user.name", "Fixture")
            self.git(repo, "config", "user.email", "fixture@example.invalid")
        self.put(self.root, "dependencies/sources.toml", MANIFEST)
        self.put(self.root, f"{TARGET}/SKILL.md", "old public version\n")
        self.put(self.root, f"{TARGET}/references/stale.md", "stale\n")
        self.put(self.root, "skills/other/SKILL.md", "unmanaged\n")
        self.put(self.root, ".gitignore", "*.local\n")
        self.put(self.upstream, "upstream/SKILL.md", "first upstream version\n")
        self.put(self.upstream, "upstream/scripts/run.py", "raise AssertionError('upstream executed')\n")
        (self.upstream / "upstream/scripts/run.py").chmod(0o755)
        self.put(self.upstream, "upstream/extra.md", "outside the allowlist\n")
        self.git(self.upstream, "config", "uploadpack.allowFilter", "true")
        self.git(self.upstream, "config", "uploadpack.allowAnySHA1InWant", "true")
        self.commit(self.upstream)
        self.commit(self.root)

        def fixture_git(cwd, *args, transport=None, **kwargs):
            if transport is not None:
                self.assertEqual(transport, {"GIT_ALLOW_PROTOCOL": "https"})
                transport = {"GIT_ALLOW_PROTOCOL": "file"}
                if args[:2] == ("config", "remote.origin.url"):
                    self.assertEqual(args[2], REMOTE)
                    args = (*args[:2], self.upstream.as_uri())
            return self.git(cwd, *args, transport=transport, **kwargs)

        patcher = patch.object(sync, "git", side_effect=fixture_git)
        patcher.start()
        self.addCleanup(patcher.stop)

    def put(self, repo, path, contents):
        destination = repo / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(contents, encoding="utf-8")

    def commit(self, repo):
        self.git(repo, "add", "-A")
        return self.commit_staged(repo)

    def commit_staged(self, repo):
        self.git(repo, "commit", "-m", "Fixture")
        return self.git(repo, "rev-parse", "HEAD").decode().strip()

    def assert_tree_unchanged(self):
        self.assertEqual(self.git(self.root, "status", "--porcelain"), b"")
        self.assertEqual((self.root / TARGET / "SKILL.md").read_text(), "old public version\n")
        self.assertTrue((self.root / TARGET / "references/stale.md").exists())

    def test_remote_changes_noop_and_stale_files(self):
        self.assertTrue(sync.sync(self.root))
        self.assertEqual((self.root / TARGET / "SKILL.md").read_text(), "first upstream version\n")
        self.assertFalse((self.root / TARGET / "references").exists())
        self.assertFalse((self.root / TARGET / "extra.md").exists())
        self.assertTrue(os.access(self.root / TARGET / "scripts/run.py", os.X_OK))
        self.assertEqual((self.root / "skills/other/SKILL.md").read_text(), "unmanaged\n")
        self.commit_staged(self.root)

        self.assertFalse(sync.sync(self.root))
        self.assertEqual(self.git(self.root, "status", "--porcelain"), b"")

        self.put(self.upstream, "upstream/SKILL.md", "upstream-only edit\n")
        self.commit(self.upstream)
        self.assertTrue(sync.sync(self.root))
        self.assertEqual(self.git(self.root, "diff", "--cached", "--name-only"), b"skills/example/SKILL.md\n")

    def test_missing_and_symlink_fail_before_writing(self):
        source = self.upstream / "upstream/scripts/run.py"
        source.unlink()
        self.commit(self.upstream)
        with self.assertRaisesRegex(sync.SyncError, "missing"):
            sync.sync(self.root)
        self.assert_tree_unchanged()

        source.symlink_to("../extra.md")
        self.commit(self.upstream)
        with self.assertRaisesRegex(sync.SyncError, "regular Git blob"):
            sync.sync(self.root)
        self.assert_tree_unchanged()

        source.unlink()
        self.git(self.upstream, "update-index", "--add", "--cacheinfo",
                 f"160000,{self.git(self.upstream, 'rev-parse', 'HEAD').decode().strip()},upstream/scripts/run.py")
        self.commit_staged(self.upstream)
        with self.assertRaisesRegex(sync.SyncError, "regular Git blob"):
            sync.sync(self.root)
        self.assert_tree_unchanged()

    def test_private_content_fails_without_returning_the_value(self):
        for content in (
            "FISH_API_KEY=example-credential-value",
            "/home/example/.config/runtime.json",
            "Project: 12345678-1234-4321-8765-123456789abc",
            "github.com/example-org/restricted-sample",
            "RESTRICTED-DOCS",
        ):
            with self.subTest():
                self.put(self.upstream, "upstream/scripts/run.py", content)
                self.commit(self.upstream)
                with self.assertRaisesRegex(sync.SyncError, "^An export failed screening\\.") as result:
                    sync.sync(self.root, PRIVATE_ENV)
                self.assertNotIn(content, str(result.exception))
                self.assert_tree_unchanged()

    def test_manifest_rejects_traversal(self):
        self.put(self.root, "dependencies/sources.toml", MANIFEST.replace("scripts/run.py", "../run.py"))
        self.commit(self.root)
        with self.assertRaisesRegex(sync.SyncError, "Invalid export declaration"):
            sync.sync(self.root)
        self.assert_tree_unchanged()

    def test_untracked_managed_content_is_preserved(self):
        self.put(self.root, f"{TARGET}/keep.local", "local work\n")
        with self.assertRaisesRegex(sync.SyncError, "Unexpected content"):
            sync.sync(self.root)
        self.assertEqual((self.root / TARGET / "keep.local").read_text(), "local work\n")
        self.assert_tree_unchanged()

    def test_hackmd_root_export_screens_after_rewriting_docs(self):
        manifest = MANIFEST.split("[sources.export]")[0] + """
[sources.export]
skill = "example"
source_dir = "."
files = ["SKILL.md", "docs/backup.md", "docs/compatibility.md"]
transform = "hackmd-docs"
"""
        self.put(self.root, "dependencies/sources.toml", manifest)
        self.commit(self.root)
        self.put(self.upstream, "SKILL.md", "Run the installed CLI.\n")
        self.put(self.upstream, "docs/compatibility.md", "基準為原專案 `abcdef0`、CLI\n`/abcdefghijklmnopqrstuv`\n")
        self.put(self.upstream, "docs/backup.md", "/path/to/private/restore.md\n/private/other.md\n")
        self.commit(self.upstream)
        with self.assertRaisesRegex(sync.SyncError, "failed screening"):
            sync.sync(self.root)
        self.assert_tree_unchanged()

        self.put(self.upstream, "docs/backup.md", "/path/to/private/restore.md\n")
        self.commit(self.upstream)
        self.assertTrue(sync.sync(self.root))
        target = self.root / TARGET
        self.assertEqual((target / "docs/backup.md").read_text(), "/path/to/secure/restore.md\n")
        self.assertEqual((target / "docs/compatibility.md").read_text(), "基準為CLI\n`/NOTE_ID`\n")
        self.assertFalse((target / "upstream").exists())

    def test_submodule_paths(self):
        for path in ("dependencies/tool", "dependencies/modules/tool-name"):
            manifest = SUBMODULE.format(path=path)
            self.put(self.root, "dependencies/sources.toml", manifest)
            self.assertEqual(sync.load_sources(self.root, {})[0]["path"], path)
            self.put(self.root, "dependencies/sources.toml", manifest * 2)
            with self.assertRaisesRegex(sync.SyncError, "duplicate submodule"):
                sync.load_sources(self.root, {})
        for path in ("dependencies/other/tool", "dependencies/modules/../tool",
                     "dependencies/modules/tool/child", "dependencies/modules/.hidden"):
            self.put(self.root, "dependencies/sources.toml", SUBMODULE.format(path=path))
            with self.assertRaisesRegex(sync.SyncError, "Invalid or duplicate submodule"):
                sync.load_sources(self.root, {})

    def test_submodule_gitlink_update_and_export(self):
        path = "dependencies/modules/tool"
        old = self.git(self.upstream, "rev-parse", "HEAD").decode().strip()
        (self.root / path).mkdir(parents=True)
        self.put(self.root, ".gitmodules", f'[submodule "{path}"]\npath = {path}\nurl = {REMOTE}\nbranch = main\n')
        self.put(self.root, "dependencies/sources.toml", SUBMODULE.format(path=path) + EXPORT)
        self.git(self.root, "add", ".gitmodules", "dependencies/sources.toml")
        self.git(self.root, "update-index", "--add", "--cacheinfo", f"160000,{old},{path}")
        self.commit_staged(self.root)

        self.put(self.upstream, "upstream/SKILL.md", "new submodule version\n")
        new = self.commit(self.upstream)
        self.assertTrue(sync.sync(self.root))
        self.assertEqual(self.git(self.root, "ls-files", "--stage", path),
                         f"160000 {new} 0\t{path}\n".encode())
        self.assertEqual(list((self.root / path).iterdir()), [])
        self.assertEqual((self.root / TARGET / "SKILL.md").read_text(), "new submodule version\n")
        self.commit_staged(self.root)
        self.assertFalse(sync.sync(self.root))

    def test_private_sources_require_their_own_credentials(self):
        manifest = Path(__file__).with_name("sources.toml").read_text()
        self.put(self.root, "dependencies/sources.toml", manifest)
        self.commit(self.root)
        with patch.object(sync, "fetch_source") as fetch:
            for name in PRIVATE_ENV:
                error = "deploy key is missing" if name.endswith("_KEY") else "invalid or duplicate private repository"
                with self.subTest(name=name), self.assertRaisesRegex(sync.SyncError, error):
                    sync.sync(self.root, {**PRIVATE_ENV, name: ""})
            self.put(self.root, "dependencies/sources.toml",
                     manifest.replace("HACKMD_SOURCE_REPOSITORY", "OTHER_REPOSITORY"))
            self.commit(self.root)
            with self.assertRaisesRegex(sync.SyncError, "Invalid private"):
                sync.sync(self.root, {**PRIVATE_ENV, "OTHER_REPOSITORY": "example-org/other"})
            fetch.assert_not_called()
        self.assert_tree_unchanged()

    def test_private_submodule_rejects_wrong_repo_and_public_fallback(self):
        path = "dependencies/modules/example"
        old = self.git(self.upstream, "rev-parse", "HEAD").decode().strip()
        (self.root / path).mkdir(parents=True)
        url = "https://github.com/example-org/restricted-sample.git"
        self.put(self.root, ".gitmodules", f'[submodule "{path}"]\npath = {path}\nurl = {url}\nbranch = main\n')
        self.git(self.root, "update-index", "--add", "--cacheinfo", f"160000,{old},{path}")
        for declaration in ('repo_env = "HACKMD_SOURCE_REPOSITORY"\n', ''):
            self.put(self.root, "dependencies/sources.toml", SUBMODULE.format(path=path) + declaration + EXPORT)
            self.commit(self.root)
            error = "does not match" if declaration else "dedicated repository variable"
            with patch.object(sync, "fetch_source") as fetch, self.assertRaisesRegex(sync.SyncError, error):
                sync.sync(self.root, PRIVATE_ENV)
            fetch.assert_not_called()
            self.assert_tree_unchanged()

    def test_private_remote_and_submodule_exports_use_scoped_ssh_keys(self):
        project = Path(__file__).resolve().parents[1]
        manifest = (project / "dependencies/sources.toml").read_text()
        modules = (project / ".gitmodules").read_text()
        sources = sync.load_sources(project, PRIVATE_ENV)
        remote = manifest.replace('kind = "submodule"', 'kind = "remote"')
        for source in sources:
            path = source["path"]
            remote = remote.replace(f'path = "{path}"\n', "")
            modules = modules.replace("DF-wu/" + Path(path).name, PRIVATE_ENV[source["repo_env"]])
        self.put(self.root, "dependencies/sources.toml", remote)
        self.commit(self.root)
        fish = "skills/fish-audio-free-api"
        docs = "skills/hackmd-realtime-crud"
        old = self.git(self.upstream, "rev-parse", "HEAD").decode().strip()
        self.put(self.upstream, f"{fish}/SKILL.md", "## 送出與儲存\n1. Check.\n2. FISH_API_KEY internal\n3. Send.\n")
        for file in ("scripts/speak.py", "scripts/test_speak.py", "references/emotion-direction.md"):
            self.put(self.upstream, f"{fish}/{file}", "fish fixture\n")
        fish_revision = self.commit(self.upstream)
        self.git(self.upstream, "branch", "master", fish_revision)
        self.put(self.upstream, "SKILL.md", "docs fixture\n")
        self.put(self.upstream, "docs/backup.md", "/path/to/private/restore.md\n")
        self.put(self.upstream, "docs/compatibility.md", "compatibility\n")
        docs_revision = self.commit(self.upstream)
        expected = {
            "git@github.com:example-org/restricted-sample.git": "fixture-fish",
            "git@github.com:example-org/restricted-docs.git": "fixture-docs",
        }
        key_paths = []

        def private_fixture_git(cwd, *args, transport=None, **kwargs):
            if transport is not None:
                self.assertEqual(transport["GIT_ALLOW_PROTOCOL"], "ssh")
                ssh = shlex.split(transport["GIT_SSH_COMMAND"])
                key_path = Path(ssh[ssh.index("-i") + 1])
                self.assertEqual(key_path.stat().st_mode & 0o777, 0o600)
                self.assertIn("StrictHostKeyChecking=yes", ssh)
                self.assertIn("IdentityAgent=none", ssh)
                self.assertEqual((key_path.parent / "known_hosts").read_text(), sync.GITHUB_HOST_KEY)
                transport = {"GIT_ALLOW_PROTOCOL": "file"}
                if args[:2] == ("config", "remote.origin.url"):
                    self.assertEqual(key_path.read_text(), expected[args[2]] + "\n")
                    key_paths.append(key_path)
                    args = (*args[:2], self.upstream.as_uri())
            return self.git(cwd, *args, transport=transport, **kwargs)

        with patch.object(sync, "git", side_effect=private_fixture_git):
            self.assertTrue(sync.sync(self.root, PRIVATE_ENV))
            self.assertNotIn("internal", (self.root / fish / "SKILL.md").read_text())
            self.assertEqual((self.root / docs / "docs/backup.md").read_text(), "/path/to/secure/restore.md\n")
            self.commit_staged(self.root)
            self.assertFalse(sync.sync(self.root, PRIVATE_ENV))

            links = {}
            revisions = {"FISH_SOURCE_REPOSITORY": fish_revision, "HACKMD_SOURCE_REPOSITORY": docs_revision}
            for source in sources:
                path = source["path"]
                (self.root / path).mkdir(parents=True)
                self.git(self.root, "update-index", "--add", "--cacheinfo", f"160000,{old},{path}")
                links[path] = revisions[source["repo_env"]]
            self.put(self.root, ".gitmodules", modules)
            self.put(self.root, "dependencies/sources.toml", manifest)
            self.put(self.root, f"{docs}/SKILL.md", "stale\n")
            self.put(self.root, f"{fish}/scripts/speak.py", "stale\n")
            self.commit(self.root)
            self.assertTrue(sync.sync(self.root, PRIVATE_ENV))
            for path, revision in links.items():
                self.assertEqual(self.git(self.root, "ls-files", "--stage", path),
                                 f"160000 {revision} 0\t{path}\n".encode())
            self.assertEqual((self.root / docs / "SKILL.md").read_text(), "docs fixture\n")
            self.assertEqual((self.root / fish / "scripts/speak.py").read_text(), "fish fixture\n")
            self.commit_staged(self.root)
            self.assertFalse(sync.sync(self.root, PRIVATE_ENV))
        self.assertEqual(len(key_paths), 8)
        self.assertFalse(any(path.parent.exists() for path in key_paths))

    def test_fish_transform_discards_the_whole_step(self):
        prefix = "## 送出與儲存\n1. Check terms.\n"
        original = prefix + "2. Read FISH_API_KEY from the internal provider.\n   Internal details.\n3. Send.\n"
        result = sync.fish_credentials(original)
        self.assertTrue(result.startswith(prefix))
        self.assertTrue(result.endswith("3. Send.\n"))
        self.assertIn("FISH_API_KEY", result)
        self.assertNotIn("Internal", result)
        self.assertEqual(sync.fish_credentials(result), result)
        with self.assertRaisesRegex(sync.SyncError, "credential step changed"):
            sync.fish_credentials(original.replace("FISH_API_KEY", "OTHER_NAME"))


if __name__ == "__main__":
    unittest.main()
