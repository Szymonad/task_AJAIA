from app.sanitize import clean_html


def test_formatting_survives():
    html = "<h2>Title</h2><p><strong>b</strong> <em>i</em> <u>u</u></p><ul><li>one</li></ul><ol><li>two</li></ol>"
    assert clean_html(html) == html


def test_scripts_and_handlers_removed():
    dirty = '<p onclick="steal()">hi<script>alert(1)</script><img src=x onerror="alert(1)"></p>'
    cleaned = clean_html(dirty)
    assert "script" not in cleaned
    assert "onerror" not in cleaned and "onclick" not in cleaned
    assert "<img" not in cleaned
    assert "hi" in cleaned


def test_javascript_links_removed():
    assert "javascript:" not in clean_html('<a href="javascript:alert(1)">x</a>')


def test_patch_endpoint_sanitizes(alice):
    doc = alice.post("/api/documents", json={"title": "t"}).json()
    saved = alice.patch(f"/api/documents/{doc['id']}", json={"content_html": "<p>ok<script>x</script></p>", "base_version": doc["version"]}).json()
    assert saved["content_html"] == "<p>ok</p>"
