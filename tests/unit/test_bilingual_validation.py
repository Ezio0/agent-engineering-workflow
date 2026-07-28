from core.bilingual_validation import validate_pair


def test_ordered_heading_pair_passes(tmp_path):
    en = tmp_path / "guide.en.md"
    zh = tmp_path / "guide.zh.md"
    en.write_text("# Guide\n## One\n### Detail\n## Two\n", encoding="utf-8")
    zh.write_text("# 指南\n## 一\n### 细节\n## 二\n", encoding="utf-8")
    assert validate_pair(en, zh) == []


def test_reordered_heading_levels_fail(tmp_path):
    en = tmp_path / "guide.en.md"
    zh = tmp_path / "guide.zh.md"
    en.write_text("# Guide\n## One\n### Detail\n## Two\n", encoding="utf-8")
    zh.write_text("# 指南\n## 一\n## 二\n### 细节\n", encoding="utf-8")
    results = validate_pair(en, zh)
    assert results
    assert results[0].check_id == "bilingual.heading-structure"
