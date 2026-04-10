"""State machine logic for measurement project status.json."""

from __future__ import annotations

from .script_runner import utc_now_iso

STATES = [
    "undefined",
    "defined",
    "decomposed",
    "estimated",
    "voi_computed",
    "measurement_designed",
    "measured",
    "updated",
]

# Each state maps to its valid forward transitions (excluding skips)
TRANSITIONS: dict[str, list[str]] = {
    "undefined": ["defined"],
    "defined": ["decomposed"],
    "decomposed": ["estimated"],
    "estimated": ["voi_computed"],
    "voi_computed": ["measurement_designed"],
    "measurement_designed": ["measured"],
    "measured": ["updated"],
    "updated": ["estimated"],  # Loop back
}


def create_initial_status() -> dict:
    """Create a new status.json structure with all steps incomplete."""
    steps = {}
    for state in STATES:
        if state == "undefined":
            continue
        steps[state] = {
            "completed": False,
            "timestamp": None,
            "skipped": False,
        }
    return {
        "current_state": "undefined",
        "steps": steps,
        "skipped_steps": [],
        "tier_overrides": {},
        "version": 1,
    }


def advance_state(status: dict, new_state: str) -> dict:
    """Mark a step as completed and advance current_state.

    For skip transitions (jumping ahead), use record_skip for each
    intermediate state first, then advance to the target.
    """
    current = status["current_state"]

    # Validate the new state exists
    if new_state not in STATES or new_state == "undefined":
        raise ValueError(f"Invalid target state: {new_state}")

    # Allow normal transitions and skip transitions (any forward move)
    current_idx = STATES.index(current)
    new_idx = STATES.index(new_state)

    # Special case: "updated" -> "estimated" loop-back
    if not (current == "updated" and new_state == "estimated") and new_idx <= current_idx:
        raise ValueError(f"Cannot transition from {current} to {new_state} (not a forward move)")

    status["steps"][new_state]["completed"] = True
    status["steps"][new_state]["timestamp"] = utc_now_iso()
    status["current_state"] = new_state
    return status


def record_skip(status: dict, skipped_state: str) -> dict:
    """Mark a state as skipped."""
    if skipped_state not in status["steps"]:
        raise ValueError(f"Invalid state to skip: {skipped_state}")

    status["steps"][skipped_state]["skipped"] = True
    if skipped_state not in status["skipped_steps"]:
        status["skipped_steps"].append(skipped_state)
    return status


def get_current_state(status: dict) -> str:
    """Return the current state."""
    return status["current_state"]


def get_completed_steps(status: dict) -> list[str]:
    """Return list of completed step names."""
    return [name for name, step in status["steps"].items() if step["completed"]]
