"""Guards for repository documentation paths and package-maintenance drift."""

import glob
import re
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
STALE_MANUSCRIPT_REF = re.compile(r"(?<!docs/)manuscript/")


def _scanned_documents() -> list[Path]:
    paths = [
        PROJECT_ROOT / "domain_profile.yaml",
        PROJECT_ROOT / "docs" / "testing_philosophy.md",
    ]
    for root in (PROJECT_ROOT / "data", PROJECT_ROOT / "tests"):
        for path in sorted(root.rglob("*")):
            if path.is_file() and path.suffix in {".md", ".yaml", ".yml"}:
                paths.append(path)
    return paths


class TestDocumentationPaths:
    def test_scan_set_is_not_empty(self):
        documents = _scanned_documents()
        assert documents
        assert any(path.name == "PATTERNS.md" for path in documents)

    def test_no_pre_move_manuscript_references(self):
        offenders: dict[str, list[str]] = {}
        for path in _scanned_documents():
            hits = STALE_MANUSCRIPT_REF.findall(path.read_text(encoding="utf-8"))
            if hits:
                offenders[str(path.relative_to(PROJECT_ROOT))] = hits
        assert not offenders, f"stale pre-move manuscript/ references: {offenders}"

    def test_domain_profile_artifact_expectations_resolve(self):
        profile = yaml.safe_load((PROJECT_ROOT / "domain_profile.yaml").read_text(encoding="utf-8"))
        expectations = profile["artifact_expectations"]
        assert expectations
        unresolved = [pattern for pattern in expectations if not glob.glob(str(PROJECT_ROOT / pattern))]
        assert not unresolved, f"artifact_expectations do not resolve: {unresolved}"


class TestPackageMaintenanceDocs:
    def test_setup_doc_uses_the_pyproject_python_floor(self):
        setup = (PROJECT_ROOT / "docs" / "manuscript" / "05_experimental_setup.md").read_text(encoding="utf-8")
        assert "requires-python >= 3.10" not in setup
        assert "requires-python >= 3.11" in setup

    def test_readme_describes_vendored_bond_api(self):
        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        assert "standalone clone must provide" not in readme
        assert "vendor/bond-api" in readme

    def test_manuscript_status_is_not_pinned_to_a_commit_hash(self):
        status = (PROJECT_ROOT / "docs" / "manuscript" / "MANUSCRIPT_STATUS.md").read_text(encoding="utf-8")
        assert not re.search(r"\b[0-9a-f]{40}\b", status)
