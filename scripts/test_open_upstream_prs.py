import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import open_upstream_prs as prs

DESCRIPTION = "Why\n" + "The old result was wrong. " * 20
MESSAGE = f"Fix the pinch\n\n{DESCRIPTION}\n\nCo-Authored-By: A <a@example.com>\nClaude-Session: x"


class OpenUpstreamPrsTest(unittest.TestCase):
    """Runs the script on two small local repositories that stand in for upstream and the fork."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.upstream = self.root / "equinor" / "neqsim"
        self.fork = self.root / "EvenSol" / "neqsim"
        self.upstream.mkdir(parents=True)
        self.git(self.upstream, "init", "-q", "-b", "master")
        self.git(self.upstream, "config", "uploadpack.allowFilter", "true")
        self.git(self.upstream, "config", "uploadpack.allowAnySHA1InWant", "true")
        self.commit(self.upstream, "a.txt", "one\n", "Start")
        self.git(self.root, "clone", "-q", str(self.upstream), str(self.fork))
        patcher = mock.patch.object(
            prs, "repository_url", lambda owner, name: f"file://{self.root / owner / name}"
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def git(self, folder, *arguments):
        identity = ["-c", "user.name=T", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
        return subprocess.run(
            ["git", *identity, *arguments], cwd=folder, check=True, capture_output=True, text=True
        ).stdout.strip()

    def commit(self, folder, name, text, message):
        (folder / name).write_text(text)
        self.git(folder, "add", name)
        self.git(folder, "commit", "-q", "--allow-empty", "-m", message)

    def branch(self, name, file="b.txt", text="new\n", message=MESSAGE):
        self.git(self.fork, "checkout", "-q", "-b", name, "origin/master")
        self.commit(self.fork, file, text, message)

    def find(self):
        folder = tempfile.mkdtemp(dir=self.root)
        finished, skipped = prs.find_finished_branches("neqsim", folder)
        return finished, dict(skipped)

    def test_finished_branch_gives_title_and_description_without_trailers(self):
        self.branch("fix/colab-1-pinch")
        self.branch("other-work")
        self.assertEqual(self.find(), ([("fix/colab-1-pinch", "Fix the pinch", DESCRIPTION.strip())], {}))

    def test_branch_whose_commit_was_already_proposed_is_left_out(self):
        self.branch("fix/colab-1-pinch")
        self.git(self.fork, "push", "-q", "origin", "HEAD:refs/pull/7/head")
        self.assertEqual(self.find(), ([], {}))

    def test_unsuitable_branches_are_skipped_with_a_reason(self):
        self.branch("fix/colab-1-short", message="Fix the pinch")
        self.branch("fix/colab-2-claim", file="a.txt", text="one\n")
        self.branch("fix/colab-3-two")
        self.commit(self.fork, "c.txt", "more\n", MESSAGE)
        self.branch("fix/colab-4-conflict", file="a.txt", text="two\n")
        self.branch("fix/colab-5-merged", file="d.txt", text="same\n")
        self.commit(self.upstream, "a.txt", "three\n", "Change the same line")
        self.commit(self.upstream, "d.txt", "same\n", "Same fix by another route")
        finished, skipped = self.find()
        self.assertEqual(finished, [])
        self.assertIn("no complete description", skipped["fix/colab-1-short"])
        self.assertIn("already has", skipped["fix/colab-2-claim"])
        self.assertIn("2 commits", skipped["fix/colab-3-two"])
        self.assertIn("conflicts", skipped["fix/colab-4-conflict"])
        self.assertIn("already has", skipped["fix/colab-5-merged"])

    def run_repository(self, answers, create=True, limit=5):
        with mock.patch.object(prs, "call_api", side_effect=answers) as api, mock.patch.object(
            prs.time, "sleep"
        ), contextlib.redirect_stdout(io.StringIO()):
            opened = prs.process_repository(
                "neqsim", tempfile.mkdtemp(dir=self.root), "token", create, limit
            )
        return opened, [call.args[1:] for call in api.call_args_list if len(call.args) == 3]

    def test_opens_pull_request_into_upstream(self):
        self.branch("fix/colab-1-pinch")
        opened, posts = self.run_repository([[], {"html_url": "url"}])
        self.assertEqual(opened, 1)
        path, payload = posts[0]
        self.assertEqual(path, "/repos/equinor/neqsim/pulls")
        self.assertEqual((payload["head"], payload["base"]), ("EvenSol:fix/colab-1-pinch", "master"))

    def test_does_not_open_again_beyond_limit_or_in_dry_run(self):
        self.branch("fix/colab-1-pinch")
        self.assertEqual(self.run_repository([[{"number": 7}]]), (0, []))
        self.assertEqual(self.run_repository([[]], limit=0), (0, []))
        self.assertEqual(self.run_repository([[]], create=False), (1, []))


if __name__ == "__main__":
    unittest.main()
