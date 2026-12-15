"""Tests for where.py: throwaway git repos in a temp dir. Run: python3 -m unittest test_where."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

WHERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "where.py")


class WhereTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.bin = os.path.join(self.tmp, "bin")  # PATH with git only: no ledgerdemain, no openspec
        os.mkdir(self.bin)
        os.symlink(shutil.which("git"), os.path.join(self.bin, "git"))
        self.env = {"PATH": self.bin, "HOME": self.tmp, "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                    "GIT_COMMITTER_EMAIL": "t@t"}
        self.origin = os.path.join(self.tmp, "origin.git")
        self.repo = os.path.join(self.tmp, "repo")
        self.git("init", "-q", "--bare", "-b", "main", self.origin, cwd=self.tmp)
        self.git("clone", "-q", self.origin, self.repo, cwd=self.tmp)
        self.git("checkout", "-q", "-b", "main")
        self.commit("first")
        self.git("push", "-q", "-u", "origin", "main")
        self.git("remote", "set-head", "origin", "main")
        self.git("checkout", "-q", "-b", "feature")
        self.commit("work")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, msg):
        self.git("commit", "-q", "--allow-empty", "-m", msg)
        return self.git("rev-parse", "HEAD")

    def where(self, *args):
        out = subprocess.run([sys.executable, WHERE, *args], cwd=self.repo, env=self.env,
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def state(self, stage, *args):
        for line in self.where(*args).splitlines():
            cols = re.split(r" {2,}", line)
            if len(cols) > 2 and cols[1] == stage:
                return cols[2]
        self.fail(f"no row {stage}")

    def test_fresh_branch_needs_review(self):
        out = self.where()
        self.assertEqual(self.state("reviewed"), "not done")
        self.assertTrue(out.strip().endswith("Next: stage 1 of 8, review — /review-sweep review"))

    def test_review_marker_then_fixes(self):
        self.where("mark", "reviewed")
        self.assertEqual(self.state("reviewed"), "done")
        self.assertEqual(self.state("fixed"), "not done")
        self.commit("fix a finding")
        self.assertEqual(self.state("fixed"), "done")

    def test_tests_marker_at_head_vs_old_sha(self):
        old = self.git("rev-parse", "HEAD")
        self.where("mark", "tests", "--sha", old)
        self.assertEqual(self.state("tests pass"), "done")
        self.commit("later")
        self.assertEqual(self.state("tests pass"), "not done")
        self.assertIn("1 commit(s) ago", self.where())

    def test_cleanup_commit_after_review(self):
        self.where("mark", "reviewed")
        self.commit("fix")
        self.assertEqual(self.state("cleaned up"), "not done")
        self.commit("cleanup: simplify")
        self.assertEqual(self.state("cleaned up"), "done")

    def test_cleanup_still_counts_after_a_later_review(self):
        self.where("mark", "reviewed")
        self.commit("cleanup: simplify")
        self.commit("fix round")
        self.where("mark", "reviewed")
        self.assertEqual(self.state("cleaned up"), "done")
        self.assertIn("before the last review", self.where())

    def test_pushed_and_ahead(self):
        self.assertEqual(self.state("pushed"), "not done")
        self.git("push", "-q", "-u", "origin", "feature")
        self.assertEqual(self.state("pushed"), "done")
        self.commit("more")
        self.assertEqual(self.state("pushed"), "not done")
        self.assertIn("1 ahead of origin/feature", self.where())

    def test_merged_and_leftover_branch(self):
        self.assertEqual(self.state("merged"), "not done")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--ff-only", "feature")
        self.assertEqual(self.state("merged", "--branch", "feature"), "done")
        self.assertEqual(self.state("tidy"), "not done")
        self.assertIn("feature", self.where())
        self.git("branch", "-d", "feature")
        self.assertEqual(self.state("tidy"), "done")

    def test_tools_absent(self):
        self.assertEqual(self.state("specs archived"), "n/a")
        self.assertEqual(self.state("findings checked"), "unknown")
        self.assertEqual(self.state("outside review"), "unknown")

    def test_ledger_findings(self):
        head = self.git("rev-parse", "HEAD")[:8]
        fake = os.path.join(self.bin, "ledgerdemain")
        with open(fake, "w") as f:
            f.write("#!/bin/sh\ncase \"$2\" in\n"
                    f"run) echo '   7 internal code-review   max   pr=- feature main..{head} 2026-12-12T00:00';;\n"
                    "finding) echo '  1 run=7    real-fixed    nit - -   a.py:1 one fix=abc'\n"
                    "         echo '  2 run=7    unverified    nit - -   a.py:2 two';;\nesac\n")
        os.chmod(fake, 0o755)
        self.assertEqual(self.state("reviewed"), "done")
        self.assertEqual(self.state("findings checked"), "not done")
        self.assertEqual(self.state("fixed"), "done")


if __name__ == "__main__":
    unittest.main()
