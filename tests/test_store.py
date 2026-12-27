"""The private copies of texts that were sent shortened."""

import os
import stat
import time

import pytest

from leanproxy.store import Store, text_id


@pytest.mark.parametrize(
    "text", ["caf\u00e9 \U0001f600\n", "a\r\nb\rc\n", "half an emoji: \ud83d", "\x00\x1b[31m", ""]
)
def test_the_exact_text_comes_back(tmp_path, text):
    store = Store(tmp_path)
    assert store.save(text)
    assert store.load(text_id(text)) == text


def test_the_same_text_has_one_id_and_one_copy_after_a_restart_too(tmp_path):
    for _ in range(2):
        assert Store(tmp_path).save("same")
    assert [path.name for path in tmp_path.iterdir()] == [text_id("same")]
    assert text_id("same") == "0967115f2813a354"  # must never change: it is in old requests
    assert text_id("same") != text_id("other")


def test_the_default_place_is_private(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    Store().save("x")
    path = tmp_path / ".leanproxy" / "store" / text_id("x")
    assert path.read_text() == "x"
    if os.name != "nt":  # on Windows the home folder itself is private
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700


def test_a_text_that_was_not_saved_once_stays_unsaved(tmp_path):
    folder = tmp_path / "store"
    folder.write_text("a file is in the way")
    store = Store(folder)
    assert store.save("x") is False
    folder.unlink()
    assert store.save("x") is False  # it was sent in full, so it must stay full
    assert store.save("y") is True


def test_copies_are_deleted_24_hours_after_the_last_send(tmp_path):
    store = Store(tmp_path)
    for text, hours in (("old", 25), ("young", 23), ("sent again", 25)):
        store.save(text)
        then = time.time() - hours * 3600
        os.utime(tmp_path / text_id(text), (then, then))
    (tmp_path / "notes.txt").write_text("not ours")
    os.utime(tmp_path / "notes.txt", (0, 0))
    assert store.load(text_id("old")) is None
    store.save("sent again")
    Store(tmp_path)
    left = {path.name for path in tmp_path.iterdir()}
    assert left == {text_id("young"), text_id("sent again"), "notes.txt"}


@pytest.mark.parametrize("name", ["", "../secret", "0" * 15, "0" * 16, "G" * 16, "0" * 16 + "\n"])
def test_a_wrong_id_finds_nothing(tmp_path, name):
    (tmp_path / "secret").write_text("x")
    (tmp_path / "store").mkdir()
    assert Store(tmp_path / "store").load(name) is None
