"""The page with the money spent and saved. How it looks and refreshes is checked by hand."""

import re

import httpx
import pytest
from fastapi.testclient import TestClient

from leanproxy.app import create_app


@pytest.fixture
def client():
    def provider(_):
        return httpx.Response(200, stream=httpx.ByteStream(b"MARKER"))

    upstream = httpx.AsyncClient(transport=httpx.MockTransport(provider))
    with TestClient(create_app(client=upstream)) as client:
        yield client


def test_the_page_shows_real_numbers_from_stats(client):
    reply = client.get("/dashboard")
    assert reply.status_code == 200 and reply.headers["content-type"].startswith("text/html")
    used = re.findall(r"stats\.(\w+)", reply.text)
    assert used[:2] == ["spent_usd", "saved_usd_estimate"]  # story 6.1 adds these two
    assert used[2:] == ["requests", "tool_chars_before", "tool_chars_after"]
    assert set(used[2:]) <= client.get("/stats").json().keys()
    assert re.findall(r"<dt>(.*?)</dt>", reply.text) == ["Money spent", "Money saved (estimate)"]


def test_the_demo_is_labelled_as_a_demo(client):
    page = client.get("/dashboard").text
    assert page.count('<p class="tag fake">Demo number</p>') == 2  # one beside each amount
    assert "Demo, not live" in page and "made-up requests" in page


def test_the_page_loads_nothing_from_the_internet(client):
    page = client.get("/dashboard").text
    # The font is inside the page. Its letters are taken out, as they can look like an address.
    page = re.sub(r"url\(data:font/woff2;base64,[\w+/=]+\)", "", page)
    assert "default-src 'none'; connect-src 'self'" in page
    assert not re.search(r"https?:|//\w|@import|url\(", page)
    assert all(link.startswith("data:") for link in re.findall(r"(?:src|href)=\"(.*?)\"", page))
    assert re.findall(r"fetch\((.*?),", page) == ['"stats"']


def test_no_text_or_key_reaches_the_page(client):
    headers = {"x-api-key": "sk-fake-key", "anthropic-version": "2023-06-01"}
    reply = client.post("/v1/messages", json={"messages": "MARKER"}, headers=headers)
    assert reply.text == "MARKER"
    shown = client.get("/dashboard").text + client.get("/stats").text
    assert "sk-fake-key" not in shown and "MARKER" not in shown


def test_opening_the_page_changes_no_number(client):
    before = client.get("/stats").json()
    client.get("/dashboard")
    assert client.get("/stats").json() == before
