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


def test_the_page_shows_two_numbers_from_stats(client):
    reply = client.get("/dashboard")
    assert reply.status_code == 200 and reply.headers["content-type"].startswith("text/html")
    assert re.findall(r"stats\.(\w+)", reply.text) == ["spent_usd", "saved_usd_estimate"]
    assert re.findall(r"<dt>(.*?)</dt>", reply.text) == ["Money spent", "Money saved (estimate)"]


def test_the_page_loads_nothing_from_the_internet(client):
    page = client.get("/dashboard").text
    assert "default-src 'none'; connect-src 'self'" in page
    assert not re.search(r"https?:|//\w|@import|url\(", page)
    assert re.findall(r"(?:src|href)=\"(.*?)\"", page) == ["data:,"]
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
