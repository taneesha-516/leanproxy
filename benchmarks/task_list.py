"""The 20 benchmark tasks, with their checks and SOLUTIONS. Never show this file to an agent."""

import json
from dataclasses import dataclass, field

Edit = tuple[str, str, str]  # file, old text, new text


@dataclass(frozen=True)
class Task:
    name: str
    kind: str  # bug, edit or hunt
    prompt: str
    check: str = ""  # a pytest file; TinyDB's own tests must pass too
    answer: str = ""  # hunts only: the expected line in ANSWER.txt
    setup: tuple[Edit, ...] = ()  # breaks the code before the agent starts
    solution: tuple[Edit, ...] = ()  # edits only; a bug is solved by the original code
    files: dict[str, str] = field(default_factory=dict)  # extra files the agent gets


def bug(name: str, prompt: str, file: str, good: str, bad: str, check: str) -> Task:
    return Task(name, "bug", prompt, check, setup=((file, good, bad),))


def hunt(name: str, question: str, answer: str, files: dict[str, str]) -> Task:
    prompt = f"{question} Write only the answer, on one line, to a new file ANSWER.txt."
    return Task(name, "hunt", prompt, answer=answer, files=files)


HEAD = """from tinydb import TinyDB, where
from tinydb.storages import JSONStorage, MemoryStorage
from tinydb.table import Document

def memory():
    db = TinyDB(storage=MemoryStorage)
    db.insert_multiple({"n": i} for i in range(1, 6))
    return db

"""

BUGS = [
    bug(
        "bug-search-copy",
        "I call db.search(q) and pop an item from the list it returns. When I run the same "
        "search again, that document is missing, although it is still in the database. Fix it.",
        "tinydb/table.py",
        "            return cached_results[:]\n",
        "            return cached_results\n",
        HEAD
        + """def test_changing_a_result_list_is_harmless():
    db = memory()
    for _ in range(3):
        found = db.search(where("n") > 2)
        assert len(found) == 3
        found.pop()
""",
    ),
    bug(
        "bug-cache-eviction",
        "The query cache throws away queries I use all the time and keeps ones I used once. It "
        "should drop the entry that was used longest ago. Fix it.",
        "tinydb/utils.py",
        "        if value is not _missing:\n            self.cache.move_to_end(key, last=True)\n",
        "        if value is not _missing:\n",
        """from tinydb.utils import LRUCache

def test_get_counts_as_use():
    cache = LRUCache(capacity=2)
    cache["a"], cache["b"] = 1, 2
    assert cache.get("a") == 1
    cache["c"] = 3
    assert cache.lru == ["a", "c"]
""",
    ),
    bug(
        "bug-broken-file",
        "After I remove documents from a database stored in a JSON file, opening it again fails "
        "with 'json.decoder.JSONDecodeError: Extra data'. Fix it.",
        "tinydb/storages.py",
        "        self._handle.truncate()\n",
        "",
        HEAD
        + """def test_file_can_shrink(tmp_path):
    with TinyDB(tmp_path / "db.json") as db:
        db.insert_multiple({"text": "x" * 50} for _ in range(5))
        db.remove(doc_ids=[2, 3, 4, 5])
    with TinyDB(tmp_path / "db.json") as db:
        assert db.all() == [{"text": "x" * 50}]
""",
    ),
    bug(
        "bug-fragment-none",
        "Query().fragment({'email': None}) also finds documents that have no 'email' field at "
        "all. It should only find documents where the field exists and is None. Fix it.",
        "tinydb/queries.py",
        "if key not in value or value[key] != document[key]:",
        "if value.get(key) != document[key]:",
        """from tinydb import Query

def test_missing_field_is_not_none():
    query = Query().fragment({"email": None})
    assert query({"email": None, "id": 1})
    assert not query({"id": 1})
    assert not query({"email": "x"})
""",
    ),
    bug(
        "bug-not-query",
        "If I search with a query and then with its opposite (~query), the second search returns "
        "the results of the first one. Fix it.",
        "tinydb/queries.py",
        "('not', self._hash) if self.is_cacheable()",
        "self._hash if self.is_cacheable()",
        HEAD
        + """def test_opposite_query_has_its_own_results():
    db, query = memory(), where("n") > 3
    assert [d["n"] for d in db.search(query)] == [4, 5]
    assert [d["n"] for d in db.search(~query)] == [1, 2, 3]
    assert [d["n"] for d in db.search(~~query)] == [4, 5]
    assert (~query).is_cacheable()
""",
    ),
    bug(
        "bug-lost-document",
        "insert_multiple() silently loses data when the list mixes Document objects that have "
        "their own ID with plain dicts: a plain dict can overwrite a Document. Fix it.",
        "tinydb/table.py",
        "                    self._next_id = None\n                    continue\n",
        "                    continue\n",
        HEAD
        + """def test_mixed_insert_keeps_everything():
    db = memory()
    assert db.insert_multiple([Document({"n": 6}, 6), {"n": 7}, {"n": 8}]) == [6, 7, 8]
    assert [d["n"] for d in db] == list(range(1, 9))
    ids = db.insert_multiple([Document({}, 11), Document({}, 9), {}, {}])
    assert len(set(ids)) == 4 and len(db) == 12
""",
    ),
    bug(
        "bug-drop-table",
        "After db.drop_table('logs'), I fill db.table('logs') again. The IDs carry on from the "
        "old table instead of starting at 1. Fix it.",
        "tinydb/database.py",
        "        if name in self._tables:\n            del self._tables[name]\n",
        "",
        HEAD
        + """def test_dropped_table_starts_again():
    db = memory()
    db.table("logs").insert_multiple([{}, {}])
    db.drop_table("logs")
    assert db.table("logs").insert({}) == 1
    assert len(db) == 5
""",
    ),
    bug(
        "bug-get-many",
        "db.get(doc_ids=[1, 2]) always returns an empty list, even though documents 1 and 2 "
        "exist. Fix it.",
        "tinydb/table.py",
        "set(str(doc_id) for doc_id in doc_ids)",
        "set(doc_ids)",
        HEAD
        + """def test_get_by_many_ids():
    db = memory()
    assert [d.doc_id for d in db.get(doc_ids=[1, 3, 99])] == [1, 3]
    assert db.get(doc_ids=["2"]) == [{"n": 2}]
""",
    ),
]

EDITS = [
    Task(
        "edit-count-all",
        "edit",
        "Let Table.count() be called without a query. It should then return the number of all "
        "documents in the table. count(query) must keep working as before.",
        HEAD
        + """def test_count():
    db = memory()
    assert db.count() == 5
    assert db.count(where("n") > 3) == 2
    assert db.table("empty").count() == 0
""",
        solution=(
            (
                "tinydb/table.py",
                "    def count(self, cond: QueryLike) -> int:\n",
                "    def count(self, cond: Optional[QueryLike] = None) -> int:\n",
            ),
            (
                "tinydb/table.py",
                "        return len(self.search(cond))\n",
                "        return len(self) if cond is None else len(self.search(cond))\n",
            ),
        ),
    ),
    Task(
        "edit-multiply",
        "edit",
        "Add an update operation multiply(field, n) to tinydb/operations.py. It multiplies a "
        "field by n and is used like the other operations: db.update(multiply('price', 2)).",
        HEAD
        + """from tinydb.operations import multiply

def test_multiply():
    db = memory()
    db.update(multiply("n", 10), where("n") == 3)
    assert [d["n"] for d in db] == [1, 2, 30, 4, 5]
""",
        solution=(
            (
                "tinydb/operations.py",
                "def subtract(",
                "def multiply(field: str, n: Union[int, float]) -> "
                "Callable[[MutableMapping], None]:\n"
                '    """Multiply a given field in the document by ``n``."""\n'
                "    def transform(doc: MutableMapping):\n"
                "        doc[field] *= n\n\n"
                "    return transform\n\n\ndef subtract(",
            ),
        ),
    ),
    Task(
        "edit-between",
        "edit",
        "Add a query method between(low, high): where('age').between(18, 30) finds documents "
        "with 18 <= age <= 30. Values that cannot be compared must not match and must not raise.",
        HEAD
        + """def test_between():
    db = memory()
    db.insert_multiple([{"n": "3"}, {"n": None}, {"other": 3}])
    assert [d["n"] for d in db.search(where("n").between(2, 4))] == [2, 3, 4]
    assert [d["n"] for d in db.search(where("n").between(2, 3))] == [2, 3]
    assert [d["n"] for d in db.search(where("n").between(1, 3))] == [1, 2, 3]
""",
        solution=(
            (
                "tinydb/queries.py",
                "    def one_of(self,",
                "    def between(self, low: Any, high: Any) -> QueryInstance:\n"
                '        """Test for ``low <= value <= high``."""\n'
                "        return (self >= low) & (self <= high)\n\n"
                "    def one_of(self,",
            ),
        ),
    ),
    Task(
        "edit-search-limit",
        "edit",
        "Add an optional argument limit to Table.search(): db.search(query, limit=2) returns at "
        "most the first 2 matches. Without limit nothing changes, also right after a search "
        "with a limit.",
        HEAD
        + """def test_limit():
    db, query = memory(), where("n") > 1
    for limit, expected in [(2, 2), (None, 4), (1, 1), (0, 0), (9, 4)]:
        found = [d["n"] for d in db.search(query, limit=limit)]
        assert found == [2, 3, 4, 5][:expected]
    assert len(db.search(query)) == 4
""",
        solution=(
            (
                "tinydb/table.py",
                "    def search(self, cond: QueryLike) -> list[Document]:\n",
                "    def search(\n        self, cond: QueryLike, limit: Optional[int] = None\n"
                "    ) -> list[Document]:\n",
            ),
            ("tinydb/table.py", "return cached_results[:]\n", "return cached_results[:limit]\n"),
            (
                "tinydb/table.py",
                "            self._query_cache[cond] = docs[:]\n\n        return docs\n",
                "            self._query_cache[cond] = docs[:]\n\n        return docs[:limit]\n",
            ),
        ),
    ),
    Task(
        "edit-write-cache-size",
        "edit",
        "CachingMiddleware always writes to disk after 1000 changes. Add an optional argument: "
        "CachingMiddleware(JSONStorage, write_cache_size=10) writes after 10 changes. The "
        "default stays WRITE_CACHE_SIZE.",
        HEAD
        + """from tinydb.middlewares import CachingMiddleware

def writes(changes, *args, **kwargs):
    storage = CachingMiddleware(MemoryStorage, *args, **kwargs)()
    for i in range(changes):
        storage.write({"t": {"1": {"i": i}}})
    return storage.storage.memory

def test_write_cache_size():
    assert writes(2, write_cache_size=3) is None
    assert writes(3, write_cache_size=3) == {"t": {"1": {"i": 2}}}
    assert writes(999) is None
    assert writes(1000) == {"t": {"1": {"i": 999}}}
""",
        solution=(
            (
                "tinydb/middlewares.py",
                "    def __init__(self, storage_cls):\n",
                "    def __init__(self, storage_cls, write_cache_size=None):\n",
            ),
            (
                "tinydb/middlewares.py",
                "        self._closed = False\n",
                "        self._closed = False\n"
                "        if write_cache_size is not None:\n"
                "            self.WRITE_CACHE_SIZE = write_cache_size\n",
            ),
        ),
    ),
    Task(
        "edit-rename",
        "edit",
        "Rename the helper with_typehint to typehint_base everywhere in the tinydb package. "
        "Leave no trace of the old name there.",
        """from pathlib import Path

import tinydb
from tinydb import utils

def test_renamed_everywhere():
    assert utils.typehint_base(dict) is object
    assert "typehint_base" in utils.__all__
    for file in Path(tinydb.__file__).parent.glob("*.py"):
        assert "with_typehint" not in file.read_text(encoding="utf-8"), file.name
    plugin = Path(tinydb.__file__).with_name("mypy_plugin.py").read_text(encoding="utf-8")
    assert "tinydb.utils.typehint_base" in plugin
""",
        solution=(
            ("tinydb/database.py", "import with_typehint", "import typehint_base"),
            ("tinydb/database.py", "= with_typehint(", "= typehint_base("),
            ("tinydb/mypy_plugin.py", "utils.with_typehint", "utils.typehint_base"),
            ("tinydb/utils.py", "'with_typehint'", "'typehint_base'"),
            ("tinydb/utils.py", "def with_typehint(", "def typehint_base("),
            ("tinydb/utils.py", "Foo(with_typehint(", "Foo(typehint_base("),
        ),
    ),
]


def clock(i: int) -> str:
    return f"2026-03-02 {9 + i // 3600:02}:{i // 60 % 60:02}:{i % 60:02}"


def config_log() -> str:
    keys = ["log_level", "cache_ttl", "max_upload_mb", "pool_timeout_ms", "theme", "retry_limit"]
    changes = dict(zip([40, 170, 305, 431, 520, 610], keys, strict=True))
    lines = []
    for i in range(700):
        if i in changes:
            lines.append(f"{clock(i)} INFO config changed: {changes[i]}")
        elif i > 437 and i % 3 == 0:
            lines += [f"{clock(i)} WARN retrying database connection"] * 5
            lines.append(f"{clock(i)} ERROR request {i} failed: no database connection")
        else:
            lines.append(f"{clock(i)} INFO request {i} done in {i * 37 % 90 + 5} ms")
    return "\n".join(lines) + "\n"


def worker_log() -> str:
    lines = []
    for i in range(400):
        lines.append(f"{clock(i)} worker-{i % 7} started job-{1000 + i * 7}")
        if i >= 9 and i - 9 != 263:
            lines.append(f"{clock(i)} worker-{(i - 9) % 7} finished job-{1000 + (i - 9) * 7}")
    lines += [f"{clock(i + 9)} worker-{i % 7} finished job-{1000 + i * 7}" for i in range(391, 400)]
    return "\n".join(lines) + "\n"


def build_log() -> str:
    lines = []
    for i in range(150):
        bar = "\r".join(f"module_{i} {p}%" for p in range(0, 101, 10))
        took = "48.2s" if i == 88 else f"{i * 53 % 40 + 1}.{i % 10}s" if i % 4 else f"{900 - i}ms"
        lines += [bar, f"\x1b[32mdone\x1b[0m module_{i} took {took}"]
    return "\n".join(lines) + "\n"


def orders_json() -> str:
    orders = []
    for i in range(120):
        items = [
            {"sku": f"S{(i * 3 + k) % 50}", "price": (i * 7 + k * 5) % 60 + 1} for k in range(4)
        ]
        total = sum(item["price"] for item in items) + (3 if i == 77 else 0)
        orders.append({"id": f"ORD-{4000 + i * 3}", "items": items, "total": total})
    return json.dumps({"orders": orders}, indent=2) + "\n"


def flaky_runs() -> dict[str, str]:
    files = {}
    for run in range(1, 6):
        lines = []
        for i in range(150):
            failed = i == 31 or (i == 112 and run in (2, 5))
            result = "FAILED" if failed else "PASSED"
            lines.append(
                f"tests/test_shop.py::test_case_{i:03} {result} [{(i + 1) * 100 // 150:3}%]"
            )
        files[f"logs/run_{run}.log"] = "\n".join(lines) + "\n"
    return files


def payment_log() -> str:
    lines = ["=================== FAILURES ==================="]
    for i in range(45):
        error = "ConnectionError: could not reach payments.test:443"
        if i == 29:
            error = "AssertionError: assert 1080 == 1008"
        lines += [
            f"_______________ test_payment_{i * 11:03} _______________",
            "",
            f"    def test_payment_{i * 11:03}(client):",
            f'        response = client.post("/pay", json={{"amount": {i * 36}}})',
            f'>       assert response.json()["amount"] == {i * 36}',
            f"E       {error}",
            "",
            f"tests/test_payments.py:{i * 9 + 14}: {error.split(':')[0]}",
        ]
    return "\n".join([*lines, "=================== 45 failed in 93.10s ==================="]) + "\n"


HUNTS = [
    hunt(
        "hunt-config-change",
        "In logs/app.log, which config key was the last one changed before the first ERROR line?",
        "pool_timeout_ms",
        {"logs/app.log": config_log()},
    ),
    hunt(
        "hunt-unfinished-job",
        "In logs/worker.log every job is started and later finished, except one that never "
        "finishes. Which job is it (for example job-1234)?",
        "job-2841",
        {"logs/worker.log": worker_log()},
    ),
    hunt(
        "hunt-slowest-module",
        "In logs/build.log, which module took the longest to build (for example module_12)?",
        "module_88",
        {"logs/build.log": build_log()},
    ),
    hunt(
        "hunt-wrong-total",
        "In logs/orders.json the total of each order should be the sum of its item prices. One "
        "order is wrong. What is its id?",
        "ORD-4231",
        {"logs/orders.json": orders_json()},
    ),
    hunt(
        "hunt-flaky-test",
        "logs/ holds the output of 5 test runs of the same code. One test is flaky: it passes in "
        "some runs and fails in others. What is its name (for example test_case_001)?",
        "test_case_112",
        flaky_runs(),
    ),
    hunt(
        "hunt-real-failure",
        "In logs/pytest.log most tests failed because the network was down. One test failed for "
        "another reason. What is its name (for example test_payment_001)?",
        "test_payment_319",
        {"logs/pytest.log": payment_log()},
    ),
]

TASKS = {task.name: task for task in [*BUGS, *EDITS, *HUNTS]}
