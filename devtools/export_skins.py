# -*- coding: utf-8 -*-
"""
export_skins.py
===============
Schreibt den Skin-Katalog aus ``skins.py`` (14 Shop-Spiele, Währungen, Preise,
Zeichen-Parameter, Sitzplatz-Regeln) nach ``web/js/core/skindefs.js``.

``skins.py`` ist die EINZIGE Quelle: wer einen Skin, eine Farbe oder einen
Preis ändert, führt dieses Skript aus, und die Browser-Fassung kennt denselben
Stand (die Rust-Fassung bekommt den Katalog über rust/tools/export_defs.py).
Die erzeugte Datei ist reines JavaScript (klassisches ``<script>``, kein Modul)
und definiert ``PG.skinDefs``:

    PG.skinDefs = {
      games:    ["snake", "breakout", ...],          // Anzeige-Reihenfolge
      catalog:  {snake: {cur: "apple", items: [{id, price, p}, ...]}, ...},
      prices:   [0, 30, 60, ...],
      perSeat:  ["snake", "tetris", "minigolf", "bowling"],
      p2Look:   {snake: {look: {...}, clash: ["ocean"]}},
      p2LookId: "_p2",
      maxCoins: 1000000000
    }

Farben sind Listen [r, g, b]; ``None`` wird zu ``null``.

Aufruf::

    python devtools/export_skins.py            # schreiben
    python devtools/export_skins.py --check    # nur prüfen (Exit 1 bei Abweichung)
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "web", "js", "core", "skindefs.js")

sys.path.insert(0, ROOT)


def _plain(v):
    """Tupel -> Listen (rekursiv), damit json.dumps stabil Listen schreibt."""
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    return v


def _dump(v):
    return json.dumps(_plain(v), ensure_ascii=False, sort_keys=True, separators=(", ", ": "))


def build():
    """Erzeugt den Inhalt der skindefs.js (String)."""
    import skins

    lines = []
    lines.append("    games: %s," % _dump(list(skins.GAMES)))
    lines.append("    prices: %s," % _dump(list(skins.PRICES)))
    lines.append("    perSeat: %s," % _dump(list(skins.PER_SEAT)))
    lines.append("    p2LookId: %s," % json.dumps(skins.P2_LOOK_ID))
    lines.append("    p2Look: %s," % _dump({g: {"look": look, "clash": list(clash)}
                                            for g, (look, clash) in skins.P2_LOOK.items()}))
    lines.append("    maxCoins: %d," % skins.MAX_COINS)
    lines.append("    catalog: {")
    # Je Skin eine Zeile: lesbar, und ein Diff zeigt genau den geänderten Skin.
    for gi, g in enumerate(skins.GAMES):
        entry = skins.CATALOG[g]
        lines.append("      %s: {cur: %s, items: [" % (json.dumps(g), json.dumps(entry["cur"])))
        items = entry["items"]
        for ii, it in enumerate(items):
            comma = "," if ii < len(items) - 1 else ""
            lines.append("        {id: %s, price: %d, p: %s}%s"
                         % (json.dumps(it["id"]), it["price"], _dump(it["p"]), comma))
        lines.append("      ]}%s" % ("," if gi < len(skins.GAMES) - 1 else ""))
    lines.append("    }")
    return (
        "// Erzeugt von devtools/export_skins.py - NICHT von Hand ändern.\n"
        "// Quelle: skins.py (Skin-Shops: Katalog, Preise, Währungen, Sitzplatz-Regeln).\n"
        "(function () {\n"
        '  "use strict";\n'
        "  PG.skinDefs = {\n"
        + "\n".join(lines) + "\n"
        "  };\n"
        "})();\n")


def main():
    text = build()
    check = "--check" in sys.argv
    old = None
    if os.path.exists(OUT):
        with open(OUT, "r", encoding="utf-8") as f:
            old = f.read()
    if check:
        if old == text:
            print("OK: skindefs.js ist aktuell.")
            return 0
        print("FEHLER: skindefs.js weicht ab - "
              "python devtools/export_skins.py ausführen.")
        return 1
    if old == text:
        print("unverändert:", os.path.relpath(OUT, ROOT))
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("geschrieben:", os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
