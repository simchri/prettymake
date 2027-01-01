import os
import pty
import runpy
import select
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

PMAKE = Path(__file__).resolve().parent / "pmake"


def pmake(makefile, *args, state=None):
    """Run pmake on a terminal; return (exit status, screen output)."""
    with tempfile.TemporaryDirectory() as directory:
        Path(directory, "Makefile").write_text(makefile)
        master, slave = pty.openpty()
        env = {k: v for k, v in os.environ.items() if not k.startswith("MAKE")}
        env.update(TERM="xterm", XDG_STATE_HOME=str(state or directory))
        process = subprocess.Popen([PMAKE, *args], cwd=directory, env=env, stdout=slave, stderr=slave)
        os.close(slave)
        output = b""
        try:
            while chunk := os.read(master, 4096):
                output += chunk
        except OSError:
            pass
        os.close(master)
        return process.wait(), output.decode()


class PmakeTest(unittest.TestCase):
    def test_recursive_makes_can_reuse_child_addresses(self):
        pmake_module = runpy.run_path(PMAKE)
        view_type = pmake_module["View"]

        class Logs:
            def write(self, *args):
                pass

            def mark_failed(self, *args):
                pass

        view = view_type(["outer", "inner"], Logs(), shared=True)
        view.feed("Must remake target 'outer'.")
        view.feed("Putting child 0x1234 (outer) PID 100 on the chain.")
        view.feed("Reaping winning child 0x1234 PID 100")
        view.feed("Live child 0x1234 (outer) PID 102")
        view.feed("Must remake target 'inner'.")
        view.feed("Putting child 0x1234 (inner) PID 101 on the chain.")
        view.feed("Removing child 0x1234 PID 101 from chain.")
        view.feed("Removing child 0x1234 PID 102 from chain.")

        self.assertEqual((view.done, view.failed), (2, 0))
        self.assertEqual(view.jobs, {})

    def test_planning_does_not_run_recursive_make(self):
        pmake_module = runpy.run_path(PMAKE)
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory, "nested-ran")
            Path(directory, "Makefile").write_text(
                "all:\n\t@$(MAKE) nested\n"
                f"nested:\n\t+@touch {marker}\n")
            env = dict(os.environ, LANGUAGE="en")
            old_cwd = os.getcwd()
            try:
                os.chdir(directory)
                pmake_module["plan"]("make", ["-j2", "all"], env)
            finally:
                os.chdir(old_cwd)
            self.assertFalse(marker.exists())

    def test_tracks_targets_including_recursive_and_unterminated_output(self):
        # c shares its name with a sub-make target to check nested same-named targets.
        makefile = ("all: a b\na:\n\t@printf nonewline\n\t@sleep .3\nb:\n\t+@$(MAKE) c\n"
                    "c:\n\t-@false\n")
        for jobs in ("-j1", "-j4"):
            with self.subTest(jobs):
                status, out = pmake(makefile, jobs)
                self.assertEqual(status, 0, out)
                for name in ("a", "b", "c", "all"):
                    self.assertEqual(out.count(f"✔\x1b[0m {name} "), 1, out)
                if jobs == "-j1":
                    self.assertIn("nonewline", out)
                else:
                    self.assertNotIn("nonewline", out)
                self.assertIn("4 targets", out)
                for noise in ("Must remake", "child", "job token"):
                    self.assertNotIn(noise, out)

    def test_parallel_build_shows_each_running_target_without_live_output(self):
        makefile = ("all: a b\n"
                    "a b:\n\t@echo hidden-$@\n\t@sleep .5\n")

        status, out = pmake(makefile, "-j2")

        self.assertEqual(status, 0, out)
        self.assertIn("⚙️ a", out)
        self.assertIn("⚙️ b", out)
        self.assertNotIn("hidden-a", out)
        self.assertNotIn("hidden-b", out)
        self.assertNotIn("── output", out)

    def test_ctrl_c_is_forwarded_to_make(self):
        with tempfile.TemporaryDirectory() as directory:
            interrupted = Path(directory, "interrupted")
            Path(directory, "Makefile").write_text(
                "all:\n"
                f"\t@trap 'touch {interrupted}; exit 130' INT; echo ready; "
                "while :; do sleep 1; done\n")
            master, slave = pty.openpty()
            env = {k: v for k, v in os.environ.items() if not k.startswith("MAKE")}
            env.update(TERM="xterm", XDG_STATE_HOME=directory)
            process = subprocess.Popen(
                [PMAKE], cwd=directory, env=env, stdout=slave, stderr=slave,
                start_new_session=True)
            os.close(slave)
            output = b""
            try:
                deadline = time.monotonic() + 3
                while b"ready" not in output and time.monotonic() < deadline:
                    if select.select([master], [], [], 0.1)[0]:
                        output += os.read(master, 4096)
                self.assertIn(b"ready", output, output)
                process.send_signal(signal.SIGINT)
                process.wait(timeout=3)
                self.assertTrue(interrupted.exists(), output)
            finally:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=3)
                os.close(master)

    def test_failure_keeps_status_and_error(self):
        status, out = pmake("all: ok bad\nok:\n\t@true\nbad:\n\t@echo boom; exit 1\n")
        self.assertEqual(status, 2)
        self.assertIn("✘\x1b[0m bad ", out)
        final = out[out.rindex("\x1b[J"):]
        self.assertIn("boom", final)
        self.assertIn("make failed", final)


    def test_logs_per_target_and_keeps_five_runs(self):
        makefile = "all: a sub/b\na:\n\t@echo from-a\nsub/b:\n\t@echo from-b\n"
        with tempfile.TemporaryDirectory() as state:
            for _ in range(6):
                status, out = pmake(makefile, state=state)
            runs = sorted(Path(state, "pmake").iterdir())
            self.assertEqual(len(runs), 5)
            self.assertIn(f"pmake logs: {runs[-1]}", out.splitlines()[0])
            logs = {p.name: p.read_text() for p in runs[-1].iterdir()}
            self.assertEqual(logs, {
                "_output.log": "from-a\nfrom-b\n", "a.log": "from-a\n",
                "sub%2Fb.log": "from-b\n", "all.log": ""})

            pmake(makefile, "-j4", state=state)
            newest = max(Path(state, "pmake").iterdir())
            self.assertEqual([p.name for p in newest.iterdir()], ["_output.log"])


    def test_lastlog_opens_failed_target_else_full_output(self):
        with tempfile.TemporaryDirectory() as state:
            # Stand-in editor: show the line argument, then the file.
            editor = """sh -c 'echo "$0"; cat "$1"'"""
            env = dict(os.environ, XDG_STATE_HOME=state, VISUAL=editor, EDITOR="false")

            def lastlog():
                return subprocess.check_output([PMAKE, "lastlog"], env=env, text=True)

            pmake("all: ok bad\nok:\n\t@echo fine\nbad:\n\t@echo boom; exit 1\n", state=state)
            self.assertTrue(lastlog().startswith("+2\nboom\n"))
            self.assertNotIn("fine", lastlog())
            pmake("all:\n\t@echo fine\n", state=state)
            self.assertEqual(lastlog(), "+1\nfine\n")


class InstallScriptTest(unittest.TestCase):
    def test_install_update_uninstall_and_foreign_pmake_is_kept(self):
        root = PMAKE.parent
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home, PRETTYMAKE_REPO=str(root), XDG_STATE_HOME="")
            link = Path(home, ".local/bin/pmake")
            clone = Path(home, ".local/share/prettymake")

            def script(name):
                # Piped into sh, as the README does it.
                return subprocess.run(
                    ["sh"], input=(root / name).read_text(), env=env, text=True, capture_output=True)

            for _ in range(2):  # the second run updates
                result = script("install.sh")
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(os.readlink(link), str(clone / "pmake"))
            self.assertEqual(script("uninstall.sh").returncode, 0)
            self.assertFalse(link.is_symlink() or clone.exists())

            link.write_text("someone else's")
            self.assertNotEqual(script("install.sh").returncode, 0)
            script("uninstall.sh")
            self.assertEqual(link.read_text(), "someone else's")


if __name__ == "__main__":
    unittest.main()
