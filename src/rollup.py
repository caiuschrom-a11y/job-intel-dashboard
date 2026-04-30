"""Roll-up apply/'s verified-alive job catalog into market trends.

Reads `apply/data/verified_alive_catalog.yaml` (subprocess only — never
mutates apply/'s data). Aggregates by (role_family, ATS, salary_band,
geography) over time. Produces JSON the dashboard renders.

The data product:
- Daily counts of new postings by ATS family
- Salary band distributions per role family
- ATS-adoption deltas (which ATSes are gaining share)
- Hot-role detection (week-over-week posting velocity changes)
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CATALOG = Path(r"C:\Users\Jay\.openclaw\workspace-main\apply\data\verified_alive_catalog.yaml")


@dataclass
class MarketSnapshot:
    as_of: str                          # ISO date
    total_active_postings: int
    by_ats: dict[str, int]
    by_role_family: dict[str, int]
    by_salary_band: dict[str, int]
    by_state: dict[str, int]


def load_catalog(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or DEFAULT_CATALOG
    if not p.exists():
        return []
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    if isinstance(raw, list):
        return raw
    return list(raw.get("urls", []) or raw.get("entries", []) or [])


def _classify_role_family(title: str) -> str:
    t = title.lower()
    if any(k in t for k in ["data analyst", "analytics", "bi ", "business intelligence"]):
        return "data_analytics"
    if any(k in t for k in ["data scientist", "ml engineer", "machine learning", "ai engineer"]):
        return "data_science_ml"
    if any(k in t for k in ["software", "swe", "frontend", "backend", "fullstack", "platform engineer"]):
        return "software_engineering"
    if any(k in t for k in ["product manager", "product owner", "pm,"]):
        return "product"
    if any(k in t for k in ["sales", "account executive", "ae,", "bdr", "sdr"]):
        return "sales"
    if any(k in t for k in ["marketing", "growth", "demand gen"]):
        return "marketing"
    return "other"


def _salary_band(salary: int | None) -> str:
    if salary is None:
        return "unknown"
    if salary < 75_000:
        return "<75k"
    if salary < 125_000:
        return "75-125k"
    if salary < 175_000:
        return "125-175k"
    if salary < 225_000:
        return "175-225k"
    return "225k+"


def snapshot(entries: list[dict[str, Any]]) -> MarketSnapshot:
    by_ats: Counter = Counter()
    by_role: Counter = Counter()
    by_salary: Counter = Counter()
    by_state: Counter = Counter()

    for e in entries:
        ats = (e.get("ats") or "unknown").lower()
        title = e.get("title") or ""
        salary = e.get("salary_min") or e.get("salary")
        state = e.get("state") or "unknown"

        by_ats[ats] += 1
        by_role[_classify_role_family(title)] += 1
        try:
            sal_int = int(salary) if salary else None
        except (TypeError, ValueError):
            sal_int = None
        by_salary[_salary_band(sal_int)] += 1
        by_state[state.upper() if isinstance(state, str) else "unknown"] += 1

    return MarketSnapshot(
        as_of=datetime.utcnow().date().isoformat(),
        total_active_postings=len(entries),
        by_ats=dict(by_ats),
        by_role_family=dict(by_role),
        by_salary_band=dict(by_salary),
        by_state=dict(by_state),
    )
