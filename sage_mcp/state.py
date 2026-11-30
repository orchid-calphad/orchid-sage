"""Server state: the registry of fresh assessments and where proposed general-protocol versions are written.

The state directory (SAGE_MCP_STATE_DIR, or 'state_dir' in local/config.json; default local/state in the checkout, gitignored) holds registry.json (assessment id -> run root) and
general/ (proposed general-protocol versions, never merged into protocols/general by this server).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .repo import SageError, load_doc, localpaths


def state_dir() -> Path:
    return localpaths().setting("state_dir")


def general_dir() -> Path:
    return state_dir() / "general"


def _registry_path() -> Path:
    return state_dir() / "registry.json"


def registry() -> dict:
    p = _registry_path()
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def register(assessment_id: str, run_root: Path) -> None:
    reg = registry()
    if assessment_id in reg and reg[assessment_id] != str(run_root):
        raise SageError(f"assessment {assessment_id!r} already exists at {reg[assessment_id]}")
    reg[assessment_id] = str(run_root)
    state_dir().mkdir(parents=True, exist_ok=True)
    _registry_path().write_text(json.dumps(reg, indent=1, sort_keys=True), encoding="utf-8", newline="\n")


def resolve(assessment: str) -> Path:
    selected = protocol(assessment)
    if selected:
        p, doc, root = selected
        current = json.loads((root / "sage_state.json").read_text(encoding="utf-8"))["current_spec"]
        if p.resolve() != (root / current).resolve():
            raise SageError(f"refused: {assessment!r} is a historical version; use the current assessment to change state")
        return root
    raise SageError(f"unknown assessment {assessment!r}; known: {sorted(registry())} (or give the run root path)")


def protocol(ref: str) -> tuple[Path, dict, Path] | None:
    """Select a fresh protocol by id, exact version, run root or registered spec path.

    A bare id selects current_spec; an explicit version never falls back to current.
    Historical documents are readable, while resolve() permits mutations only on current.
    """
    reg = registry()
    aid, sep, version = ref.partition("@")
    root = Path(reg[aid]) if aid in reg else None
    path = Path(os.path.expanduser(ref))
    selected = None
    if root is None and path.is_absolute():
        if (path / "sage_state.json").is_file():
            root = path
        elif path.is_file():
            root = next((Path(r) for r in reg.values()
                         if path.resolve().parent == (Path(r) / "protocol").resolve()), None)
            selected = path if root else None
    if root is None:
        return None
    try:
        st = json.loads((root / "sage_state.json").read_text(encoding="utf-8"))
        if selected is None:
            if sep and aid in reg:
                entry = next((v for v in st["versions"] if v["version"] == version), None)
                if entry is None:
                    raise SageError(f"unknown version {ref!r}; known: {[v['version'] for v in st['versions']]}")
                selected = root / entry["path"]
            else:
                selected = root / st["current_spec"]
        doc = load_doc(selected)
    except (OSError, ValueError, KeyError) as exc:
        raise SageError(f"fresh assessment {ref!r} is missing or unreadable: {exc}") from exc
    return selected, doc, root
