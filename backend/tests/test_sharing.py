import pytest


@pytest.fixture
def shared_doc(make_client):
    alice, bob, carol = make_client("alice"), make_client("bob"), make_client("carol")
    doc = alice.post("/api/documents", json={"title": "Roadmap"}).json()
    assert alice.post(f"/api/documents/{doc['id']}/shares", json={"username": "bob"}).status_code == 200
    return doc["id"], alice, bob, carol


def test_shared_user_can_read_and_edit(shared_doc):
    doc_id, alice, bob, _ = shared_doc

    assert bob.patch(f"/api/documents/{doc_id}", json={"content_html": "<p>bob was here</p>", "base_version": 1}).status_code == 200
    assert alice.get(f"/api/documents/{doc_id}").json()["content_html"] == "<p>bob was here</p>"


def test_owned_and_shared_are_distinguished(shared_doc):
    doc_id, alice, bob, _ = shared_doc

    [bobs_view] = bob.get("/api/documents").json()
    assert bobs_view["id"] == doc_id
    assert bobs_view["is_owner"] is False
    assert bobs_view["owner"]["username"] == "alice"
    assert alice.get("/api/documents").json()[0]["is_owner"] is True


def test_shared_user_cannot_delete_or_reshare(shared_doc):
    doc_id, _, bob, _ = shared_doc

    assert bob.delete(f"/api/documents/{doc_id}").status_code == 403
    assert bob.post(f"/api/documents/{doc_id}/shares", json={"username": "carol"}).status_code == 403
    assert bob.get(f"/api/documents/{doc_id}/shares").status_code == 403


def test_unshared_user_still_has_no_access(shared_doc):
    doc_id, _, _, carol = shared_doc
    assert carol.get(f"/api/documents/{doc_id}").status_code == 404


def test_revoke_removes_access(shared_doc):
    doc_id, alice, bob, _ = shared_doc
    bob_id = bob.get("/api/me").json()["id"]

    assert alice.delete(f"/api/documents/{doc_id}/shares/{bob_id}").json() == []
    assert bob.get(f"/api/documents/{doc_id}").status_code == 404


def test_share_validation(shared_doc):
    doc_id, alice, _, _ = shared_doc
    assert alice.post(f"/api/documents/{doc_id}/shares", json={"username": "nobody"}).status_code == 400
    assert alice.post(f"/api/documents/{doc_id}/shares", json={"username": "alice"}).status_code == 400
    # granting twice is idempotent
    assert len(alice.post(f"/api/documents/{doc_id}/shares", json={"username": "bob"}).json()) == 1


def test_deleting_document_removes_shares(shared_doc):
    doc_id, alice, bob, _ = shared_doc
    assert alice.delete(f"/api/documents/{doc_id}").status_code == 204
    assert bob.get("/api/documents").json() == []


def test_concurrent_edit_is_rejected_not_lost(shared_doc):
    doc_id, alice, bob, _ = shared_doc
    v = alice.get(f"/api/documents/{doc_id}").json()["version"]

    assert alice.patch(f"/api/documents/{doc_id}", json={"content_html": "<p>alice</p>", "base_version": v}).status_code == 200
    stale = bob.patch(f"/api/documents/{doc_id}", json={"content_html": "<p>bob</p>", "base_version": v})

    assert stale.status_code == 409
    assert alice.get(f"/api/documents/{doc_id}").json()["content_html"] == "<p>alice</p>"


def test_rename_does_not_bump_version(shared_doc):
    doc_id, alice, bob, _ = shared_doc
    v = alice.get(f"/api/documents/{doc_id}").json()["version"]
    alice.patch(f"/api/documents/{doc_id}", json={"title": "Renamed"})
    assert bob.patch(f"/api/documents/{doc_id}", json={"content_html": "<p>ok</p>", "base_version": v}).status_code == 200
