def test_document_roundtrip(alice):
    created = alice.post("/api/documents", json={"title": "Plan"}).json()

    alice.patch(f"/api/documents/{created['id']}", json={"content_html": "<p><strong>Hi</strong></p>", "base_version": created["version"]})
    reopened = alice.get(f"/api/documents/{created['id']}").json()

    assert reopened["title"] == "Plan"
    assert reopened["content_html"] == "<p><strong>Hi</strong></p>"
    assert reopened["is_owner"] is True


def test_rename(alice):
    doc = alice.post("/api/documents", json={"title": "Old"}).json()
    assert alice.patch(f"/api/documents/{doc['id']}", json={"title": "New"}).json()["title"] == "New"


def test_content_without_base_version_rejected(alice):
    doc = alice.post("/api/documents", json={"title": "t"}).json()
    assert alice.patch(f"/api/documents/{doc['id']}", json={"content_html": "<p>x</p>"}).status_code == 422


def test_empty_title_rejected(alice):
    assert alice.post("/api/documents", json={"title": ""}).status_code == 422


def test_missing_document_is_404(alice):
    assert alice.get("/api/documents/999").status_code == 404


def test_anonymous_is_401(make_client):
    assert make_client().get("/api/documents").status_code == 401


def test_tampered_cookie_is_401(make_client):
    c = make_client()
    c.cookies.set("session", "1.forged.signature")
    assert c.get("/api/me").status_code == 401


def test_other_users_document_is_invisible(make_client):
    alice, bob = make_client("alice"), make_client("bob")
    doc = alice.post("/api/documents", json={"title": "Private"}).json()

    assert bob.get(f"/api/documents/{doc['id']}").status_code == 404
    assert bob.patch(f"/api/documents/{doc['id']}", json={"title": "x"}).status_code == 404
    assert bob.delete(f"/api/documents/{doc['id']}").status_code == 404
    assert bob.get("/api/documents").json() == []


def test_unknown_api_path_is_404_not_spa(alice):
    assert alice.get("/api/does-not-exist").status_code == 404
