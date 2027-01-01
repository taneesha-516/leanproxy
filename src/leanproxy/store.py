"""Private copies of texts that were sent shortened, so that nothing is really lost.

One file per text in ~/.leanproxy/store. The file name comes from the text itself, so the same
text always gets the same id. Never log a text or put one in an error message.
"""

import hashlib
import os
import re
import tempfile
import time
from pathlib import Path

KEEP_SECONDS = 24 * 60 * 60  # counted from the last time the text was sent
_ID = re.compile(r"[0-9a-f]{16}")


def text_id(text: str) -> str:
    return hashlib.sha256(_encode(text)).hexdigest()[:16]


def _encode(text: str) -> bytes:
    return text.encode("utf-8", "surrogatepass")  # JSON may hold half of an emoji


class Store:
    def __init__(self, folder: Path | None = None) -> None:
        self.folder = folder or Path.home() / ".leanproxy" / "store"
        # A text that was sent in full once must stay full, or the prompt cache breaks.
        self._failed: set[str] = set()
        self._cleaned = 0.0
        self._clean()

    def save(self, text: str) -> bool:
        """Keep a copy for 24 more hours. False means: there is no copy, so send the full text."""
        name = text_id(text)
        if name in self._failed:
            return False
        try:
            self._write(self.folder / name, _encode(text))
        except OSError:
            self._failed.add(name)
            return False
        self._clean()
        return True

    def load(self, name: str) -> str | None:
        """The full text, or None if there is no such copy (any more)."""
        if not _ID.fullmatch(name):  # also keeps `../` out of the path
            return None
        path = self.folder / name
        try:
            if path.stat().st_mtime < time.time() - KEEP_SECONDS:
                return None
            return path.read_bytes().decode("utf-8", "surrogatepass")
        except (OSError, UnicodeDecodeError):
            return None

    def _write(self, path: Path, data: bytes) -> None:
        try:
            os.utime(path)  # already saved: only start its 24 hours again
            return
        except FileNotFoundError:
            pass
        self.folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        # mkstemp files are readable by this user only. The rename makes a half copy impossible.
        handle, temp = tempfile.mkstemp(suffix=".tmp", dir=self.folder)
        try:
            with os.fdopen(handle, "wb") as file:
                file.write(data)
            os.replace(temp, path)
        except OSError:
            Path(temp).unlink(missing_ok=True)
            raise

    def _clean(self) -> None:
        """Delete old copies, at most once an hour."""
        # ponytail: runs at start and on a save, so a stopped or idle proxy deletes nothing.
        now = time.time()
        if now - self._cleaned < 3600:
            return
        self._cleaned = now
        try:
            for path in self.folder.iterdir():
                ours = _ID.fullmatch(path.name) or path.suffix == ".tmp"
                if ours and path.stat().st_mtime < now - KEEP_SECONDS:
                    path.unlink()
        except OSError:
            pass  # no folder yet, or a file is in use: try again in an hour
