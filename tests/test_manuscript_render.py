"""Validate source cross-references and the retained rendered manuscript receipt."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RECEIPT = PROJECT_ROOT / "docs" / "releases" / "v0.1.0" / "render-receipt.json"
MANUSCRIPT = PROJECT_ROOT / "docs" / "manuscript"


def _sections() -> list[Path]:
    return sorted(MANUSCRIPT.glob("[0-9][0-9]_*.md"))


def _source() -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in _sections())


def unresolved_refs(text: str) -> list[str]:
    """Return cross-references without a matching definition (negative-control friendly)."""
    refs = set(re.findall(r"@(?:fig|tbl|eq|sec):[A-Za-z0-9_-]+", text))
    defs = {"@" + item for item in re.findall(r"\{#((?:fig|tbl|eq|sec):[A-Za-z0-9_-]+)", text)}
    return sorted(f"{ref}" for ref in refs if ref not in defs)


def _bib_keys() -> set[str]:
    return set(
        re.findall(
            r"^@\w+\{([^,]+),",
            (MANUSCRIPT / "references.bib").read_text(encoding="utf-8"),
            re.MULTILINE,
        )
    )


def _cited_keys(text: str) -> set[str]:
    keys: set[str] = set()
    for citation in re.findall(r"\[@([^\]]+)\]", text):
        for part in citation.split(";"):
            key = part.strip().lstrip("@").split()[0]
            if not key.startswith(("fig:", "tbl:", "eq:", "sec:")):
                keys.add(key)
    return keys


def test_source_cross_references_resolve(monkeypatch) -> None:
    text = _source()
    assert unresolved_refs(text) == []
    # Negative control: an unknown figure reference must be detected.
    assert unresolved_refs(text + "\nSee @fig:not_a_real_figure.") == ["@fig:not_a_real_figure"]


def test_source_citations_and_six_figure_images_resolve() -> None:
    text = _source()
    missing_keys = _cited_keys(text) - _bib_keys()
    assert not missing_keys, f"citations missing from references.bib: {sorted(missing_keys)}"
    image_links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    assert len(image_links) == 6
    # Generated figures live under gitignored output/ and are built by the CI
    # regeneration step after pytest; bind each link to the generator contract.
    figure_source = (PROJECT_ROOT / "src" / "quantum_of_solace" / "figures.py").read_text(
        encoding="utf-8"
    )
    missing_images = []
    for link in image_links:
        resolved = (MANUSCRIPT / link).resolve()
        expected = (PROJECT_ROOT / "output" / "figures").resolve()
        if resolved.parent != expected or resolved.name not in figure_source:
            missing_images.append(str(resolved))
    assert not missing_images, f"unbound manuscript figures: {missing_images}"


def test_rendered_receipt_artifacts_match_and_have_no_unresolved_refs() -> None:
    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    for kind in ("pdf", "html"):
        artifact = receipt["artifacts"][kind]
        path = PROJECT_ROOT / artifact["path"]
        assert path.is_file(), path
        assert path.stat().st_size == artifact["bytes"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == artifact["sha256"]
    validation = receipt["validation"]
    assert validation["unresolved_qq_count"] == 0
    assert validation["figure_image_count"] == 6
    assert validation["figures_placed"] is True
    assert validation["citation_keys_resolve"] is True
    assert validation["bibliography_populated"] is True
    assert validation["cited_bib_keys_count"] == len(_cited_keys(_source()))

    pdf = PROJECT_ROOT / receipt["artifacts"]["pdf"]["path"]
    if shutil.which("pdftotext"):
        text = subprocess.run(
            ["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True
        ).stdout
        assert "??" not in text
        for index in range(1, 7):
            assert f"Figure {index}:" in text
        assert "References" in text
    if shutil.which("pdfimages"):
        listing = subprocess.run(
            ["pdfimages", "-list", str(pdf)], capture_output=True, text=True, check=True
        ).stdout
        image_rows = [line for line in listing.splitlines() if len(line.split()) > 2 and line.split()[2] == "image"]
        assert len(image_rows) == 6
