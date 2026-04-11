"""Save a priors snapshot for a measurement project.

Reads JSON from stdin with the project slug, estimates (one per leaf node),
tier, and optional calibration session ID. Validates distribution parameters,
appends a new versioned snapshot to priors.json, advances status to
"estimated", updates index.json.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, Field

# Add _lib to path for shared utilities
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _lib.script_runner import run_script, utc_now_iso
from _lib.state import advance_state
from _lib.storage import (
    load_index,
    load_project_file,
    project_exists,
    save_index,
    save_project_file,
)

# ---------------------------------------------------------------------------
# Distribution models (discriminated union)
# ---------------------------------------------------------------------------


class UniformDist(BaseModel):
    type: Literal["uniform"]
    low: float
    high: float
    unit: str = ""


class PertDist(BaseModel):
    type: Literal["pert"]
    low: float
    most_likely: float
    high: float
    unit: str = ""


class NormalDist(BaseModel):
    type: Literal["normal"]
    mean: float
    std: float
    unit: str = ""


Distribution = Annotated[
    UniformDist | PertDist | NormalDist,
    Field(discriminator="type"),
]


# ---------------------------------------------------------------------------
# Input models
# ---------------------------------------------------------------------------


class Estimate(BaseModel):
    node_id: str
    label: str
    distribution: Distribution
    input_mode: Literal["rough", "estimated", "calibrated"]
    reasoning: str = ""


class PriorsInput(BaseModel):
    slug: str
    estimates: list[Estimate]
    tier: Literal["rough", "estimated", "calibrated"]
    calibration_session_id: str | None = None


# ---------------------------------------------------------------------------
# Output model
# ---------------------------------------------------------------------------


class PriorsOutput(BaseModel):
    slug: str
    version: int
    snapshot_count: int
    estimate_count: int
    tier: str
    priors_path: str


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def validate_distribution(est: Estimate) -> None:
    """Validate distribution parameters and consistency with input_mode."""
    dist = est.distribution

    nid = est.node_id

    if isinstance(dist, UniformDist):
        if dist.low >= dist.high:
            raise ValueError(f"Node '{nid}': uniform low ({dist.low}) must be < high ({dist.high})")
        if est.input_mode != "rough":
            raise ValueError(
                f"Node '{nid}': uniform distribution should use input_mode='rough', "
                f"got '{est.input_mode}'"
            )

    elif isinstance(dist, PertDist):
        if dist.low >= dist.high:
            raise ValueError(f"Node '{nid}': PERT low ({dist.low}) must be < high ({dist.high})")
        if not (dist.low <= dist.most_likely <= dist.high):
            raise ValueError(
                f"Node '{nid}': PERT most_likely ({dist.most_likely}) must be within [low, high]"
            )
        if est.input_mode == "rough":
            raise ValueError(f"Node '{nid}': PERT distribution should not use input_mode='rough'")

    elif isinstance(dist, NormalDist):
        if dist.std <= 0:
            raise ValueError(f"Node '{nid}': normal std ({dist.std}) must be > 0")
        if est.input_mode != "calibrated":
            raise ValueError(
                f"Node '{nid}': normal distribution should use input_mode='calibrated'"
            )


def validate_node_ids(slug: str, estimates: list[Estimate]) -> None:
    """If a decomposition exists, verify all estimate node_ids are valid leaves."""
    try:
        decomp = load_project_file(slug, "decomposition.json")
    except Exception:
        return  # No decomposition is OK — tier 1 fallback

    if not decomp:
        return

    # Collect all leaf node IDs from the tree
    def collect_leaf_ids(node: dict) -> list[str]:
        if not node.get("children"):
            return [node["id"]]
        ids = []
        for child in node["children"]:
            ids.extend(collect_leaf_ids(child))
        return ids

    leaf_ids = set(collect_leaf_ids(decomp["tree"]))
    estimate_ids = {e.node_id for e in estimates}

    unknown = estimate_ids - leaf_ids
    if unknown:
        raise ValueError(
            f"Estimates reference unknown leaf node IDs: {sorted(unknown)}. "
            f"Valid leaves: {sorted(leaf_ids)}"
        )


# ---------------------------------------------------------------------------
# Logic
# ---------------------------------------------------------------------------


def compute(inp: PriorsInput) -> PriorsOutput:
    if not project_exists(inp.slug):
        raise ValueError(f"Project '{inp.slug}' does not exist. Run measurement-definition first.")

    # Validate each estimate
    for est in inp.estimates:
        validate_distribution(est)

    # Validate node IDs match decomposition (if decomposition exists)
    validate_node_ids(inp.slug, inp.estimates)

    # Load existing priors (if any) and compute version
    existing = load_project_file(inp.slug, "priors.json") or {"snapshots": []}
    snapshots = existing.get("snapshots", [])
    version = len(snapshots) + 1

    # Build new snapshot
    timestamp = utc_now_iso()
    snapshot = {
        "version": version,
        "timestamp": timestamp,
        "calibration_session_id": inp.calibration_session_id,
        "tier": inp.tier,
        "estimates": [
            {
                "node_id": e.node_id,
                "label": e.label,
                "distribution": e.distribution.model_dump(mode="json"),
                "input_mode": e.input_mode,
                "reasoning": e.reasoning,
            }
            for e in inp.estimates
        ],
    }
    snapshots.append(snapshot)
    priors = {"snapshots": snapshots}

    # Write priors.json
    save_project_file(inp.slug, "priors.json", priors)

    # Advance state — only if not already estimated
    status = load_project_file(inp.slug, "status.json")
    if status.get("current_state") != "estimated" and not status.get("steps", {}).get(
        "estimated", {}
    ).get("completed"):
        advance_state(status, "estimated")
        save_project_file(inp.slug, "status.json", status)

    # Update index
    index = load_index()
    for entry in index["projects"]:
        if entry["slug"] == inp.slug:
            entry["status"] = "estimated"
            entry["updated_at"] = timestamp
            break
    save_index(index)

    return PriorsOutput(
        slug=inp.slug,
        version=version,
        snapshot_count=len(snapshots),
        estimate_count=len(inp.estimates),
        tier=inp.tier,
        priors_path=f".measure/projects/{inp.slug}/priors.json",
    )


if __name__ == "__main__":
    run_script(PriorsInput, compute)
