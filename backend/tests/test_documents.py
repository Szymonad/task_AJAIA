def test_document_roundtrip(client):
    created = client.post("/api/documents", json={"title": "Plan"}).json()

    client.patch(f"/api/documents/{created['id']}", json={"content_html": "<p><strong>Hi</strong></p>"})
    reopened = client.get(f"/api/documents/{created['id']}").json()

    assert reopened["title"] == "Plan"
    assert reopened["content_html"] == "<p><strong>Hi</strong></p>"


def test_empty_title_rejected(client):
    assert client.post("/api/documents", json={"title": ""}).status_code == 422


def test_missing_document_is_404(client):
    assert client.get("/api/documents/999").status_code == 404
