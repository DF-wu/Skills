"""Offline integration tests using local Git repositories."""

import os
import shlex
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sync


REMOTE = "https://github.com/example-org/example-repo.git"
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
        ):
            with self.subTest():
                self.put(self.upstream, "upstream/scripts/run.py", content)
                self.commit(self.upstream)
                with self.assertRaisesRegex(sync.SyncError, "^An export failed screening\\.") as result:
                    sync.sync(self.root, private_repo="example-org/restricted-sample")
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

    def test_submodule_gitlink_update_and_export(self):
        path = "dependencies/tool"
        old = self.git(self.upstream, "rev-parse", "HEAD").decode().strip()
        (self.root / path).mkdir()
        self.put(self.root, ".gitmodules", f'[submodule "{path}"]\npath = {path}\nurl = {REMOTE}\nbranch = main\n')
        self.put(self.root, "dependencies/sources.toml",
                 f'[[sources]]\nkind = "submodule"\npath = "{path}"\nbranch = "main"\n' + EXPORT)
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

    def test_private_ssh_fetch_uses_a_temporary_key_and_pinned_host(self):
        expected = "example-org/restricted-sample"
        key_path = None
        manifest = MANIFEST.replace('repo = "example-org/example-repo"', 'repo_env = "FISH_SOURCE_REPOSITORY"')
        self.put(self.root, "dependencies/sources.toml", manifest)
        self.commit(self.root)

        def private_fixture_git(cwd, *args, transport=None, **kwargs):
            nonlocal key_path
            if transport is not None:
                self.assertEqual(transport["GIT_ALLOW_PROTOCOL"], "ssh")
                ssh = shlex.split(transport["GIT_SSH_COMMAND"])
                key_path = Path(ssh[ssh.index("-i") + 1])
                self.assertEqual(key_path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(key_path.read_text(), "fixture-key\n")
                self.assertIn("StrictHostKeyChecking=yes", ssh)
                self.assertIn("IdentityAgent=none", ssh)
                self.assertEqual((key_path.parent / "known_hosts").read_text(), sync.GITHUB_HOST_KEY)
                transport = {"GIT_ALLOW_PROTOCOL": "file"}
                if args[:2] == ("config", "remote.origin.url"):
                    self.assertEqual(args[2], f"git@github.com:{expected}.git")
                    args = (*args[:2], self.upstream.as_uri())
            return self.git(cwd, *args, transport=transport, **kwargs)

        with patch.object(sync, "git", side_effect=private_fixture_git):
            self.assertTrue(sync.sync(self.root, private_repo=expected, key="fixture-key"))
        self.assertIsNotNone(key_path)
        self.assertFalse(key_path.parent.exists())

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
