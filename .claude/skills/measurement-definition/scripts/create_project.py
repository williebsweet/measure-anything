"""Create a new measurement project in .measure/projects/.

Reads JSON from stdin with the clarified decision, measurand, threshold,
and cost of being wrong. Writes definition.json, status.json, and updates
index.json. Outputs JSON to stdout with the created project metadata.
"""

from __future__ import annotations

import sys
from pathlib import Path

from pydantic import BaseModel

# Add _lib to path for shared utilities
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _lib.script_runner import run_script, utc_now_iso
from _lib.state import advance_state, create_initial_status
from _lib.storage import (
    ensure_measure_dir,
    generate_slug,
    load_index,
    project_exists,
    save_index,
    save_project_file,
)

# ---------------------------------------------------------------------------
# Input model
# ---------------------------------------------------------------------------


class ProjectInput(BaseModel):
    decision: str
    decision_context: str = ""
    stakeholders: list[str] = []
    measurand_label: str
    measurand_plain_language: str
    observable_consequences: list[str] = []
    unit_of_measure: str = ""
    current_assumption: str = ""
    threshold_description: str = ""
    threshold_value: float | None = None
    threshold_unit: str = ""
    cost_description: str = ""
    upside_value: float | None = None
    downside_value: float | None = None


# ---------------------------------------------------------------------------
# Output model
# ---------------------------------------------------------------------------


class ProjectOutput(BaseModel):
    slug: str
    name: str
    created_at: str
    definition_path: str
    status_path: str
    already_exists: bool = False


# ---------------------------------------------------------------------------
# Logic
# ---------------------------------------------------------------------------


def compute(inp: ProjectInput) -> ProjectOutput:
    ensure_measure_dir()

    slug = generate_slug(inp.decision)
    timestamp = utc_now_iso()

    # Check for collision
    if project_exists(slug):
        return ProjectOutput(
            slug=slug,
            name=inp.measurand_label,
            created_at="",
            definition_path=f".measure/projects/{slug}/definition.json",
            status_path=f".measure/projects/{slug}/status.json",
            already_exists=True,
        )

    # Build definition.json per DESIGN.md schema
    definition = {
        "version": 1,
        "timestamp": timestamp,
        "decision": inp.decision,
        "decision_context": inp.decision_context,
        "stakeholders": inp.stakeholders,
        "measurand": {
            "label": inp.measurand_label,
            "plain_language": inp.measurand_plain_language,
            "observable_consequences": inp.observable_consequences,
            "unit_of_measure": inp.unit_of_measure,
            "current_assumption": inp.current_assumption,
        },
        "decision_threshold": {
            "description": inp.threshold_description,
            "value": inp.threshold_value,
            "unit": inp.threshold_unit,
        },
        "cost_of_being_wrong": {
            "description": inp.cost_description,
            "upside_value": inp.upside_value,
            "downside_value": inp.downside_value,
        },
    }

    # Build status.json — start at "undefined", advance to "defined"
    status = create_initial_status()
    advance_state(status, "defined")

    # Write project files
    save_project_file(slug, "definition.json", definition)
    save_project_file(slug, "status.json", status)

    # Update index
    index = load_index()
    index["projects"].append(
        {
            "slug": slug,
            "name": inp.measurand_label,
            "decision": inp.decision,
            "created_at": timestamp,
            "updated_at": timestamp,
            "status": "defined",
        }
    )
    save_index(index)

    return ProjectOutput(
        slug=slug,
        name=inp.measurand_label,
        created_at=timestamp,
        definition_path=f".measure/projects/{slug}/definition.json",
        status_path=f".measure/projects/{slug}/status.json",
    )


if __name__ == "__main__":
    run_script(ProjectInput, compute)
