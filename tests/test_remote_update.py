import unittest
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from scripts import remote_update

OLD = "a" * 40
NEW = "b" * 40


class UpdateTests(unittest.TestCase):
    def test_project_origin_includes_repository_final_period(self):
        self.assertEqual(remote_update.EXPECTED_ORIGIN, "https://github.com/randreassen90-ops/Radionette-Classic..git")

    def test_apply_requires_reviewed_revision(self):
        with patch.object(remote_update, "fetch_candidate", return_value=("origin", "main", OLD, NEW)), patch.object(remote_update, "git") as git:
            with self.assertRaises(remote_update.UpdateError):
                remote_update.apply_update("c" * 40)
            git.assert_not_called()

    def test_apply_stops_for_changed_dependencies(self):
        with patch.object(remote_update, "fetch_candidate", return_value=("origin", "main", OLD, NEW)), patch.object(remote_update, "git", return_value=SimpleNamespace(stdout="requirements.txt\n", returncode=0)) as git:
            with self.assertRaises(remote_update.UpdateError):
                remote_update.apply_update(NEW)
            self.assertFalse(any(call.args[0] == "merge" for call in git.call_args_list))

    def test_apply_checks_again_and_fast_forwards(self):
        with patch.object(remote_update, "fetch_candidate", return_value=("origin", "main", OLD, NEW)), patch.object(remote_update, "inspect") as inspect, patch.object(remote_update, "git", return_value=SimpleNamespace(stdout="", returncode=0)) as git:
            remote_update.apply_update(NEW)
            inspect.assert_called_once()
            git.assert_any_call("merge", "--ff-only", NEW)

    def test_real_git_repository_review_and_fast_forward(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, origin, install = root / "source", root / "origin.git", root / "install"
            source.mkdir()
            def run(cwd, *args):
                return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
            run(source, "init", "-b", "main")
            run(source, "config", "user.name", "Test")
            run(source, "config", "user.email", "test@example.invalid")
            (source / "app.txt").write_text("old", encoding="utf-8")
            (source / "requirements.txt").write_text("same", encoding="utf-8")
            run(source, "add", ".")
            run(source, "commit", "-m", "initial")
            run(root, "clone", "--bare", str(source), str(origin))
            run(root, "clone", str(origin), str(install))
            (source / "app.txt").write_text("new", encoding="utf-8")
            run(source, "commit", "-am", "update")
            run(source, "push", str(origin), "main")
            with patch.object(remote_update, "ROOT", install), patch.object(remote_update, "EXPECTED_ORIGIN", str(origin)):
                target = remote_update.check_update()
                remote_update.apply_update(target)
                self.assertEqual((install / "app.txt").read_text(encoding="utf-8"), "new")
                (install / "local.txt").write_text("mine", encoding="utf-8")
                with self.assertRaises(remote_update.UpdateError):
                    remote_update.check_update()

    def test_requires_complete_commit_id(self):
        with patch.object(remote_update, "fetch_candidate") as fetch:
            with self.assertRaises(remote_update.UpdateError):
                remote_update.apply_update("b123")
            fetch.assert_not_called()

if __name__ == "__main__":
    unittest.main()
