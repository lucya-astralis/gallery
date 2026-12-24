# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright © 2026 lucya.systems — https://lucya.systems
"""Aperture as a Lucent tool (beta): pairing, the connector API and "Sign in
with Lucent". Lucent itself is played by a stand-in for `lucent._post`, so
this suite needs no second service; the lucent repository tests the other
side of the same contract.
"""

import base64
import hashlib
import hmac
import json
import os
import stat
import time
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient

from aperture.console import lucent, security
from aperture.console.app import app as console_app

PASSWORD = "console-test-password"
ISSUER = "http://lucent.test"
CLIENT_SECRET = "s" * 43


def _b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def hs256(claims: dict, secret: str = CLIENT_SECRET, alg: str = "HS256") -> str:
    head = _b64u(json.dumps({"alg": alg, "typ": "JWT"}).encode())
    body = _b64u(json.dumps(claims).encode())
    sig = _b64u(hmac.new(secret.encode(), f"{head}.{body}".encode(), hashlib.sha256).digest())
    return f"{head}.{body}.{sig}"


class FakeLucent:
    """Answers the two calls Aperture makes: pairing, and the token exchange."""

    def __init__(self):
        self.sent = []
        self.connector_secret = None
        self.claims = {}

    def __call__(self, url, *, json_body=None, form=None, basic=None):
        self.sent.append((url, json_body, form, basic))
        if url.endswith("/api/connect/pair"):
            self.connector_secret = json_body["connector_secret"]
            assert json_body["id_token_alg"] == "HS256"
            return {"tool_id": 7, "client_id": "aperture-abc", "client_secret": CLIENT_SECRET,
                    "issuer": ISSUER, "id_token_alg": "HS256", "contract": 1}
        if url.endswith("/oidc/token"):
            assert basic == ("aperture-abc", CLIENT_SECRET)
            now = int(time.time())
            claims = {"iss": ISSUER, "aud": "aperture-abc", "sub": "1", "email": "lucya@example.org",
                      "iat": now, "exp": now + 300, **self.claims}
            return {"id_token": hs256(claims), "token_type": "Bearer"}
        raise AssertionError(url)


@pytest.fixture
def paired(indexed, monkeypatch):
    fake = FakeLucent()
    monkeypatch.setattr(lucent, "_post", fake)
    security.set_password(PASSWORD)
    security.reset()
    lucent._pending.clear()
    lucent.join(ISSUER, "ABCD-EFGH-JKLM", ui_url="http://testserver")
    yield fake, TestClient(console_app)
    lucent.leave()
    security.clear_password()
    security.reset()


def bearer(fake):
    return {"authorization": f"Bearer {fake.connector_secret}"}


# ---- pairing ----------------------------------------------------------------
def test_unpaired_aperture_has_no_connector(console):
    lucent.leave()
    assert console.get("/lucent/v1/manifest").status_code == 404
    assert console.get("/auth/lucent", follow_redirects=False).status_code == 404


def test_join_keeps_only_a_hash_of_the_connector_secret(paired):
    fake, _ = paired
    raw = lucent._path().read_text()
    assert fake.connector_secret not in raw
    assert json.loads(raw)["connector_secret_sha256"] == hashlib.sha256(fake.connector_secret.encode()).hexdigest()
    if os.name == "posix":
        assert stat.S_IMODE(lucent._path().stat().st_mode) == 0o600
    url, body, _, _ = fake.sent[0]
    assert url == f"{ISSUER}/api/connect/pair"
    assert body["redirect_uris"] == ["http://testserver/auth/lucent/callback"]


# ---- the connector API -------------------------------------------------------
def test_connector_needs_the_secret(paired):
    fake, c = paired
    assert c.get("/lucent/v1/status").status_code == 401
    assert c.get("/lucent/v1/status", headers={"authorization": "Bearer nope"}).status_code == 401
    # and the secret is not a session: the console itself stays closed
    assert c.get("/api/meta", headers=bearer(fake)).status_code == 401


def test_manifest_and_status(paired):
    fake, c = paired
    m = c.get("/lucent/v1/manifest", headers=bearer(fake)).json()
    assert m["kind"] == "aperture" and m["contract"] == 1
    assert {a["id"] for a in m["actions"]} == {"scan", "pause", "resume"}
    s = c.get("/lucent/v1/status", headers=bearer(fake)).json()
    assert s["state"] in ("ok", "warn", "down")
    assert [card["label"] for card in s["cards"]] == ["Fotos", "Archiv", "Indexer", "Speicher"]
    assert s["cards"][0]["value"] == "8"


def test_scan_goes_through_the_control_channel(paired):
    fake, c = paired
    r = c.post("/lucent/v1/actions/scan", headers=bearer(fake), json={"by": "lucent:lucya@example.org"})
    assert r.status_code == 200 and r.json()["ok"]
    assert r.json()["request_id"]
    assert c.post("/lucent/v1/actions/rm", headers=bearer(fake)).status_code == 404
    log = (security._audit_path()).read_text().splitlines()
    assert any('"scan requested"' in line and "lucent" in line for line in log)


def test_pause_and_resume(paired):
    fake, c = paired
    assert c.post("/lucent/v1/actions/pause", headers=bearer(fake)).json()["ok"]
    assert c.get("/lucent/v1/status", headers=bearer(fake)).json()["state"] == "warn"
    assert c.post("/lucent/v1/actions/resume", headers=bearer(fake)).json()["message"] == "Indexer läuft weiter."


# ---- sign in with Lucent ------------------------------------------------------
def _start(c):
    r = c.get("/auth/lucent", follow_redirects=False)
    assert r.status_code == 303
    loc = urlsplit(r.headers["location"])
    assert f"{loc.scheme}://{loc.netloc}{loc.path}" == f"{ISSUER}/oidc/authorize"
    q = {k: v[0] for k, v in parse_qs(loc.query).items()}
    assert q["code_challenge_method"] == "S256" and q["client_id"] == "aperture-abc"
    return q


def test_login_page_offers_lucent(paired):
    _, c = paired
    assert "Sign in with Lucent" in c.get("/login").text


def test_sign_in_with_lucent(paired):
    fake, c = paired
    q = _start(c)
    fake.claims = {"nonce": q["nonce"]}
    r = c.get("/auth/lucent/callback", params={"code": "abc", "state": q["state"], "iss": ISSUER})
    assert r.status_code == 200 and 'http-equiv="refresh"' in r.text
    form = fake.sent[-1][2]
    verifier = form["code_verifier"]
    assert _b64u(hashlib.sha256(verifier.encode()).digest()) == q["code_challenge"]
    s = c.get("/api/session").json()
    assert s["signed_in"] and s["via"] == "lucent" and s["who"] == "lucya@example.org"
    assert c.get("/api/meta").status_code == 200
    # the password still opens the door, and says so
    c.cookies.clear()
    c.post("/api/session", json={"password": PASSWORD})
    assert c.get("/api/session").json()["via"] == "password"


@pytest.mark.parametrize("claims", [
    {"nonce": "someone-elses"},
    {"aud": "another-client"},
    {"iss": "http://evil.test"},
    {"exp": 1},
])
def test_a_bad_id_token_is_refused(paired, claims):
    fake, c = paired
    q = _start(c)
    fake.claims = {"nonce": q["nonce"], **claims}
    r = c.get("/auth/lucent/callback", params={"code": "abc", "state": q["state"]}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/login?reason=lucent"
    assert not c.get("/api/session").json()["signed_in"]


def test_a_forged_signature_is_refused(paired):
    p = lucent.pairing()
    now = int(time.time())
    claims = {"iss": ISSUER, "aud": "aperture-abc", "iat": now, "exp": now + 60, "nonce": "n"}
    with pytest.raises(lucent.LucentError):
        lucent.verify_id_token(hs256(claims, secret="wrong"), p, "n")
    with pytest.raises(lucent.LucentError):
        lucent.verify_id_token(hs256(claims, alg="none"), p, "n")
    assert lucent.verify_id_token(hs256(claims), p, "n")["aud"] == "aperture-abc"


def test_a_callback_in_another_browser_is_refused(paired):
    fake, c = paired
    q = _start(c)
    fake.claims = {"nonce": q["nonce"]}
    other = TestClient(console_app)
    r = other.get("/auth/lucent/callback", params={"code": "abc", "state": q["state"]}, follow_redirects=False)
    assert r.headers["location"] == "/login?reason=lucent"
    # and the state is spent: the right browser cannot reuse it either
    r = c.get("/auth/lucent/callback", params={"code": "abc", "state": q["state"]}, follow_redirects=False)
    assert r.headers["location"] == "/login?reason=lucent"


def test_media_for_a_reference(paired):
    from aperture import db
    fake, c = paired
    c_ = db.conn()
    img = c_.execute("SELECT id FROM images WHERE filename = 'gate.jpg'").fetchone()["id"]
    with db.lock():
        c_.execute("INSERT OR IGNORE INTO tags (name) VALUES ('NB-LEN-26-0042-5')")
        tag = c_.execute("SELECT id FROM tags WHERE name = 'NB-LEN-26-0042-5'").fetchone()["id"]
        c_.execute("INSERT OR IGNORE INTO image_tags (image_id, tag_id) VALUES (?, ?)", (img, tag))
        c_.commit()
    try:
        m = c.get("/lucent/v1/manifest", headers=bearer(fake)).json()
        assert m["offers"] == ["media"] and m["icon"].startswith("<svg")
        assert c.get("/lucent/v1/media?ref=x").status_code == 401
        r = c.get("/lucent/v1/media", params={"ref": "nb-len-26-0042-5"}, headers=bearer(fake)).json()
        assert [i["id"] for i in r["items"]] == [str(img)] and r["items"][0]["album"] == "berlin"
        t = c.get(f"/lucent/v1/media/{img}/thumb", headers=bearer(fake))
        assert t.status_code == 200 and t.headers["content-type"] == "image/webp"
        assert c.get("/lucent/v1/media/999999/thumb", headers=bearer(fake)).status_code == 404
        assert c.get("/lucent/v1/media", headers=bearer(fake)).status_code == 400
    finally:
        with db.lock():
            c_.execute("DELETE FROM image_tags WHERE tag_id = ?", (tag,))
            c_.execute("DELETE FROM tags WHERE id = ?", (tag,))
            c_.commit()


def test_a_tag_write_lands_in_the_outbox(paired, monkeypatch):
    fake, c = paired
    pokes = []
    monkeypatch.setattr(lucent, "_poke_soon", lambda: pokes.append(1))
    from aperture.console import app as console
    rel = "berlin/gate.jpg"
    before = console.lib.read_tags(rel)
    try:
        console.lib.write_tags(rel, before + ["NB-LEN-26-0042-5"])
        console.lib.write_tags(rel, before)
        m = c.get("/lucent/v1/manifest", headers=bearer(fake)).json()
        assert m["events"]["emits"] == ["media.tag_added", "media.tag_removed"]
        assert c.get("/lucent/v1/events").status_code == 401
        ev = c.get("/lucent/v1/events", params={"after": 0}, headers=bearer(fake)).json()["events"]
        mine = [e for e in ev if e["subject"] == "NB-LEN-26-0042-5"]
        assert [e["type"] for e in mine] == ["media.tag_added", "media.tag_removed"]
        assert mine[0]["data"] == {"rel": rel, "title": "gate.jpg", "album": "berlin"}
        assert mine[0]["seq"] < mine[1]["seq"] and len(pokes) == 2
        later = c.get("/lucent/v1/events", params={"after": mine[1]["seq"]}, headers=bearer(fake)).json()["events"]
        assert later == []
    finally:
        console.lib.write_tags(rel, before)


def test_lucent_browses_albums_and_sets_tags(paired, monkeypatch):
    from aperture import db
    from aperture.console import app as console
    fake, c = paired
    monkeypatch.setattr(lucent, "_poke_soon", lambda: None)
    h = bearer(fake)
    m = c.get("/lucent/v1/manifest", headers=h).json()
    assert m["media"]["browse"] and "tags" in m["media"]["writes"] and "de" in m["media"]["langs"]
    names = [a["id"] for a in c.get("/lucent/v1/media/albums", headers=h).json()["albums"]]
    assert "berlin" in names and "berlin/mitte" in names
    page = c.get("/lucent/v1/media", params={"album": "berlin"}, headers=h).json()
    assert page["total"] >= 5 and {i["album"] for i in page["items"]} <= {"berlin", "berlin/mitte"}
    assert c.get("/lucent/v1/media", headers=h).status_code == 400
    img = db.conn().execute("SELECT id, rel_path FROM images WHERE filename = 'gate.jpg'").fetchone()
    before = console.lib.read_tags(img["rel_path"])
    try:
        d = c.get(f"/lucent/v1/media/{img['id']}", headers=h).json()
        assert d["title"] == "gate.jpg" and {"label": "Album", "value": "berlin"} in d["facts"]
        assert c.put(f"/lucent/v1/media/{img['id']}/tags", json={"tags": ["x"]}).status_code == 401
        r = c.put(f"/lucent/v1/media/{img['id']}/tags", json={"tags": before + ["NB-LEN-26-0042-5"],
                  "by": {"email": "lucya@example.org"}}, headers=h)
        assert r.status_code == 200 and "NB-LEN-26-0042-5" in r.json()["tags"]
        ev = c.get("/lucent/v1/events", headers=h).json()["events"]
        assert any(e["type"] == "media.tag_added" and e["subject"] == "NB-LEN-26-0042-5" for e in ev)
        prev = c.get(f"/lucent/v1/media/{img['id']}/preview", headers=h)
        assert prev.status_code == 200 and prev.headers["content-type"].startswith("image/")
        q = c.get("/lucent/v1/media", params={"q": "gate"}, headers=h).json()
        assert str(img["id"]) in [i["id"] for i in q["items"]]
    finally:
        console.lib.write_tags(img["rel_path"], before)


def test_lucent_manages_tags_albums_and_links(paired, monkeypatch):
    from aperture import db
    from aperture.console import app as console
    fake, c = paired
    monkeypatch.setattr(lucent, "_poke_soon", lambda: None)
    h = bearer(fake)
    by = {"email": "lucya@example.org"}
    rows = db.conn().execute("SELECT id, rel_path FROM images WHERE album = 'berlin' ORDER BY id LIMIT 2").fetchall()
    before = {r["rel_path"]: console.lib.read_tags(r["rel_path"]) for r in rows}
    desc_before = console.lib.read_desc("berlin", "de")
    try:
        r = c.post("/lucent/v1/media/tags/bulk", json={"ids": [r["id"] for r in rows], "add": ["Probe-X"], "by": by}, headers=h)
        assert r.status_code == 200 and r.json()["changed"] == 2
        names = {t["name"]: t["count"] for t in c.get("/lucent/v1/media/tags", headers=h).json()["tags"]}
        assert names["Probe-X"] == 2
        assert c.post("/lucent/v1/media/tags/rename", json={"from": "Probe-X", "to": "Probe-Y", "by": by},
                      headers=h).json()["changed"] == 2
        assert all("Probe-Y" in console.lib.read_tags(r["rel_path"]) for r in rows)
        assert c.post("/lucent/v1/media/tags/delete", json={"tag": "Probe-Y", "by": by}, headers=h).json()["changed"] == 2
        changes = c.get("/lucent/v1/media/changes", headers=h).json()["changes"]
        assert changes[0]["by"] == "lucent:lucya@example.org"
        # an album's description and the links to it
        a = c.get("/lucent/v1/media/album", params={"album": "berlin"}, headers=h).json()
        assert set(a["descriptions"]) >= {"de", "en"}
        r = c.put("/lucent/v1/media/album/description", json={"album": "berlin", "lang": "de", "text": "Probe", "by": by}, headers=h)
        assert r.status_code == 200 and r.json()["text"].strip() == "Probe"
        r = c.put("/lucent/v1/media/links", json={"slug": "probe-berlin", "target": "berlin", "by": by}, headers=h)
        assert r.status_code == 200 and any(l["slug"] == "probe-berlin" for l in r.json()["links"])
        a = c.get("/lucent/v1/media/album", params={"album": "berlin"}, headers=h).json()
        assert [l["slug"] for l in a["links"]] == ["probe-berlin"]
        assert c.delete("/lucent/v1/media/links", params={"slug": "probe-berlin"}, headers=h).status_code == 200
        assert c.get("/lucent/v1/media/tags").status_code == 401
    finally:
        for rel, tags in before.items():
            console.lib.write_tags(rel, tags)
        console.lib.write_desc("berlin", "de", desc_before)


def test_joined_from_inside_the_network_talks_to_lucent_there(indexed, monkeypatch):
    """Joined at Lucent's inside address (http://lucent:8060 on the `lucya`
    network): the browser still goes to the issuer, but the token exchange
    goes to the address the join used, which the browser may never reach."""
    fake = FakeLucent()
    monkeypatch.setattr(lucent, "_post", fake)
    security.set_password(PASSWORD)
    security.reset()
    lucent._pending.clear()
    lucent.join("http://lucent:8060/", "ABCD-EFGH-JKLM", ui_url="http://testserver")
    try:
        p = lucent.pairing()
        assert p["issuer"] == ISSUER and lucent.backchannel(p) == "http://lucent:8060"
        c = TestClient(console_app)
        q = _start(c)                      # the browser: to the issuer
        fake.claims = {"nonce": q["nonce"]}
        c.get("/auth/lucent/callback", params={"code": "abc", "state": q["state"], "iss": ISSUER})
        assert fake.sent[-1][0] == "http://lucent:8060/oidc/token"
        assert c.get("/api/session").json()["signed_in"]
        # a pairing from before the join address was kept: the issuer is both
        assert lucent.backchannel({"issuer": ISSUER + "/"}) == ISSUER
    finally:
        lucent.leave()
        security.clear_password()
        security.reset()


def test_lucent_ends_the_sessions_it_opened(paired):
    """AUDIT M11: switched off in Lucent, signed out here."""
    from types import SimpleNamespace

    from aperture.console import security
    fake, c = paired
    q = _start(c)
    fake.claims = {"nonce": q["nonce"], "sub": "7"}
    c.get("/auth/lucent/callback", params={"code": "abc", "state": q["state"], "iss": ISSUER})
    assert c.get("/api/meta").status_code == 200
    req = SimpleNamespace(client=None)
    other, _ = security.login_external(req, via="lucent", who="x@example.org", sub="77")
    nameless, _ = security.login_external(req, via="lucent", who="y@example.org")
    own, sess = security.login_external(req, via="password", who="", sub="7")
    url, h = "/lucent/v1/sessions/end", {"Authorization": f"Bearer {fake.connector_secret}"}
    assert c.post(url, json={"sub": "7"}, headers={"Authorization": "Bearer no"}).status_code == 401
    for bad in ({}, {"sub": ""}, {"sub": 7}, ["7"]):
        assert c.post(url, json=bad, headers=h).status_code == 422
    assert c.get("/api/meta").status_code == 200
    assert c.post(url, json={"sub": "7"}, headers=h).json() == {"ended": 1}
    assert c.get("/api/meta").status_code == 401
    assert {other, nameless, own} <= set(security._sessions)
    assert c.post(url, json={"sub": "7"}, headers=h).json() == {"ended": 0}


def test_begun_sign_ins_do_not_fill_the_memory(paired, monkeypatch):
    """AUDIT N5: nobody has to be signed in to begin one."""
    _, c = paired
    monkeypatch.setattr(lucent, "PENDING_MAX", 5)
    lucent._pending.clear()
    for _ in range(12):
        c.cookies.clear()
        assert c.get("/auth/lucent", follow_redirects=False).status_code == 303
    assert len(lucent._pending) == 5
    newest = list(lucent._pending)[-1]
    c.get("/auth/lucent", follow_redirects=False)
    assert len(lucent._pending) == 5 and newest in lucent._pending           # the oldest go first
    lucent._pending.clear()
