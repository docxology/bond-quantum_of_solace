# Getting started

For the distribution version, checkout Python selection, dependency sources, and citation records, see package maintenance.

## Run the local checks

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract.
