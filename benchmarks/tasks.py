"""Prepare and check the benchmark tasks. They run on TinyDB (MIT licence), at a fixed commit.

python benchmarks/tasks.py list
python benchmarks/tasks.py prepare <task> <new folder>    # also prints what to do
python benchmarks/tasks.py check <task> <folder>          # exit code 0 = pass

The first use downloads TinyDB. An agent must only see the prepared folder: the solutions are
in task_list.py.
"""

import functools
import io
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from task_list import TASKS, Edit, Task

REPO = "https://github.com/msiemens/tinydb"
COMMIT = "378f4af53c4f02fa70228fc21e2658fc2ec7c2db"
ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "benchmarks" / ".cache" / "tinydb.git"
CHECK_SECONDS = 120


def git(*args: str) -> bytes:
    command = ["git", "-c", "core.autocrlf=false", "--git-dir", str(CACHE), *args]
    return subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout


@functools.cache
def original() -> bytes:
    """TinyDB at COMMIT as a zip file. Git checks that the download matches the commit."""
    if not CACHE.exists():
        CACHE.parent.mkdir(exist_ok=True)
        subprocess.run(["git", "init", "-q", "--bare", str(CACHE)], check=True)
    try:
        return git("archive", "--format=zip", COMMIT)
    except subprocess.CalledProcessError:  # not downloaded yet
        git("fetch", "-q", "--depth", "1", REPO, COMMIT)
        return git("archive", "--format=zip", COMMIT)


def unpack(folder: Path, only: str = "") -> None:
    with zipfile.ZipFile(io.BytesIO(original())) as archive:
        # pytest.ini needs a plugin that our setup does not have.
        names = [n for n in archive.namelist() if n.startswith(only) and n != "pytest.ini"]
        archive.extractall(folder, names)


def apply(edits: tuple[Edit, ...], folder: Path) -> None:
    for file, old, new in edits:
        text = (folder / file).read_bytes().decode()
        if text.count(old) != 1:
            raise ValueError(f"{file}: expected exactly one {old!r}")
        (folder / file).write_bytes(text.replace(old, new).encode())


def prepare(task: Task, folder: Path) -> None:
    """Fill a new folder. It has no Git history, which would give the answer away."""
    folder = folder.resolve()
    if ROOT in folder.parents:
        raise SystemExit("Pick a folder outside this project: the solutions are in here.")
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty.")
    unpack(folder)
    apply(task.setup, folder)
    for file, text in task.files.items():
        (folder / file).parent.mkdir(exist_ok=True)
        (folder / file).write_bytes(text.encode())


def solve(task: Task, folder: Path) -> None:
    """Apply the saved solution. Only the tests use this, to prove that a check can pass."""
    if task.kind == "bug":
        unpack(folder, "tinydb/")
    apply(task.solution, folder)
    if task.answer:
        (folder / "ANSWER.txt").write_text(task.answer + "\n", encoding="utf-8")


def check(task: Task, folder: Path) -> tuple[bool, str]:
    """Return pass or fail, and why. Only the agent's `tinydb/` or ANSWER.txt is used."""
    if task.answer:
        try:
            raw = (folder / "ANSWER.txt").read_bytes()
        except OSError:
            return False, "There is no ANSWER.txt."
        # Windows PowerShell writes UTF-16 for `echo x > ANSWER.txt`.
        encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        given = raw.decode(encoding, errors="replace").strip(" \r\n\t`'\"")
        return given == task.answer, f"The answer given is {given[:80]!r}."
    if not (folder / "tinydb").is_dir():
        return False, "The tinydb folder is gone."
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        judge = Path(temp)
        unpack(judge, "tests/")
        ignore = shutil.ignore_patterns("__pycache__")
        shutil.copytree(folder / "tinydb", judge / "tinydb", ignore=ignore)
        (judge / "test_task.py").write_text(task.check, encoding="utf-8")
        command = [sys.executable, "-m", "pytest", "-qx", "-p", "no:cacheprovider"]
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "PYTHONPATH"))}
        try:
            result = subprocess.run(
                [*command, "test_task.py", "tests"],
                cwd=judge,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=CHECK_SECONDS,
            )
        except subprocess.TimeoutExpired:
            return False, f"The check took more than {CHECK_SECONDS} seconds."
    return result.returncode == 0, result.stdout.decode(errors="replace")


def main(args: list[str]) -> int:
    if args == ["list"]:
        print("\n".join(TASKS))
        return 0
    if len(args) != 3 or args[0] not in ("prepare", "check") or args[1] not in TASKS:
        print(__doc__)
        return 2
    task, folder = TASKS[args[1]], Path(args[2])
    if args[0] == "prepare":
        prepare(task, folder)
        print(task.prompt)
        return 0
    passed, why = check(task, folder)
    print(f"{why}\n{'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
