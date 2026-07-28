from core.content_neutrality import scan_content


def test_neutrality_scanner_detects_configured_pattern(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text("private actor token\n", encoding="utf-8")
    findings = scan_content(
        tmp_path,
        ["docs"],
        [],
        {"private-actor": r"private actor"},
    )
    assert len(findings) == 1
    assert findings[0].rule_id == "private-actor"


def test_neutrality_scanner_honors_excluded_archive(tmp_path):
    archive = tmp_path / "skills" / "archive"
    archive.mkdir(parents=True)
    (archive / "history.md").write_text("private actor token\n", encoding="utf-8")
    findings = scan_content(
        tmp_path,
        ["skills"],
        ["skills/archive"],
        {"private-actor": r"private actor"},
    )
    assert findings == []
