"""Bygger de tre selvstendige HTML-utkastene fra malene i design/src/.

Kjør: python3 design/build_drafts.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "design"
sys.path.insert(0, str(ROOT))

from ressurser import KILDER, REGLER, RESSURSER  # noqa: E402

TARGETS = {
    "a.html": "draft-a-presis.html",
    "b.html": "draft-b-kontrollrom.html",
    "c.html": "draft-c-steg.html",
}


def main() -> None:
    calc_js = (DESIGN / "calc.js").read_text(encoding="utf-8")
    data = json.dumps(
        {"kilder": KILDER, "ressurser": RESSURSER, "regler": REGLER},
        ensure_ascii=False,
    )
    for src_name, dst_name in TARGETS.items():
        html = (DESIGN / "src" / src_name).read_text(encoding="utf-8")
        if "/*__CALC__*/" not in html or "/*__DATA__*/null" not in html:
            raise SystemExit(f"Mangler plassholder i {src_name}")
        html = html.replace("/*__CALC__*/", calc_js).replace("/*__DATA__*/null", data)
        out = DESIGN / dst_name
        out.write_text(html, encoding="utf-8")
        print(f"skrev {out} ({len(html):,} tegn)")


if __name__ == "__main__":
    main()
