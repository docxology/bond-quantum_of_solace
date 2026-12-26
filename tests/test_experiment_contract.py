"""Bind experiment_plan.yaml and domain_profile.yaml to live package code."""

from __future__ import annotations

import glob
import importlib
import tomllib
from pathlib import Path

import yaml

from quantum_of_solace import figures

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIGURE_FILES = {
    "figure_hydrology_delivery": "hydrology_settlement_delivery.png",
    "figure_cartel_leverage": "water_cartel_leverage.png",
    "figure_hhi_concentration": "cartel_hhi_concentration.png",
    "figure_pricing_curve": "water_pricing_curve.png",
    "figure_resilience_interdiction": "resilience_route_criticality.png",
    "figure_shapley_power": "cartel_shapley_power.png",
}


def test_experiment_plan_expected_figures_match_package_figures() -> None:
    plan = yaml.safe_load((PROJECT_ROOT / "experiment_plan.yaml").read_text(encoding="utf-8"))
    expected = plan["expected_figures"]
    assert expected == [f"output/figures/{FIGURE_FILES[name]}" for name in figures.ALL_FIGURES]
    assert "ablation" not in plan


def test_experiment_plan_secondary_metric_sources_are_callable() -> None:
    plan = yaml.safe_load((PROJECT_ROOT / "experiment_plan.yaml").read_text(encoding="utf-8"))
    metrics = plan["secondary_metrics"]
    assert metrics
    for metric in metrics:
        module_name, function_name = metric["source"].rsplit(".", 1)
        module = importlib.import_module(module_name)
        assert callable(getattr(module, function_name)), metric["source"]


def test_domain_profile_review_gate_matches_enforced_coverage_floor() -> None:
    profile = yaml.safe_load((PROJECT_ROOT / "domain_profile.yaml").read_text(encoding="utf-8"))
    pyproject = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    floor = pyproject["tool"]["coverage"]["report"]["fail_under"]
    assert profile["review_gates"]["coverage_min_percent"] == floor
    unresolved = [pattern for pattern in profile["artifact_expectations"] if not glob.glob(str(PROJECT_ROOT / pattern))]
    assert unresolved == []
