# Verification — bond-quantum_of_solace

Run from a clean checkout with uv:

```bash
uv sync --extra dev
uv run ruff check src/ scripts/ tests/
uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run python scripts/00_preflight.py
```

| Surface | Verified by |
| --- | --- |
| Tests | `uv run pytest tests/ --cov=src --cov-fail-under=90` (zero-mock domain suite) |
| Lint/format/types | Ruff check/format and mypy via `.github/workflows/ci.yml` |
| Manuscript | `docs/manuscript/config.yaml` files list (overview, references), all placeholder-free |
| Versioning | `0.1.0` across `pyproject.toml`, `quantum_of_solace.__version__`, `CITATION.cff`, `CHANGELOG.md` |

## Expected results

All commands exit 0 and `check_compliance.py --root .` reports all required checks passed.
