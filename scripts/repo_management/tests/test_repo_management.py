#!/usr/bin/env python3
"""Tests for the repository management scripts (scripts/repo_management/commit_changes.py, undo.py, ...).

Run directly:
    python scripts/repo_management/tests/test_repo_management.py
"""
from __future__ import annotations

import io
import contextlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

# Commits in tests need a model name, the same way agents get one from settings
os.environ.setdefault("AGENT_MODEL", "Claude Sonnet 5.5")

SCRIPTS_DIR = Path(__file__).resolve().parents[2]
REPO_MGMT_DIR = SCRIPTS_DIR / "repo_management"
PROBLEM_SETUP_DIR = SCRIPTS_DIR / "problem_setup"
PROBLEM_TESTING_DIR = SCRIPTS_DIR / "problem_testing"
for _d in (REPO_MGMT_DIR, PROBLEM_SETUP_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

import show_commit_history as history  # noqa: E402
import show_repo_status as repo_status  # noqa: E402
import commit_changes as save  # noqa: E402
import undo_last_commit as undo  # noqa: E402
import start_change_branch as start  # noqa: E402
import finish_change_branch as finish  # noqa: E402
import agent_bash_guard  # noqa: E402
from repo_lib import branches, changes, gitutil, messages  # noqa: E402


def git(args: list[str], cwd: Path) -> str:
    proc = subprocess.run(
        ["git", *args], cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {proc.stderr}")
    return proc.stdout


class TempRepo(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        git(["init", "-q"], self.root)
        # Fixture work happens on a category branch, never on master
        git(["symbolic-ref", "HEAD", "refs/heads/scripts/test-fixture"], self.root)
        git(["config", "user.name", "Test"], self.root)
        git(["config", "user.email", "test@example.com"], self.root)
        self.write("README.md", "root\n")
        self.write("scripts/placeholder.txt", "x\n")
        # Use the real test runner for temp problems
        (self.root / "scripts").mkdir(exist_ok=True)
        (self.root / "scripts" / "problem_testing").mkdir(parents=True, exist_ok=True)
        (self.root / "scripts" / "problem_testing" / "run_problem_tests.py").write_text(
            (PROBLEM_TESTING_DIR / "run_problem_tests.py").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.commit_all("initial")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel: str, content: str):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def switch(self, branch: str):
        git(["checkout", "-q", "-b", branch], self.root)

    def commit_all(self, message: str):
        git(["add", "-A"], self.root)
        git(["commit", "-q", "-m", message], self.root)

    def make_problem(self, name="p1", solution="print(input())", expected="hello\n"):
        self.write(f"{name}/py/main.py", solution + "\n")
        self.write(f"{name}/tests/1.in", "hello\n")
        self.write(f"{name}/tests/1.out", expected)
        self.write(f"{name}/README.md", "problem\n")

    def run_script(self, module, argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = module.main(argv, root=self.root)
        return rc, buf.getvalue()

    def log(self):
        return git(["log", "--oneline"], self.root)


class UnitTests(unittest.TestCase):
    def test_normalize_problem(self):
        self.assertEqual(changes.normalize_problem("3429"), "p3429")
        self.assertEqual(changes.normalize_problem("p3429"), "p3429")
        self.assertEqual(changes.normalize_problem("P3429/"), "p3429")
        with self.assertRaises(ValueError):
            changes.normalize_problem("abc")

    def test_group_changes_and_labels(self):
        cs = [
            gitutil.Change(" M", "p3429/cxx/main.cpp"),
            gitutil.Change("??", "p280/tests/1.in"),
            gitutil.Change(" M", "scripts/repo_management/commit_changes.py"),
            gitutil.Change(" M", "AGENTS.md"),
        ]
        problems, others = changes.group_changes(cs)
        self.assertEqual(list(problems), ["p280", "p3429"])
        self.assertEqual([c.path for c in others], ["scripts/repo_management/commit_changes.py", "AGENTS.md"])
        self.assertEqual(changes.other_label("scripts/repo_management/commit_changes.py"), "scripts")
        self.assertEqual(changes.other_label("AGENTS.md"), "docs")

    def test_untouched_template_is_not_an_implementation(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            templates = base / "code_templates" / "cxx"
            templates.mkdir(parents=True)
            (templates / "main.cpp").write_text("// blank\n", encoding="utf-8")
            problem = base / "p1" / "cxx"
            problem.mkdir(parents=True)
            (problem / "main.cpp").write_text("// blank\n", encoding="utf-8")
            self.assertFalse(changes.has_implementation(base / "p1", base / "code_templates"))
            (problem / "main.cpp").write_text("int main(){}\n", encoding="utf-8")
            self.assertTrue(changes.has_implementation(base / "p1", base / "code_templates"))

    def test_needs_tests(self):
        self.assertTrue(changes.needs_tests([gitutil.Change(" M", "p1/cxx/main.cpp")]))
        self.assertTrue(changes.needs_tests([gitutil.Change(" M", "p1/tests/1.out")]))
        self.assertFalse(changes.needs_tests([gitutil.Change(" M", "p1/README.md")]))

    def test_finalize_message_trailer_once(self):
        msg = messages.finalize_message("p1: update")
        self.assertTrue(msg.startswith("p1: update\n\n"))
        self.assertEqual(msg.count("Co-Authored-By:"), 1)
        with_trailer = messages.finalize_message("p1: update\n\n" + messages.trailer())
        self.assertEqual(with_trailer.count("Co-Authored-By:"), 1)
        no_trailer = messages.finalize_message("p1: update", add_trailer=False)
        self.assertNotIn("Co-Authored-By:", no_trailer)

    def test_trailer_uses_agent_model_env(self):
        with mock.patch.dict(os.environ, {"AGENT_MODEL": "Claude Sonnet 5.5"}):
            self.assertEqual(
                messages.trailer(),
                "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>",
            )

    def test_trailer_fails_without_agent_model(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError) as ctx:
                messages.finalize_message("p1: update")
        self.assertIn("AGENT_MODEL", str(ctx.exception))

    def test_validate_subject(self):
        self.assertIsNone(messages.validate_subject("p1: update"))
        self.assertIsNotNone(messages.validate_subject("x" * 80))

    def test_auto_body_problem_lines(self):
        groups = {
            "p1": [
                gitutil.Change("??", "p1/cxx/main.cpp"),
                gitutil.Change("??", "p1/tests/1.in"),
                gitutil.Change("??", "p1/tests/1.out"),
                gitutil.Change("??", "p1/README.md"),
            ],
        }
        # Nothing in HEAD -> new problem
        body = messages.auto_body(groups, [], root=Path(tempfile.gettempdir()))
        self.assertEqual(body, "- p1: add problem (cxx/main.cpp; 1 test(s); README)")

    def test_auto_body_other_lines(self):
        others = [
            gitutil.Change(" M", "scripts/repo_management/commit_changes.py"),
            gitutil.Change(" M", "scripts/repo_management/repo_lib/messages.py"),
            gitutil.Change(" M", "AGENTS.md"),
        ]
        body = messages.auto_body({}, others, root=Path(tempfile.gettempdir()))
        self.assertEqual(
            body,
            "- docs: update AGENTS.md\n"
            "- scripts: update repo_management/commit_changes.py, repo_management/repo_lib/messages.py",
        )


class SaveTests(TempRepo):
    def test_nothing_to_commit(self):
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0)
        self.assertIn("Nothing to commit", out)

    def test_save_passing_solution(self):
        self.switch("add/p1")
        self.make_problem()
        rc, out = self.run_script(save, ["--problem", "p1"])
        self.assertEqual(rc, 0, out)
        self.assertIn("tests passed", out)
        log = self.log()
        self.assertIn("p1: add problem", log)
        message = git(["log", "-1", "--format=%B"], self.root)
        self.assertIn("Co-Authored-By: Claude Sonnet 5.5", message)
        self.assertIn("- p1: add problem", message)
        self.assertLess(message.index("- p1: add problem"), message.index("Co-Authored-By:"))
        self.assertEqual(git(["status", "--porcelain"], self.root).strip(), "")

        # Second save on an existing problem says "update"
        self.write("p1/py/main.py", "print(input() + '!')\n")
        self.write("p1/tests/1.out", "hello!\n")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0, out)
        self.assertIn("p1: update", self.log().splitlines()[0])

    def test_save_auto_subject_for_other_files(self):
        self.write("scripts/new_tool.py", "print('x')\n")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0, out)
        self.assertIn("scripts: update", self.log().splitlines()[0])

    def test_failing_tests_abort_commit(self):
        self.switch("add/p1")
        self.make_problem(expected="wrong\n")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 1)
        self.assertIn("ABORTED", out)
        self.assertIn("initial", self.log())
        self.assertNotIn("p1:", self.log())
        self.assertIn("p1/", git(["status", "--porcelain"], self.root))

    def test_no_test_skips_failing_solution(self):
        self.switch("add/p1")
        self.make_problem(expected="wrong\n")
        rc, out = self.run_script(save, ["--no-test"])
        self.assertEqual(rc, 0, out)
        self.assertIn("p1: add problem", self.log())

    def test_readme_only_change_skips_tests(self):
        self.switch("add/p1")
        self.make_problem(expected="wrong\n")
        self.commit_all("add p1")
        self.write("p1/README.md", "updated\n")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0, out)
        self.assertNotIn("Testing p1", out)

    def test_scaffold_without_implementation_commits(self):
        self.switch("add/p9")
        self.write("p9/README.md", "problem\n")
        self.write("p9/tests/1.in", "1\n")
        self.write("p9/tests/1.out", "1\n")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0, out)
        self.assertIn("p9: add problem", self.log())

    def test_problem_filter_excludes_other_changes(self):
        self.switch("add/p1")
        self.make_problem("p1")
        self.make_problem("p2", solution="print(input())")
        rc, out = self.run_script(save, ["--problem", "p1"])
        self.assertEqual(rc, 0, out)
        status = git(["status", "--porcelain"], self.root)
        self.assertIn("p2/", status)
        self.assertNotIn("p1/", status)
        self.assertIn("p1:", self.log())

    def test_unknown_problem_filter_errors(self):
        self.make_problem("p1")
        rc, out = self.run_script(save, ["--problem", "p999"])
        self.assertEqual(rc, 1)
        self.assertIn("p999", out)

    def test_dry_run_does_not_commit_or_stage(self):
        self.switch("add/p1")
        self.make_problem("p1")
        rc, out = self.run_script(save, ["--dry-run"])
        self.assertEqual(rc, 0, out)
        self.assertIn("Dry run", out)
        self.assertIn("tests would run", out)
        self.assertEqual(len(self.log().splitlines()), 1)
        self.assertEqual(git(["diff", "--cached", "--name-only"], self.root).strip(), "")

    def test_custom_message_and_no_trailer(self):
        self.write("scripts/a.py", "x\n")
        rc, out = self.run_script(save, ["-m", "scripts: custom", "--no-trailer"])
        self.assertEqual(rc, 0, out)
        message = git(["log", "-1", "--format=%B"], self.root)
        self.assertIn("scripts: custom", message)
        self.assertNotIn("Co-Authored-By:", message)

    def test_explicit_description_overrides_auto_body(self):
        self.write("scripts/a.py", "x\n")
        rc, out = self.run_script(
            save, ["-m", "scripts: custom", "-d", "Add a small helper script."],
        )
        self.assertEqual(rc, 0, out)
        message = git(["log", "-1", "--format=%B"], self.root)
        self.assertIn("Add a small helper script.", message)
        self.assertNotIn("- scripts: update", message)

    def test_multiline_message_body_is_kept(self):
        self.write("scripts/a.py", "x\n")
        rc, out = self.run_script(
            save, ["-m", "scripts: custom\n\nExplain the change briefly."],
        )
        self.assertEqual(rc, 0, out)
        subject = git(["log", "-1", "--format=%s"], self.root).strip()
        self.assertEqual(subject, "scripts: custom")
        message = git(["log", "-1", "--format=%B"], self.root)
        self.assertIn("Explain the change briefly.", message)

    def test_dry_run_shows_description(self):
        self.switch("add/p1")
        self.make_problem()
        rc, out = self.run_script(save, ["--dry-run"])
        self.assertEqual(rc, 0, out)
        self.assertIn("description:", out)
        self.assertIn("- p1: add problem", out)

    def test_push_without_remote_is_skipped(self):
        self.write("scripts/a.py", "x\n")
        rc, out = self.run_script(save, ["--push"])
        self.assertEqual(rc, 0, out)
        self.assertIn("push skipped", out)


class StatusHistoryUndoTests(TempRepo):
    def test_status_shows_problem(self):
        self.make_problem("p1")
        rc, out = self.run_script(repo_status, [])
        self.assertEqual(rc, 0, out)
        self.assertIn("p1 [new problem]", out)
        self.assertIn("p1/py/main.py", out)
        self.assertIn("scripts/repo_management/commit_changes.py --problem p1", out)

    def test_status_clean(self):
        rc, out = self.run_script(repo_status, [])
        self.assertEqual(rc, 0, out)
        self.assertIn("clean", out)

    def test_history_filters_by_problem(self):
        self.switch("add/p1")
        self.make_problem("p1")
        self.run_script(save, [])
        self.switch("scripts/history-check")
        self.write("scripts/a.py", "x\n")
        self.run_script(save, [])
        rc, out = self.run_script(history, ["1"])
        self.assertEqual(rc, 0, out)
        self.assertIn("p1: add problem", out)
        self.assertNotIn("scripts: update", out)

    def test_undo_keeps_changes(self):
        self.switch("add/p1")
        self.make_problem("p1")
        self.run_script(save, [])
        rc, out = self.run_script(undo, ["--dry-run"])
        self.assertEqual(rc, 0, out)
        self.assertIn("Would undo", out)
        rc, out = self.run_script(undo, [])
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(self.log().splitlines()), 1)  # only initial
        status = git(["status", "--porcelain"], self.root)
        self.assertIn("p1/py/main.py", status)
        self.assertTrue((self.root / "p1" / "py" / "main.py").is_file())

    def test_undo_root_commit(self):
        git(["update-ref", "-d", "HEAD"], self.root)
        self.write("scripts/a.py", "x\n")
        self.run_script(save, [])
        rc, out = self.run_script(undo, [])
        self.assertEqual(rc, 0, out)
        self.assertFalse(gitutil.has_head(self.root))
        self.assertTrue((self.root / "scripts" / "a.py").is_file())

    def test_undo_refuses_pushed_commit(self):
        bare = Path(self._tmp.name + "_bare.git")
        try:
            subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
            git(["remote", "add", "origin", str(bare)], self.root)
            git(["push", "-q", "-u", "origin", "HEAD"], self.root)
            rc, out = self.run_script(undo, [])
            self.assertEqual(rc, 1)
            self.assertIn("already pushed", out)
        finally:
            import shutil
            shutil.rmtree(bare, ignore_errors=True)


class CreateProblemCliTests(unittest.TestCase):
    def test_no_code_flag_is_removed(self):
        import create_problem
        with self.assertRaises(SystemExit):
            with contextlib.redirect_stderr(io.StringIO()):
                create_problem.main(["999999", "--no-code"])

    def test_open_vscode_missing_code_returns_false(self):
        from steps import open_vscode
        orig = open_vscode.find_code
        open_vscode.find_code = lambda: None
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertFalse(open_vscode.open_in_vscode(Path(tempfile.gettempdir())))
            self.assertIn("WARN", buf.getvalue())
        finally:
            open_vscode.find_code = orig


class BranchRuleTests(unittest.TestCase):
    def test_make_name_for_problem_and_topic(self):
        self.assertEqual(branches.make_name("solve", "p280"), "solve/p280")
        self.assertEqual(branches.make_name("solve", "280"), "solve/p280")
        self.assertEqual(branches.make_name("docs", "agents-git"), "docs/agents-git")
        with self.assertRaises(ValueError):
            branches.make_name("solve", "abc")
        with self.assertRaises(ValueError):
            branches.make_name("docs", "Bad Topic")
        with self.assertRaises(ValueError):
            branches.make_name("random", "x")

    def test_master_is_not_a_category(self):
        self.assertTrue(branches.is_master("master"))
        self.assertIsNone(branches.category_of("master"))

    def test_solve_branch_allows_only_solution_files(self):
        self.assertEqual(branches.scope_errors("solve/p1", ["p1/py/main.py"]), [])
        self.assertTrue(branches.scope_errors("solve/p1", ["p1/tests/1.in"]))
        self.assertTrue(branches.scope_errors("solve/p1", ["p2/py/main.py"]))
        self.assertTrue(branches.scope_errors("solve/p1", ["scripts/a.py"]))

    def test_tests_branch_allows_only_test_files(self):
        self.assertEqual(branches.scope_errors("tests/p1", ["p1/tests/2.in"]), [])
        self.assertTrue(branches.scope_errors("tests/p1", ["p1/py/main.py"]))

    def test_add_branch_allows_whole_problem_folder(self):
        self.assertEqual(
            branches.scope_errors("add/p1", ["p1/README.md", "p1/py/main.py", "p1/tests/1.in"]),
            [],
        )
        self.assertTrue(branches.scope_errors("add/p1", ["p2/README.md"]))

    def test_scripts_and_docs_branches(self):
        self.assertEqual(branches.scope_errors("scripts/x", ["scripts/repo_management/a.py"]), [])
        self.assertEqual(branches.scope_errors("scripts/x", [".claude/settings.json"]), [])
        self.assertTrue(branches.scope_errors("scripts/x", ["AGENTS.md"]))
        self.assertEqual(branches.scope_errors("docs/x", ["AGENTS.md"]), [])
        self.assertTrue(branches.scope_errors("docs/x", ["scripts/a.py"]))
        self.assertTrue(branches.scope_errors("docs/x", ["p1/README.md"]))

    def test_unknown_branch_name_is_refused(self):
        self.assertTrue(branches.scope_errors("feature/stuff", ["AGENTS.md"]))


class BranchGuardTests(TempRepo):
    def test_commit_on_master_is_refused(self):
        git(["checkout", "-q", "-b", "master"], self.root)  # fixture branch is master here
        self.make_problem("p1")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 1)
        self.assertIn("refusing to commit on master", out)

    def test_wrong_category_is_refused(self):
        self.switch("solve/p1")
        self.write("scripts/a.py", "x\n")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 1)
        self.assertIn("must not change", out)
        self.assertNotIn("scripts:", self.log().splitlines()[0])


class BranchScriptTests(TempRepo):
    def setUp(self):
        super().setUp()
        # Fixture: master (the initial commit from TempRepo), and a bare origin for pushes
        git(["checkout", "-q", "-b", "master"], self.root)
        self._bare = tempfile.mkdtemp()
        git(["init", "-q", "--bare", self._bare], self.root)
        git(["remote", "add", "origin", self._bare], self.root)
        git(["push", "-q", "-u", "origin", "master"], self.root)

    def tearDown(self):
        shutil.rmtree(self._bare, ignore_errors=True)
        super().tearDown()

    def test_start_creates_branch_from_master(self):
        rc, out = self.run_script(start, ["solve", "p280"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(gitutil.current_branch(self.root), "solve/p280")

    def test_start_refuses_dirty_tree(self):
        self.write("dirty.txt", "x\n")
        rc, out = self.run_script(start, ["solve", "p280"])
        self.assertEqual(rc, 1)
        self.assertIn("uncommitted changes", out)

    def test_start_carry_moves_dirty_tree_to_new_branch(self):
        self.write("dirty.txt", "x\n")
        rc, out = self.run_script(start, ["--carry", "solve", "p280"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(gitutil.current_branch(self.root), "solve/p280")
        self.assertTrue((self.root / "dirty.txt").is_file())
        stashes, _ = gitutil.run_git(["stash", "list"], root=self.root)
        self.assertEqual(stashes.strip(), "")

    def test_start_refuses_existing_branch(self):
        self.run_script(start, ["solve", "p280"])
        git(["checkout", "-q", "master"], self.root)
        rc, out = self.run_script(start, ["solve", "p280"])
        self.assertEqual(rc, 1)
        self.assertIn("already exists", out)

    def test_finish_pushes_and_sync_cleans_up(self):
        self.run_script(start, ["add", "p1"])
        self.make_problem("p1")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0, out)
        rc, out = self.run_script(finish, [])
        self.assertEqual(rc, 0, out)
        self.assertIn("Pushed add/p1 to origin", out)
        # Not merged yet: sync must refuse
        rc, out = self.run_script(finish, ["--sync"])
        self.assertEqual(rc, 1)
        self.assertIn("not merged", out)
        # Simulate the PR being merged on the remote
        git(["checkout", "-q", "master"], self.root)
        git(["merge", "-q", "--ff-only", "add/p1"], self.root)
        git(["push", "-q", "origin", "master"], self.root)
        git(["checkout", "-q", "add/p1"], self.root)
        rc, out = self.run_script(finish, ["--sync"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(gitutil.current_branch(self.root), "master")
        self.assertFalse(gitutil.branch_exists("add/p1", self.root))

    def test_finish_refuses_master(self):
        rc, out = self.run_script(finish, [])
        self.assertEqual(rc, 1)
        self.assertIn("you are on master", out)

    def test_finish_branch_option_pushes_other_branch(self):
        self.run_script(start, ["add", "p1"])
        self.make_problem("p1")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0, out)
        git(["checkout", "-q", "master"], self.root)
        rc, out = self.run_script(finish, ["--branch", "add/p1"])
        self.assertEqual(rc, 0, out)
        self.assertIn("Pushed add/p1 to origin", out)
        self.assertEqual(gitutil.current_branch(self.root), "master")
        self.assertIn("origin/add/p1", git(["branch", "-r"], self.root))

    def test_finish_branch_option_missing_branch_refused(self):
        rc, out = self.run_script(finish, ["--branch", "add/p9"])
        self.assertEqual(rc, 1)
        self.assertIn("does not exist", out)

    def test_finish_branch_option_sync_deletes_branch(self):
        self.run_script(start, ["add", "p1"])
        self.make_problem("p1")
        rc, out = self.run_script(save, [])
        self.assertEqual(rc, 0, out)
        self.run_script(finish, [])
        git(["checkout", "-q", "master"], self.root)
        git(["merge", "-q", "--ff-only", "add/p1"], self.root)
        git(["push", "-q", "origin", "master"], self.root)
        rc, out = self.run_script(finish, ["--branch", "add/p1", "--sync"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(gitutil.current_branch(self.root), "master")
        self.assertFalse(gitutil.branch_exists("add/p1", self.root))

    def test_pull_request_url_from_remote(self):
        self.assertEqual(
            finish.pull_request_url("https://github.com/owner/repo.git", "solve/p1"),
            "https://github.com/owner/repo/compare/solve/p1?expand=1",
        )
        self.assertIsNone(finish.pull_request_url("/local/path", "solve/p1"))


class AgentGuardTests(unittest.TestCase):
    def test_direct_git_and_gh_are_denied(self):
        for cmd in [
            "git status",
            "git commit -m x",
            "cd /d/x && git push",
            "echo hi; git log",
            "gh pr create",
            "bash -c \"git add -A\"",
            "cmd /c git status",
        ]:
            self.assertTrue(agent_bash_guard.violates(cmd), cmd)

    def test_scripts_and_normal_commands_are_allowed(self):
        for cmd in [
            "python scripts/repo_management/commit_changes.py -m \"p1: x\"",
            "python scripts/repo_management/start_change_branch.py solve p280",
            "grep -rn 'git' scripts",
            "echo \"fix git handling\"",
            "python scripts/problem_testing/run_problem_tests.py p280",
        ]:
            self.assertFalse(agent_bash_guard.violates(cmd), cmd)

    def test_decide_returns_deny_only_for_bash_git(self):
        deny = agent_bash_guard.decide({"tool_name": "Bash", "tool_input": {"command": "git status"}})
        self.assertEqual(deny["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIsNone(agent_bash_guard.decide({"tool_name": "Read", "tool_input": {}}))
        self.assertIsNone(agent_bash_guard.decide(
            {"tool_name": "Bash", "tool_input": {"command": "python scripts/repo_management/show_repo_status.py"}}
        ))


class GitHookTests(TempRepo):
    HOOKS = str(SCRIPTS_DIR / "repo_management" / "git_hooks")

    def test_pre_commit_blocks_commit_on_master(self):
        git(["checkout", "-q", "-b", "master"], self.root)
        git(["config", "core.hooksPath", self.HOOKS], self.root)
        self.write("p1/py/main.py", "x\n")
        git(["add", "-A"], self.root)
        proc = subprocess.run(["git", "commit", "-q", "-m", "try"], cwd=self.root,
                              capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("not allowed", proc.stderr)

    def test_pre_commit_allows_commit_on_change_branch(self):
        self.switch("solve/p1")
        git(["config", "core.hooksPath", self.HOOKS], self.root)
        self.write("p1/py/main.py", "x\n")
        git(["add", "-A"], self.root)
        proc = subprocess.run(["git", "commit", "-q", "-m", "ok"], cwd=self.root,
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
