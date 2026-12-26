# API index — QUANTUM (bond-quantum_of_solace)

The pure package `quantum_of_solace` implements six deterministic domain
modules composed by `analysis.py` and exposed through the `bond_api`
`MissionProvider` adapter in `mission.py`.

| Module | Surface |
| --- | --- |
| `hydrology.py` | Desert water network: sources, routes, evaporation loss, shortest routing, maximum flow. |
| `water_cartel.py` | Reservoir/dam operation and withholding leverage over downstream demand. |
| `cartel_graph.py` | Multi-resource commodity control: HHI, concentration ratios, actor dominance. |
| `pricing.py` | Linear-demand water scarcity pricing, point elasticity, monopoly solution and deadweight loss. |
| `resilience.py` | Aqueduct interdiction: criticality, greedy worst-case attacks, minimum cuts. |
| `shapley.py` | Exact Shapley values and Banzhaf–Coleman cooperative power index. |
| `analysis.py` | Canonical composition of the six modules. |
| `mission.py` | `MissionProvider` adapter returning `MissionOutcome` metrics, provenance, and debrief. |
| `manuscript_variables.py` | Hydrates manuscript tokens from computed outputs. |

See `docs/manuscript/02_methodology.md` for method details and
`docs/architecture.md` for architecture.
