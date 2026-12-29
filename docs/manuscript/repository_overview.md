# QUANTUM — repository overview (resolved source summary)

`bond-quantum_of_solace` is the PROJECT BOND film package for *Quantum of
Solace* (2008), codename **QUANTUM**. It implements the film's structural
threat — control of water and desert logistics by a shadow cartel — as
deterministic mission software bound to the frozen `bond_api` mission protocol.

## Scope

Six pure domain modules model the water network and its leverage: desert
hydrology (sources, routes, evaporation loss, shortest routing, maximum flow),
dam/reservoir operation and withholding leverage, multi-resource commodity
concentration (HHI, concentration ratios, actor dominance), linear-demand water
scarcity pricing (elasticity, monopoly solution, deadweight loss), aqueduct
interdiction (criticality, greedy worst-case attacks, minimum cuts), and
cooperative power (exact Shapley values and Banzhaf–Coleman index).
`analysis.py` composes them canonically and `mission.py` returns the
`MissionOutcome` with supply, pricing, cut-vulnerability, power-index metrics,
provenance, and debrief.

## Verification

```bash
uv sync --extra dev
uv run ruff check src/ scripts/ tests/
uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run python scripts/run_mission.py full
```

The full hydrated manuscript stays under `docs/manuscript/`; this overview and
`99_references.md` are placeholder-free sections for the repository-standard
view. Version is 2026.12.29.
