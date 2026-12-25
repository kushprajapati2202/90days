"""
90Days exercise library: search and filters.
The data is ours and is built by scripts/build_library.py into data/exercise_library.json.
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger("workout_app")

LIBRARY_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "exercise_library.json")

_CACHED_CATALOG: Optional[List[Dict[str, Any]]] = None
_CACHED_FILTERS: Optional[Dict[str, Any]] = None

def get_cached_catalog() -> List[Dict[str, Any]]:
    """Load the library once and keep it in memory."""
    global _CACHED_CATALOG
    if _CACHED_CATALOG is None:
        with open(LIBRARY_PATH, "r", encoding="utf-8") as f:
            _CACHED_CATALOG = json.load(f)
        logger.info(f"Loaded exercise library: {len(_CACHED_CATALOG)} exercises")
    return _CACHED_CATALOG

def query_vault(
    group: Optional[str] = None,
    equipment: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 48
) -> Dict[str, Any]:
    """
    Search and filter across the complete exercise library.
    Defaults to returning ALL exercises when no filters are set.
    """
    catalog = get_cached_catalog()

    filtered = catalog

    # 1. Body / Muscle Group filter
    if group and group.lower() not in ["all", ""]:
        grp_lower = group.lower()
        if grp_lower in ["legs", "glutes", "legs & glutes"]:
            filtered = [e for e in filtered if e.get("body_group") == "Legs & Glutes"]
        elif grp_lower in ["core", "abs", "core / abs", "waist"]:
            filtered = [e for e in filtered if e.get("body_group") == "Core / Abs"]
        else:
            filtered = [e for e in filtered if e.get("body_group", "").lower() == grp_lower]

    # 2. Equipment filter
    if equipment and equipment.lower() not in ["all", "all equipment", ""]:
        eq_lower = equipment.lower()
        filtered = [
            e for e in filtered
            if e.get("equipment", "").lower() == eq_lower or eq_lower in (e.get("raw_equipment") or "").lower()
        ]

    # 3. Search query
    if search and search.strip():
        q = search.lower().strip()
        filtered = [
            e for e in filtered
            if (
                q in e.get("name", "").lower()
                or q in e.get("display_name", "").lower()
                or q in e.get("equipment", "").lower()
                or q in (e.get("raw_equipment") or "").lower()
                or q in e.get("body_group", "").lower()
                or q in e.get("category", "").lower()
                or any(q in m.lower() for m in e.get("primary_muscles", []))
                or any(q in m.lower() for m in e.get("secondary_muscles", []))
            )
        ]

    total = len(filtered)
    paged = filtered[skip : skip + limit]

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_more": (skip + limit) < total,
        "exercises": paged,
    }

def get_vault_filters() -> Dict[str, Any]:
    """Return counts for every category and equipment type across the full catalog with instant caching."""
    global _CACHED_FILTERS
    if _CACHED_FILTERS is not None:
        return _CACHED_FILTERS

    catalog = get_cached_catalog()
    groups: Dict[str, int] = {}
    equipment: Dict[str, int] = {}

    for e in catalog:
        bg = e.get("body_group") or "Strength & Other"
        groups[bg] = groups.get(bg, 0) + 1

        eq = e.get("equipment") or "Other"
        equipment[eq] = equipment.get(eq, 0) + 1

    _CACHED_FILTERS = {
        "total": len(catalog),
        "groups": groups,
        "equipment": equipment,
    }
    return _CACHED_FILTERS

