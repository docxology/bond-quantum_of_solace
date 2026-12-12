# Manuscript Status

- **Project:** bond-quantum_of_solace
- **Manuscript title:** Quantum of Solace: QUANTUM — Special-Agent Mission Software
- **Location:** `docs/manuscript/` (canonical source). `output/manuscript/` holds token-resolved copies produced by `scripts/z_generate_manuscript_variables.py`; it is generated, never edited by hand.
- **Type:** Maintained film-package manuscript (9 section files: `00_abstract.md` … `07_scope_and_related_work.md`, `99_references.md`), plus `config.yaml`, `preamble.md`, `references.bib`, `layer_contract.yaml` and the `AGENTS.md` / `SYNTAX.md` sidecars.
- **Status file purpose:** Tracks publication-readiness of the content in this directory. The numbered sections are the maintained source; every metric in them is a `{{TOKEN}}` hydrated from `config.yaml` plus the live assessment via `src/quantum_of_solace/manuscript_variables.py`, so no result is hand-authored.
- **Current revision:** `HEAD 1e5d3b73312e8c991e7ef4adc814bf290dde04c4` (`git rev-parse HEAD` when this file was written).
- **Publication decision / evidence boundary:** `config.yaml` records the journal label `BOND Mission Software Series` (2026) and states that DOI metadata is intentionally omitted until a DOI is minted. No DOI is claimed here.
