"""Runs MC38-Check (Gonal 2026), whose files stay unchanged, on macOS and Linux.

The tool closes the pipe to its counter and then calls Popen.communicate(), which works on Windows only: on macOS and Linux Python stops
with "flush of closed file". Here a pipe that is already closed is treated as absent. Nothing in the counting or the calls is touched.

python3 mc38_check_posix.py TOOL_FOLDER ARGUMENTS_OF_THE_TOOL ...
"""
import runpy, subprocess, sys

original = subprocess.Popen.communicate


def communicate(self, *a, **k):
    if self.stdin and self.stdin.closed:
        self.stdin = None
    return original(self, *a, **k)


subprocess.Popen.communicate = communicate

if __name__ == "__main__":
    folder = sys.argv[1]
    sys.argv = [f"{folder}/src/mc38_check.py", *sys.argv[2:]]
    sys.path.insert(0, f"{folder}/src")
    runpy.run_path(sys.argv[0], run_name="__main__")
