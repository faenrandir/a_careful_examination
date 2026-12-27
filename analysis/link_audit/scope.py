"""Which pages a link-audit run covers and where its records go (§T.30, §T.32).

The environment variable LINK_AUDIT_SCOPE selects the scope; every script of the audit reads it.

challenge  (the default) the challenge response's pages and the analysis pages they rely on.
           Records in static/documents/link_audit/.
essays     the site's other pages that the challenge pages link to (T32). Records in
           static/documents/link_audit/essays/.

Both scopes share the fetch cache, so a URL cited in both is fetched once.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCOPE = os.environ.get("LINK_AUDIT_SCOPE", "challenge")
if SCOPE not in ("challenge", "essays"):
    raise SystemExit(f"LINK_AUDIT_SCOPE must be challenge or essays, not {SCOPE!r}")
OUT = ROOT / "static" / "documents" / "link_audit" / ("essays" if SCOPE == "essays" else "")
CHALLENGE = ROOT / "content" / "bom_challenge_questions"


def site_paths() -> dict[str, Path]:
    """Each page's URL path (from its front matter's path, or an alias) mapped to its file."""
    paths: dict[str, Path] = {}
    for p in sorted((ROOT / "content").rglob("*.md")):
        front = p.read_text(encoding="utf-8", errors="replace")[:3000]
        m = re.search(r'^path\s*=\s*"([^"]+)"', front, re.M)
        if m:
            paths[m.group(1).strip("/")] = p
        for block in re.findall(r"aliases\s*=\s*\[([^\]]*)\]", front):
            for alias in re.findall(r'"([^"]+)"', block):
                paths.setdefault(alias.strip("/"), p)
    return paths


def linked_essays(exclude: list[Path]) -> list[Path]:
    """The pages the challenge pages link to, other than the challenge pages and exclude."""
    paths = site_paths()
    targets = set()
    for p in CHALLENGE.glob("*.md"):
        targets |= {m.group(1).strip("/") for m in re.finditer(r"\]\((/[^)#\s]*)", p.read_text(encoding="utf-8"))}
    skip = set(exclude)
    return sorted({paths[t] for t in targets if t in paths
                   and paths[t].parent != CHALLENGE and paths[t] not in skip})
