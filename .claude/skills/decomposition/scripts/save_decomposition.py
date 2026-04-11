"""Save a decomposition tree for a measurement project.

Reads JSON from stdin with the project slug and tree structure. Validates
node IDs and dependencies, computes depth and leaf count, writes
decomposition.json, advances status to "decomposed", updates index.json.
"""

from __future__ import annotations

import sys
from pathlib import Path

from pydantic import BaseModel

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
# Input models
# ---------------------------------------------------------------------------


class Node(BaseModel):
    id: str
    name: str
    description: str = ""
    observable: bool
    children: list[Node] = []
    estimated_range: dict | None = None
    dependencies: list[str] = []
    uncertainty_driver_rank: int | None = None


Node.model_rebuild()


class TaggedDependency(BaseModel):
    node_a: str
    node_b: str
    relationship: str


class DecompositionInput(BaseModel):
    slug: str
    tree: Node
    tagged_dependencies: list[TaggedDependency] = []
    max_depth: int = 3


# ---------------------------------------------------------------------------
# Output model
# ---------------------------------------------------------------------------


class DecompositionOutput(BaseModel):
    slug: str
    depth: int
    leaf_count: int
    node_count: int
    decomposition_path: str


# ---------------------------------------------------------------------------
# Tree utilities
# ---------------------------------------------------------------------------


def collect_node_ids(node: Node) -> list[str]:
    """Return all node IDs in the tree, depth-first."""
    ids = [node.id]
    for child in node.children:
        ids.extend(collect_node_ids(child))
    return ids


def count_leaves(node: Node) -> int:
    """Count leaf nodes (nodes with no children)."""
    if not node.children:
        return 1
    return sum(count_leaves(child) for child in node.children)


def measure_depth(node: Node) -> int:
    """Measure depth from this node. A leaf has depth 0."""
    if not node.children:
        return 0
    return 1 + max(measure_depth(child) for child in node.children)


# ---------------------------------------------------------------------------
# Logic
# ---------------------------------------------------------------------------


def compute(inp: DecompositionInput) -> DecompositionOutput:
    if not project_exists(inp.slug):
        raise ValueError(f"Project '{inp.slug}' does not exist. Run measurement-definition first.")

    # Collect all node IDs and validate uniqueness
    all_ids = collect_node_ids(inp.tree)
    if len(all_ids) != len(set(all_ids)):
        seen = set()
        dupes = [nid for nid in all_ids if nid in seen or seen.add(nid)]
        raise ValueError(f"Duplicate node IDs in tree: {dupes}")

    id_set = set(all_ids)

    # Validate dependencies reference existing node IDs
    def check_deps(node: Node) -> None:
        for dep in node.dependencies:
            if dep not in id_set:
                raise ValueError(f"Node '{node.id}' depends on unknown node '{dep}'")
        for child in node.children:
            check_deps(child)

    check_deps(inp.tree)

    # Validate tagged dependencies reference existing IDs
    for td in inp.tagged_dependencies:
        if td.node_a not in id_set:
            raise ValueError(f"Tagged dependency references unknown node: {td.node_a}")
        if td.node_b not in id_set:
            raise ValueError(f"Tagged dependency references unknown node: {td.node_b}")

    # Compute tree metrics
    depth = measure_depth(inp.tree)
    leaf_count = count_leaves(inp.tree)
    node_count = len(all_ids)

    # Build decomposition.json payload
    timestamp = utc_now_iso()
    decomposition = {
        "version": 1,
        "timestamp": timestamp,
        "tree": inp.tree.model_dump(mode="json"),
        "depth": depth,
        "max_depth": inp.max_depth,
        "leaf_count": leaf_count,
        "tagged_dependencies": [td.model_dump(mode="json") for td in inp.tagged_dependencies],
    }

    # Advance state
    status = load_project_file(inp.slug, "status.json")
    advance_state(status, "decomposed")

    # Write project files
    save_project_file(inp.slug, "decomposition.json", decomposition)
    save_project_file(inp.slug, "status.json", status)

    # Update index
    index = load_index()
    for entry in index["projects"]:
        if entry["slug"] == inp.slug:
            entry["status"] = "decomposed"
            entry["updated_at"] = timestamp
            break
    save_index(index)

    return DecompositionOutput(
        slug=inp.slug,
        depth=depth,
        leaf_count=leaf_count,
        node_count=node_count,
        decomposition_path=f".measure/projects/{inp.slug}/decomposition.json",
    )


if __name__ == "__main__":
    run_script(DecompositionInput, compute)
