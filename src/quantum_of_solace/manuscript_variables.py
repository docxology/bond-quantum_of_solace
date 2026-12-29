"""Manuscript token hydration for the QUANTUM manuscript.

:func:`generate_variables` computes the ``{{TOKEN}}`` map that manuscript
sections reference. Configuration values (identity, keywords, date) come from
``docs/manuscript/config.yaml``; result-derived tokens come from the real
:func:`quantum_of_solace.analysis.run_quantum_assessment` — never hand-authored
prose numbers. The default ``now`` is taken from the config date so hydration
is deterministic.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, cast

import yaml

from quantum_of_solace import __version__
from quantum_of_solace.analysis import run_quantum_assessment
from quantum_of_solace.mission import MISSION_SEED, QUANTUM_CODENAME

__all__ = ["hydrate_sections", "load_mission_config", "generate_variables"]

#: Default location of the manuscript config, relative to the package root.
DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / "docs/manuscript" / "config.yaml"
#: Directory holding the maintained, unhydrated manuscript sections.
DEFAULT_SECTIONS_DIR = Path(__file__).resolve().parents[2] / "docs" / "manuscript"
#: Directory where the token-resolved section copies are written for rendering.
DEFAULT_RENDER_DIR = Path(__file__).resolve().parents[2] / "output" / "manuscript"
#: Render sidecars copied next to the hydrated sections.
_RENDER_SIDECARS = ("config.yaml", "references.bib", "preamble.md")
_TOKEN_PATTERN = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def load_mission_config(config_path: Path | None = None) -> dict[str, Any]:
    """Load ``docs/manuscript/config.yaml`` as a plain mapping."""
    path = Path(config_path) if config_path is not None else DEFAULT_CONFIG_PATH
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    if not isinstance(raw, dict):
        raise ValueError(f"manuscript config at {path} must be a YAML mapping")
    return raw


def _fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


def generate_variables(
    config_path: Path | None = None,
    assessment: dict[str, Any] | None = None,
    now: str | None = None,
) -> dict[str, str]:
    """Compute the full ``{{TOKEN}}`` → value map for the QUANTUM manuscript.

    Args:
        config_path: Override for the manuscript config location.
        assessment: Override for the computed assessment (defaults to a fresh
            :func:`run_quantum_assessment`).
        now: Override for the generation timestamp (defaults to the config's
            ``paper.date`` for determinism).

    Returns:
        A mapping of token name to its string value.
    """
    config = load_mission_config(config_path)
    paper = cast("dict[str, Any]", config.get("paper", {}))
    keywords = cast("list[Any]", config.get("keywords", []))
    date_stamp = now if now is not None else cast("str", paper.get("date", "2026"))

    metrics = assessment if assessment is not None else run_quantum_assessment()
    hydrology = cast("dict[str, Any]", metrics["hydrology"])
    water = cast("dict[str, Any]", metrics["water_cartel"])
    cartel = cast("dict[str, Any]", metrics["cartel_graph"])
    pricing = cast("dict[str, Any]", metrics["pricing"])
    resilience = cast("dict[str, Any]", metrics["resilience"])
    shapley = cast("dict[str, Any]", metrics["shapley"])
    delivery = cast("dict[str, float]", hydrology["settlement_delivery"])
    hhi = cast("dict[str, float]", cartel["hhi_by_commodity"])
    shapley_values = cast("dict[str, float]", shapley["shapley"])
    banzhaf_values = cast("dict[str, float]", shapley["banzhaf"])
    shapley_weights = cast("dict[str, float]", shapley["weights"])

    return {
        "BOND_IDENTITY": cast("str", paper.get("title", "Quantum of Solace")),
        "BOND_CODENAME": QUANTUM_CODENAME,
        "BOND_VERSION": cast("str", paper.get("version", __version__)),
        "BOND_SUBTITLE": cast("str", paper.get("subtitle", "")),
        "CONFIG_KEYWORDS": ", ".join(str(k) for k in keywords),
        "CONFIG_DATE": date_stamp,
        "PYTHON_VERSION": _python_version(),
        "GENERATION_TIMESTAMP": date_stamp,
        "MISSION_SEED": str(MISSION_SEED),
        "HYDRO_TOTAL_SUPPLY": _fmt(cast("float", hydrology["total_supply"]), 1),
        "HYDRO_NODE_COUNT": str(hydrology["node_count"]),
        "HYDRO_ROUTE_COUNT": str(hydrology["route_count"]),
        "HYDRO_AQUIFER_COUNT": str(hydrology["aquifer_count"]),
        "HYDRO_SETTLEMENT_COUNT": str(hydrology["settlement_count"]),
        "HYDRO_SETTLEMENTS": ", ".join(cast("list[str]", hydrology["settlements"])),
        "HYDRO_NETWORK_DELIVERY": _fmt(cast("float", hydrology["network_delivery"]), 1),
        "RESULT_BORDER_DELIVERY": _fmt(delivery["border_town"], 1),
        "RESULT_VALLEY_DELIVERY": _fmt(delivery["valley_compact"], 1),
        "RESULT_AGG_LEVERAGE": _fmt(cast("float", water["aggregate_leverage"]), 3),
        "RESULT_AGG_LEVERAGE_PCT": _fmt(cast("float", water["aggregate_leverage"]) * 100.0, 1),
        "CARTEL_RESTRICTION_PCT": _fmt(cast("float", water["restriction_frac"]) * 100.0, 0),
        "CARTEL_PERIODS": str(water["periods"]),
        "CARTEL_DAM_COUNT": str(water["dam_count"]),
        "CARTEL_CONTROLLED_DAMS": str(water["controlled_dam_count"]),
        "CARTEL_OWNERSHIP_PCT": _fmt(cast("float", water["ownership_share"]) * 100.0, 1),
        "CARTEL_LEVERAGE_OWNERSHIP_RATIO": _fmt(cast("float", water["leverage_to_ownership"]), 2),
        "CARTEL_HORIZON_DEMAND": _fmt(cast("float", water["horizon_demand"]), 1),
        "CARTEL_WITHHELD_VOLUME": _fmt(cast("float", water["withheld_volume"]), 1),
        "RESULT_AGG_HHI": _fmt(cast("float", cartel["aggregate_hhi"]), 1),
        "RESULT_AGG_HHI_BAND": cast("str", cartel["aggregate_band"]),
        "RESULT_WATER_HHI": _fmt(hhi["water"], 1),
        "RESULT_LITHIUM_HHI": _fmt(hhi["lithium"], 1),
        "HHI_HIGH_THRESHOLD": _fmt(cast("float", cartel["hhi_high_threshold"]), 0),
        "HHI_MODERATE_THRESHOLD": _fmt(cast("float", cartel["hhi_moderate_threshold"]), 0),
        "CARTEL_COMMODITIES": ", ".join(cast("list[str]", cartel["commodities"])),
        "CARTEL_ACTORS": ", ".join(cast("list[str]", cartel["actors"])),
        "CARTEL_ACTOR_COUNT": str(cartel["actor_count"]),
        "PRICE_SUPPLY_BASELINE": _fmt(cast("float", pricing["supply_baseline"]), 1),
        "PRICE_SUPPLY_RESTRICTED": _fmt(cast("float", pricing["supply_restricted"]), 1),
        "PRICE_BASELINE": _fmt(cast("float", pricing["baseline_price"]), 1),
        "PRICE_RESTRICTED": _fmt(cast("float", pricing["restricted_price"]), 1),
        "PRICE_RISE": _fmt(cast("float", pricing["price_rise_frac"]) * 100.0, 1),
        "PRICE_SCARCITY_RENT": _fmt(cast("float", pricing["scarcity_rent"]), 1),
        "PRICE_REVENUE_BASELINE": _fmt(cast("float", pricing["revenue_baseline"]), 1),
        "PRICE_REVENUE_RESTRICTED": _fmt(cast("float", pricing["revenue_restricted"]), 1),
        "PRICE_REVENUE_MAX_Q": _fmt(cast("float", pricing["revenue_max_quantity"]), 1),
        "PRICE_ELASTICITY": _fmt(cast("float", pricing["elasticity"]), 3),
        "PRICE_DEMAND_A": _fmt(cast("float", pricing["a"]), 0),
        "PRICE_DEMAND_B": _fmt(cast("float", pricing["b"]), 2),
        "PRICE_MARGINAL_COST": _fmt(cast("float", pricing["marginal_cost"]), 0),
        "PRICE_MONOPOLY": _fmt(cast("float", pricing["monopoly_price"]), 1),
        "PRICE_MONOPOLY_Q": _fmt(cast("float", pricing["monopoly_quantity"]), 1),
        "PRICE_DWL": _fmt(cast("float", pricing["deadweight_loss"]), 1),
        "RESIL_BASELINE": _fmt(cast("float", resilience["baseline_delivery"]), 1),
        "RESIL_CRITICAL_ROUTE": cast("str", resilience["critical_route"]),
        "RESIL_CRITICAL_LOSS": _fmt(cast("float", resilience["critical_loss"]), 1),
        "RESIL_CRITICAL_FRAC": _fmt(cast("float", resilience["critical_loss_frac"]) * 100.0, 1),
        "RESIL_INDEX": _fmt(cast("float", resilience["resilience_index"]), 3),
        "RESIL_WORST_RETENTION": _fmt(cast("float", resilience["worst_case_retention"]), 3),
        "RESIL_CRITICAL_COUNT": str(resilience["critical_route_count"]),
        "RESIL_REDUNDANT_COUNT": str(resilience["redundant_route_count"]),
        "RESIL_ROUTE_COUNT": str(resilience["route_count"]),
        "RESIL_SEQ_STEPS": str(resilience["interdiction_steps"]),
        "RESIL_SEQ_LOSS": _fmt(cast("float", resilience["sequence_cumulative_loss"]), 1),
        "RESIL_SEQ_LOSS_FRAC": _fmt(cast("float", resilience["sequence_loss_frac"]) * 100.0, 1),
        "RESIL_SEQ_DELIVERY_AFTER": _fmt(cast("float", resilience["sequence_delivery_after"]), 1),
        "SHAPLEY_TOP_ACTOR": cast("str", shapley["top_actor"]),
        "SHAPLEY_QUANTUM": _fmt(shapley_values["quantum"], 3),
        "SHAPLEY_RIVAL": _fmt(shapley_values["rival_syndicate"], 3),
        "SHAPLEY_STATE": _fmt(shapley_values["state_utility"], 3),
        "SHAPLEY_GAP": _fmt(cast("float", shapley["dominance_gap"]), 3),
        "SHAPLEY_TOTAL": _fmt(cast("float", shapley["grand_coalition_value"]), 1),
        "SHAPLEY_BANZHAF_QUANTUM": _fmt(banzhaf_values["quantum"], 3),
        "SHAPLEY_WEIGHTS": ", ".join(
            f"{commodity} {weight:g}" for commodity, weight in sorted(shapley_weights.items())
        ),
    }


def _python_version() -> str:
    import sys

    return f"{sys.version_info.major}.{sys.version_info.minor}"


def hydrate_sections(
    variables: dict[str, str] | None = None,
    sections_dir: Path | None = None,
    output_dir: Path | None = None,
) -> list[Path]:
    """Write token-substituted copies of the numbered manuscript sections.

    Every ``{{TOKEN}}`` in a numbered section is replaced with the value from
    :func:`generate_variables` (or ``variables`` when supplied). The render
    sidecars (``config.yaml``, ``references.bib``, ``preamble.md``) are copied
    alongside so ``output_dir`` renders standalone. Raises ``ValueError`` if a
    section references a token the generator does not produce.

    Args:
        variables: Override for the token map (defaults to a fresh
            :func:`generate_variables`).
        sections_dir: Directory holding the maintained sections.
        output_dir: Directory to write the hydrated copies into.

    Returns:
        The hydrated section paths that were written.
    """
    source = Path(sections_dir) if sections_dir is not None else DEFAULT_SECTIONS_DIR
    target = Path(output_dir) if output_dir is not None else DEFAULT_RENDER_DIR
    resolved = variables if variables is not None else generate_variables()
    target.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for section in sorted(source.glob("[0-9]*.md")):
        text = section.read_text(encoding="utf-8")
        missing = sorted(set(_TOKEN_PATTERN.findall(text)) - set(resolved))
        if missing:
            raise ValueError(f"{section.name} references ungenerated tokens: {missing}")
        hydrated = _TOKEN_PATTERN.sub(lambda match: resolved[match.group(1)], text)
        out_path = target / section.name
        out_path.write_text(hydrated, encoding="utf-8")
        written.append(out_path)
    for sidecar in _RENDER_SIDECARS:
        sidecar_path = source / sidecar
        if sidecar_path.exists():
            (target / sidecar).write_text(sidecar_path.read_text(encoding="utf-8"), encoding="utf-8")
    return written
