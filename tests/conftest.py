from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).resolve().parent
LEGACY_DIR = TESTS_DIR / "legacy"


def pytest_addoption(parser):
    parser.addoption(
        "--run-legacy",
        action="store_true",
        default=False,
        help="Also collect archived tests under tests/legacy.",
    )


def pytest_ignore_collect(collection_path, config):
    # Archived features keep their tests under tests/legacy. A plain test run
    # skips them; include them explicitly by adding --run-legacy:
    #   python3 -m pytest -p no:cacheprovider --run-legacy
    #   python3 -m pytest tests/legacy -p no:cacheprovider --run-legacy
    if Path(collection_path).resolve() == LEGACY_DIR and not config.getoption(
        "--run-legacy"
    ):
        return True
    return None


@pytest.fixture
def project_root() -> Path:
    return Path(__file__).resolve().parents[1]
