"""Count the proposed Book of Mormon geographies in models.csv and write the page's tables.

    bash analysis/bom_geographies/all.sh      # fetch.py, then this script

Reads static/documents/bom_geographies/models.csv (written by fetch.py) and writes, in the same
folder:

stats.json            the counts the page quotes, computed by summarize() below.
tables/models.md      every model, with its year, scope, narrow neck, Cumorah, church, and type.
tables/narrow_neck.md the narrow necks of the models placed on a real map, grouped.
tables/cumorah.md     their Cumorahs, grouped.
outputs.sha256        the SHA-256 of models.csv and of every output (§V.56).

Standard library only.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static" / "documents" / "bom_geographies"
sys.path.insert(0, str(ROOT / "scripts"))
from analysis_standard import write_manifest  # noqa: E402

UNSTATED = "unstated or other"
NECK_LABELS = [("tehuantepec", "Isthmus of Tehuantepec, Mexico"), ("panama", "Panama"),
               ("niagara", "Niagara Peninsula, New York and Ontario"),
               ("buffalo", "Niagara Peninsula, New York and Ontario"),
               ("belize", "Base of the Yucatán Peninsula (Belize)"), ("honduras", "Bay of Honduras"),
               ("samalá", "A crossing of the Samalá River, Guatemala"), ("baja", "Baja California"),
               ("malay", "Malay Peninsula")]
CUMORAH_LABELS = [("new york", "New York"), ("rochester", "New York"), ("veracruz", "Veracruz, Mexico"),
                  ("tepetzintla", "Veracruz, Mexico"), ("central mexico", "Central Mexico"),
                  ("guatemala", "Guatemala"), ("south america", "South America"),
                  ("el marmol", "Baja California"), ("kelantan", "Malaysia")]


def group(value: str, labels: list[tuple[str, str]]) -> str:
    """A field's place, by the first label whose key it contains; blank, N/A, Unclear, and Other
    count as unstated or other."""
    v = value.lower()
    if not v or v in {"n/a", "unclear", "other"}:
        return UNSTATED
    for key, label in labels:
        if key in v:
            return label
    return value


def placed(models: list[dict]) -> list[dict]:
    """Models placed on a real map: every model FAIR does not type as internal only."""
    return [m for m in models if not m["type"].lower().startswith("internal") or "external" in m["type"].lower()]


def summarize(models: list[dict]) -> dict:
    external = placed(models)
    necks = Counter(group(m["narrow_neck"], NECK_LABELS) for m in external)
    cumorahs = Counter(group(m["cumorah"], CUMORAH_LABELS) for m in external)
    years = [m["year"][:4] for m in models if m["year"][:4].isdigit()]
    return {
        "models": len(models),
        "internal_only": len(models) - len(external),
        "real_world": len(external),
        "real_world_hemispheric": sum(1 for m in external if m["scope"].upper().startswith("HGT")),
        "real_world_limited": sum(1 for m in external if m["scope"].upper().startswith("LGT")),
        "real_world_no_scope": sum(1 for m in external if not m["scope"]),
        "outside_western_hemisphere": [m["model"] for m in external if "non-western" in m["scope"].lower()],
        "narrow_neck": dict(sorted(necks.items(), key=lambda kv: (kv[0] == UNSTATED, -kv[1], kv[0]))),
        "narrow_neck_places": sum(1 for k in necks if k != UNSTATED),
        "cumorah": dict(sorted(cumorahs.items(), key=lambda kv: (kv[0] == UNSTATED, -kv[1], kv[0]))),
        "years": [min(years), max(years)],
    }


def cell(v: str) -> str:
    return (v or "not stated").replace("|", "/")


def render_models(models: list[dict]) -> str:
    lines = ["| Model (FAIR's name) | Year | Scope | Narrow neck | Cumorah | Proponent's church | Type |",
             "|---|---|---|---|---|---|---|"]
    for m in models:
        lines.append(f"| [{cell(m['model'])}]({m['source']}) | {cell(m['year'])} | {cell(m['scope'])} | "
                     f"{cell(m['narrow_neck'])} | {cell(m['cumorah'])} | {cell(m['religion'])} | {cell(m['type'])} |")
    return "\n".join(lines)


def render_counts(head: str, counts: dict) -> str:
    lines = [f"| {head} | Models |", "|---|---|"]
    lines += [f"| {'Other, or not stated' if k == UNSTATED else k} | {v} |" for k, v in counts.items()]
    return "\n".join(lines)


def main() -> None:
    with open(OUT / "models.csv", newline="", encoding="utf-8") as f:
        models = list(csv.DictReader(f))
    stats = summarize(models)
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    tables = OUT / "tables"
    tables.mkdir(exist_ok=True)
    (tables / "models.md").write_text(render_models(models) + "\n", encoding="utf-8")
    (tables / "narrow_neck.md").write_text(render_counts("Narrow neck", stats["narrow_neck"]) + "\n", encoding="utf-8")
    (tables / "cumorah.md").write_text(render_counts("Cumorah", stats["cumorah"]) + "\n", encoding="utf-8")
    write_manifest(OUT, [OUT / "models.csv", OUT / "stats.json", *sorted(tables.glob("*.md"))])
    print(json.dumps(stats, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
