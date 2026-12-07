# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright © 2026 lucya.systems — https://lucya.systems
"""gallery.cfg `translations = off` pins the public gallery to `language`:
no selector, and neither the cookie, the browser nor `?lang=` changes it."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def gallery_cfg(photos_dir):
    path = photos_dir / ".gallery" / "gallery.cfg"
    original = path.read_bytes()
    yield lambda extra: path.write_text(original.decode("utf-8") + "\n" + extra + "\n", encoding="utf-8")
    path.write_bytes(original)


def test_the_selector_is_there_by_default(client):
    body = client.get("/albums").text
    assert 'href="/lang/de' in body


def test_translations_off_hides_the_selector_and_ignores_the_cookie(client, gallery_cfg):
    gallery_cfg("language = de\ntranslations = off")
    visitor = TestClient(client.app, cookies={"lang": "jp"},
                         headers={"accept-language": "ja,en;q=0.5"})
    body = visitor.get("/album/berlin").text
    assert 'href="/lang/' not in body
    assert '<html lang="de"' in body
    assert "überwiegend in der Kälte" in body          # album_de.md


def test_translations_off_pins_the_api_too(client, gallery_cfg):
    german = client.get("/api/stats?lang=de").json()
    english = client.get("/api/stats?lang=en").json()
    assert german != english
    gallery_cfg("translations = off")
    assert client.get("/api/stats?lang=de").json() == english


def test_language_is_the_fallback_for_a_first_visit(client, gallery_cfg):
    gallery_cfg("language = de")
    body = TestClient(client.app).get("/albums").text
    assert '<html lang="de"' in body
    assert 'href="/lang/en' in body
