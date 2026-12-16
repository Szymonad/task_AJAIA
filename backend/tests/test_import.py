from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def upload(client, name: str, data: bytes):
    return client.post("/api/documents/import", files={"file": (name, data)})


def test_markdown_becomes_formatted_document(alice):
    res = upload(alice, "notes.md", b"# Title\n\n**bold** text\n\n- one\n- two\n")
    assert res.status_code == 201
    doc = res.json()
    assert doc["title"] == "notes"
    assert "<h1>Title</h1>" in doc["content_html"]
    assert "<strong>bold</strong>" in doc["content_html"]
    assert "<li>one</li>" in doc["content_html"]
    # it is a normal owned document afterwards
    assert alice.get(f"/api/documents/{doc['id']}").json()["is_owner"] is True


def test_txt_is_escaped_not_interpreted(alice):
    doc = upload(alice, "raw.txt", b"<script>alert(1)</script>\n\nsecond").json()
    assert "<script>" not in doc["content_html"]
    assert "&lt;script&gt;" in doc["content_html"]
    assert doc["content_html"].count("<p>") == 2


def test_docx_keeps_heading_and_bold(alice):
    doc = upload(alice, "plan.docx", (FIXTURES / "sample.docx").read_bytes()).json()
    assert "<h1>Quarterly plan</h1>" in doc["content_html"]
    assert "<strong>Important</strong>" in doc["content_html"]


def test_markdown_html_injection_is_sanitized(alice):
    doc = upload(alice, "x.md", b'<img src=x onerror=alert(1)>\n\nok').json()
    assert "onerror" not in doc["content_html"]


def test_rejects_unsupported_corrupt_empty_and_large(alice):
    assert upload(alice, "image.png", b"\x89PNG").status_code == 400
    assert upload(alice, "broken.docx", b"not a zip").status_code == 400
    assert upload(alice, "empty.txt", b"").status_code == 400
    assert upload(alice, "latin1.txt", "zażółć".encode("cp1250")).status_code == 400
    assert upload(alice, "big.txt", b"a" * (2 * 1024 * 1024 + 1)).status_code == 413


def test_import_requires_login(make_client):
    assert upload(make_client(), "a.txt", b"hi").status_code == 401


def test_docx_zip_bomb_rejected(alice):
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", b"A" * (25 * 1024 * 1024))
    assert len(buf.getvalue()) < 2 * 1024 * 1024  # small on the wire
    assert upload(alice, "bomb.docx", buf.getvalue()).status_code == 400


def test_oversized_body_rejected_before_handler(alice):
    res = alice.post("/api/documents/import", content=b"x" * (3 * 1024 * 1024),
                     headers={"content-type": "multipart/form-data; boundary=b"})
    assert res.status_code == 413


def test_import_longer_than_save_limit_rejected(alice):
    # Under the 2 MB upload cap, but the HTML would exceed what a later save accepts.
    data = b"word " * 300_000
    assert len(data) < 2 * 1024 * 1024
    assert upload(alice, "long.txt", data).status_code == 400
