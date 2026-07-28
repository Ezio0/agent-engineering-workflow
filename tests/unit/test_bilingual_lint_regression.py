import importlib.util
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "bilingual_lint.py"
SPEC = importlib.util.spec_from_file_location("bilingual_lint", SCRIPT)
bilingual_lint = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bilingual_lint)


def test_lint_detects_real_heading_mismatch(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.en.md").write_text("# Guide\n## One\n", encoding="utf-8")
    (docs / "guide.zh.md").write_text("# 指南\n## 一\n## 二\n", encoding="utf-8")
    errors, _ = bilingual_lint.lint(tmp_path)
    assert any("R2 [HEADING-MISMATCH]" in error for error in errors)


def test_lint_accepts_matching_pair(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.en.md").write_text("# Guide\n## One\n", encoding="utf-8")
    (docs / "guide.zh.md").write_text("# 指南\n## 一\n", encoding="utf-8")
    errors, _ = bilingual_lint.lint(tmp_path)
    assert not any("R2 [HEADING-MISMATCH]" in error for error in errors)
