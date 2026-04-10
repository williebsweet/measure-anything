"""Shared project I/O utilities for .measure/ directory."""

from __future__ import annotations

import json
import re
from pathlib import Path

MEASURE_DIR = Path(".measure")
PROJECTS_DIR = MEASURE_DIR / "projects"
INDEX_PATH = PROJECTS_DIR / "index.json"


def ensure_measure_dir() -> None:
    """Create .measure/ and .measure/projects/ if they don't exist."""
    MEASURE_DIR.mkdir(exist_ok=True)
    PROJECTS_DIR.mkdir(exist_ok=True)


def read_json(path: Path) -> dict | list:
    """Read a JSON file. Return empty dict if file doesn't exist."""
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)


def write_json(path: Path, data: dict | list) -> None:
    """Write data as JSON with indent=2. Create parent dirs if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def load_index() -> dict:
    """Read .measure/projects/index.json. Return empty structure if missing."""
    data = read_json(INDEX_PATH)
    if not data:
        return {"projects": []}
    return data


def save_index(data: dict) -> None:
    """Write .measure/projects/index.json."""
    write_json(INDEX_PATH, data)


def load_project_file(slug: str, filename: str) -> dict:
    """Read a file from .measure/projects/{slug}/{filename}."""
    return read_json(PROJECTS_DIR / slug / filename)


def save_project_file(slug: str, filename: str, data: dict) -> None:
    """Write a file to .measure/projects/{slug}/{filename}."""
    write_json(PROJECTS_DIR / slug / filename, data)


def generate_slug(text: str) -> str:
    """Generate a URL-safe slug from text.

    Lowercase, replace non-alphanumeric with hyphens, collapse multiple
    hyphens, strip leading/trailing hyphens, truncate to 50 chars.
    """
    slug = text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    slug = slug.strip("-")
    return slug[:50]


def project_exists(slug: str) -> bool:
    """Check if a project directory exists."""
    return (PROJECTS_DIR / slug).is_dir()


def list_projects() -> list[dict]:
    """Return all project entries from index.json."""
    return load_index().get("projects", [])
