"""Tests for systemd/review-sweep-update.sh: throwaway git repos and a fake claude."""
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(REPO_ROOT, "systemd", "review-sweep-update.sh")


class UpdateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.bin = os.path.join(self.tmp, "bin")
        os.mkdir(self.bin)
        os.symlink(shutil.which("git"), os.path.join(self.bin, "git"))
        self.notice = os.path.join(self.tmp, "notice.txt")
        self.fake("notify-send",
                  "printf '%s\\n' \"$*\" > " + shlex.quote(self.notice) + "\n")
        self.env = {
            "PATH": self.bin + ":/usr/bin:/bin",
            "HOME": self.tmp,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@t",
        }
        self.repo = os.path.join(self.tmp, "repo")
        os.mkdir(self.repo)
        self.git("init", "-q", "-b", "main")
        with open(os.path.join(self.repo, "file.txt"), "w") as f:
            f.write("base\n")
        self.git("add", "file.txt")
        self.git("commit", "-q", "-m", "base")
        systemd = os.path.join(self.repo, "systemd")
        os.mkdir(systemd)
        shutil.copy(SCRIPT, os.path.join(systemd, "review-sweep-update.sh"))
        self.log = os.path.join(self.tmp, ".local", "state", "review-sweep", "update.log")
        self.branch = "review-sweep-update/" + time.strftime("%Y-%m-%d")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def fake(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write("#!/bin/sh\n" + body)
        os.chmod(path, 0o755)
        return path

    def claude_commits(self, status=0):
        self.fake("claude",
                  'echo "updated" >> file.txt\n'
                  'git add file.txt\n'
                  'git commit -q -m "weekly update"\n'
                  'exit %d\n' % status)

    def claude_noop(self, status=0):
        self.fake("claude", "exit %d\n" % status)

    def claude_records_args(self):
        self.args_file = os.path.join(self.tmp, "claude-args")
        self.fake("claude",
                  "printf '%s\\n' \"$@\" > " + shlex.quote(self.args_file) + "\n"
                  "exit 0\n")

    def recorded_args(self):
        with open(self.args_file) as f:
            return f.read().splitlines()

    def flag_value(self, args, flag):
        values = [args[i + 1] for i, arg in enumerate(args[:-1]) if arg == flag]
        self.assertEqual(len(values), 1, "expected one %s in %r" % (flag, args))
        return values[0]

    def run_update(self):
        script = os.path.join(self.repo, "systemd", "review-sweep-update.sh")
        return subprocess.run(["sh", script], cwd=self.repo, env=self.env,
                              capture_output=True, text=True)

    def log_text(self):
        if not os.path.exists(self.log):
            return ""
        with open(self.log) as f:
            return f.read()

    def branch_exists(self, name):
        return subprocess.run(
            ["git", "show-ref", "--verify", "--quiet", "refs/heads/" + name],
            cwd=self.repo, env=self.env).returncode == 0

    def worktrees(self):
        out = self.git("worktree", "list", "--porcelain")
        return sorted(os.path.realpath(line.split(" ", 1)[1])
                      for line in out.splitlines() if line.startswith("worktree "))

    def test_update_with_changes(self):
        main_before = self.git("rev-parse", "main")
        self.claude_commits()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        self.assertTrue(self.branch_exists(self.branch))
        self.assertNotEqual(self.git("rev-parse", "refs/heads/" + self.branch), main_before)
        self.assertEqual(self.git("rev-parse", "main"), main_before)
        self.assertEqual(self.worktrees(), [os.path.realpath(self.repo)])

    def test_checkout_on_another_branch_with_edits(self):
        self.git("checkout", "-q", "-b", "feature")
        head_before = self.git("rev-parse", "HEAD")
        with open(os.path.join(self.repo, "file.txt"), "a") as f:
            f.write("uncommitted edit\n")
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("scratch\n")
        status_before = self.git("status", "--porcelain")
        self.claude_commits()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        self.assertEqual(self.git("rev-parse", "--abbrev-ref", "HEAD"), "feature")
        self.assertEqual(self.git("rev-parse", "HEAD"), head_before)
        self.assertEqual(self.git("status", "--porcelain"), status_before)
        with open(os.path.join(self.repo, "file.txt")) as f:
            self.assertEqual(f.read(), "base\nuncommitted edit\n")
        with open(os.path.join(self.repo, "notes.txt")) as f:
            self.assertEqual(f.read(), "scratch\n")
        self.assertTrue(self.branch_exists(self.branch))
        self.assertNotEqual(self.git("rev-parse", "refs/heads/" + self.branch), head_before)

    def test_nothing_to_update(self):
        self.claude_noop()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        self.assertFalse(self.branch_exists(self.branch))
        self.assertEqual(self.worktrees(), [os.path.realpath(self.repo)])
        self.assertIn("no changes", self.log_text().lower())

    def test_uncommitted_edit_is_reported(self):
        self.fake("claude", 'echo "lost edit" >> file.txt\nexit 0\n')
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        self.assertFalse(self.branch_exists(self.branch))
        self.assertEqual(self.worktrees(), [os.path.realpath(self.repo)])
        with open(self.notice) as f:
            notice = f.read()
        self.assertIn("uncommitted", notice)
        self.assertNotIn("no changes", notice.lower())
        self.assertIn("+lost edit", self.log_text())

    def test_no_commit_notice_names_the_log(self):
        self.claude_noop()
        self.run_update()
        with open(self.notice) as f:
            self.assertIn(self.log, f.read())

    def test_update_fails(self):
        self.claude_noop(status=1)
        result = self.run_update()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.branch_exists(self.branch))
        self.assertEqual(self.worktrees(), [os.path.realpath(self.repo)])
        self.assertIn("update failed", self.log_text().lower())

        self.claude_commits(status=1)
        result = self.run_update()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(self.branch_exists(self.branch))
        self.assertEqual(self.worktrees(), [os.path.realpath(self.repo)])
        self.assertGreaterEqual(self.log_text().lower().count("update failed"), 2)

    def test_second_run_same_day(self):
        self.claude_commits()
        first = self.run_update()
        self.assertEqual(first.returncode, 0, first.stderr + self.log_text())
        self.assertTrue(self.branch_exists(self.branch))
        first_sha = self.git("rev-parse", "refs/heads/" + self.branch)
        main_before = self.git("rev-parse", "main")
        marker = os.path.join(self.tmp, "claude-called")
        self.fake("claude", "touch '%s'\nexit 0\n" % marker)
        second = self.run_update()
        self.assertEqual(second.returncode, 0, second.stderr + self.log_text())
        self.assertFalse(os.path.exists(marker))
        self.assertEqual(self.git("rev-parse", "refs/heads/" + self.branch), first_sha)
        self.assertEqual(self.git("rev-parse", "main"), main_before)
        self.assertEqual(self.worktrees(), [os.path.realpath(self.repo)])
        log = self.log_text()
        self.assertIn(self.branch, log)
        self.assertIn("exists", log.lower())

    def test_claude_blocks_writes_outside_worktree(self):
        self.claude_records_args()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        settings = json.loads(self.flag_value(self.recorded_args(), "--settings"))
        self.assertIs(settings["permissions"]["blockWritesOutsideWorkingDirectories"], True)

    def test_claude_allowed_tools_has_no_bare_edit_or_write(self):
        self.claude_records_args()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        allowed = self.flag_value(self.recorded_args(), "--allowedTools")
        tokens = re.split(r"[,\s]+", allowed)  # claude takes commas or spaces
        self.assertNotIn("Edit", tokens)
        self.assertNotIn("Write", tokens)

    def test_claude_allowed_tools_has_no_git_log_or_diff(self):
        self.claude_records_args()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        allowed = self.flag_value(self.recorded_args(), "--allowedTools")
        self.assertNotRegex(allowed, r"git (log|diff)")  # both can write files with --output

    def test_claude_keeps_accept_edits(self):
        self.claude_records_args()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        self.assertEqual(self.flag_value(self.recorded_args(), "--permission-mode"),
                         "acceptEdits")

    def test_branch_kept_notice(self):
        self.claude_commits()
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr + self.log_text())
        self.assertTrue(self.branch_exists(self.branch))
        with open(self.notice) as f:
            notice = f.read()
        for text in (notice, self.log_text()):
            self.assertIn(self.branch, text)
            self.assertIn("push", text.lower())
            self.assertIn("pull request", text.lower())


if __name__ == "__main__":
    unittest.main()
