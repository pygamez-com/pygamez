# -*- coding: utf-8 -*-
"""
skins.py
========
Skin-Shops: jedes der 14 Shop-Spiele hat eine EIGENE Währung, die man nur in
diesem Spiel verdient und im Shop desselben Spiels gegen Skins tauscht (reine
Optik, nie Spiellogik). Vorbild ist der Figuren-Shop von Crossy Road, der
unverändert bleibt.

Gespeichert wird je Profil als eigener mem.json-Abschnitt:

    "skins": {"snake": {"c": 42, "e": 120, "own": ["classic", "coral"],
                        "sel": "coral"}, ...}

    c   = Guthaben, e = insgesamt verdient (nur Statistik),
    own = gekaufte bzw. kostenlose Skins (in Katalog-Reihenfolge),
    sel = gewählter Skin.

Nur Spiele mit Eintrag stehen in der Datei (Reihenfolge = CATALOG). Die
Web-Fassung speichert dasselbe Objekt unter ``pygamez.<profil>.skins``, die
Rust-Fassung in mem.json - die Bytes sind gleich. Der Katalog (Preise, Farben)
ist die EINZIGE Quelle: devtools/export_skins.py erzeugt daraus
web/js/core/skindefs.js, rust/tools/export_defs.py die Rust-Fassung.

Verdienen: Spiele rufen ``Game.earn(n, seat)`` (game_base.py); gutgeschrieben
wird gesammelt in main._highscore_speichern (Game Over / Verlassen) über
``book()``. Der Gast (Spieler 2 ohne Profil) verdient nichts und spielt immer
mit dem Standard-Skin.
"""

import store

SECTION = "skins"
MAX_COINS = 10 ** 9

# Preisstufen (für alle Spiele gleich; T-Rex hat vier kostenlose Altfarben).
PRICES = (0, 30, 60, 100, 150, 225, 325, 450)


def _items(rows, prices=PRICES):
    return [{"id": sid, "price": prices[i], "p": p} for i, (sid, p) in enumerate(rows)]


# -------------------------------------------------------------------------
#  Katalog: Spiel -> Währung + Skins (1. Eintrag = bisheriger Look, gratis)
# -------------------------------------------------------------------------
CATALOG = {}

CATALOG["snake"] = {"cur": "apple", "items": _items([
    # "mix": "shown" = Verlauf zur angezeigten Kopffarbe (Pinsel-Menü) wie bisher
    ("classic", {"body": (80, 220, 120), "head": (150, 255, 180), "pat": "plain", "alt": (80, 220, 120), "mix": "shown"}),
    ("coral",   {"body": (240, 110, 100), "head": (255, 170, 150), "pat": "plain", "alt": (240, 110, 100)}),
    ("ocean",   {"body": (60, 140, 230), "head": (130, 200, 255), "pat": "plain", "alt": (60, 140, 230)}),
    ("sun",     {"body": (240, 200, 60), "head": (255, 235, 140), "pat": "plain", "alt": (240, 200, 60)}),
    ("night",   {"body": (140, 90, 220), "head": (200, 160, 255), "pat": "plain", "alt": (140, 90, 220)}),
    ("tiger",   {"body": (240, 150, 40), "head": (255, 200, 110), "pat": "stripes", "alt": (52, 36, 24)}),
    ("rainbow", {"body": (255, 80, 80), "head": (255, 255, 255), "pat": "rainbow", "alt": (255, 80, 80)}),
    ("gold",    {"body": (212, 170, 60), "head": (255, 226, 120), "pat": "gold", "alt": (255, 244, 190)}),
])}

CATALOG["trex"] = {"cur": "bone", "items": _items([
    ("grey",   {"body": (94, 106, 122), "acc": "none"}),
    ("green",  {"body": (86, 200, 130), "acc": "none"}),
    ("orange", {"body": (240, 150, 70), "acc": "none"}),
    ("blue",   {"body": (110, 160, 240), "acc": "none"}),
    ("pink",   {"body": (240, 120, 190), "acc": "bow"}),
    ("purple", {"body": (150, 100, 220), "acc": "cap"}),
    ("bones",  {"body": (232, 228, 214), "acc": "bones"}),
    ("gold",   {"body": (232, 186, 60), "acc": "crown"}),
], prices=(0, 0, 0, 0, 60, 150, 325, 450))}

CATALOG["geodash"] = {"cur": "shard", "items": _items([
    ("lama",   {"p1": (185, 242, 58), "p2": (58, 214, 242), "face": "lama"}),
    ("fire",   {"p1": (255, 120, 40), "p2": (255, 220, 60), "face": "smile"}),
    ("ice",    {"p1": (150, 230, 255), "p2": (40, 110, 220), "face": "visor"}),
    ("candy",  {"p1": (255, 110, 200), "p2": (255, 240, 250), "face": "lama"}),
    ("night",  {"p1": (120, 90, 240), "p2": (30, 240, 200), "face": "visor"}),
    ("toxic",  {"p1": (40, 200, 80), "p2": (200, 255, 60), "face": "star"}),
    ("shadow", {"p1": (70, 70, 84), "p2": (230, 60, 80), "face": "smile"}),
    ("gold",   {"p1": (255, 200, 50), "p2": (255, 250, 210), "face": "star"}),
])}

# Tetris: sieben Identitätsfarben (I O T S Z J L) + Blockstil.
def _tet(i, o, t, s, z, j, l, style):
    return {"cols": [i, o, t, s, z, j, l], "style": style}


CATALOG["tetris"] = {"cur": "crystal", "items": _items([
    ("classic", _tet((80, 210, 220), (240, 220, 90), (190, 110, 220), (110, 220, 120),
                     (235, 100, 100), (100, 130, 230), (240, 160, 80), "bevel")),
    ("pastel",  _tet((160, 225, 230), (250, 236, 160), (214, 170, 232), (170, 232, 176),
                     (244, 166, 166), (166, 182, 240), (248, 200, 150), "bevel")),
    ("neon",    _tet((0, 240, 255), (255, 240, 0), (220, 60, 255), (60, 255, 90),
                     (255, 50, 90), (60, 110, 255), (255, 140, 0), "glass")),
    ("retro",   _tet((196, 220, 96), (160, 200, 70), (120, 170, 60), (88, 140, 60),
                     (60, 110, 50), (140, 180, 110), (100, 150, 90), "pixel")),
    ("glass",   _tet((80, 210, 220), (240, 220, 90), (190, 110, 220), (110, 220, 120),
                     (235, 100, 100), (100, 130, 230), (240, 160, 80), "glass")),
    ("wood",    _tet((200, 160, 110), (222, 190, 120), (160, 110, 80), (150, 170, 100),
                     (180, 90, 70), (120, 100, 90), (210, 140, 80), "flat")),
    ("metal",   _tet((150, 200, 210), (210, 200, 150), (180, 160, 200), (160, 200, 160),
                     (210, 160, 160), (150, 160, 210), (210, 180, 150), "pixel")),
    ("gold",    _tet((240, 240, 250), (255, 215, 80), (205, 127, 50), (180, 220, 140),
                     (230, 120, 90), (150, 170, 220), (255, 180, 60), "glass")),
])}

CATALOG["minigolf"] = {"cur": "tee", "items": _items([
    ("white",   {"ball": (248, 248, 244), "rim": (206, 210, 200), "pat": "plain", "trail": "tint"}),
    ("red",     {"ball": (235, 70, 70), "rim": (160, 40, 40), "pat": "plain", "trail": "tint"}),
    ("orange",  {"ball": (255, 150, 50), "rim": (190, 100, 30), "pat": "plain", "trail": "tint"}),
    ("neon",    {"ball": (220, 255, 60), "rim": (150, 190, 30), "pat": "plain", "trail": "tint"}),
    ("blue",    {"ball": (70, 140, 245), "rim": (40, 80, 170), "pat": "plain", "trail": "tint"}),
    ("soccer",  {"ball": (250, 250, 250), "rim": (40, 40, 44), "pat": "soccer", "trail": "tint"}),
    ("gold",    {"ball": (250, 205, 70), "rim": (180, 130, 30), "pat": "shine", "trail": "tint"}),
    ("rainbow", {"ball": (255, 120, 200), "rim": (190, 80, 150), "pat": "shine", "trail": "rainbow"}),
])}

CATALOG["bowling"] = {"cur": "pin", "items": _items([
    ("blue",    {"ball": (58, 74, 176), "hi": (120, 140, 236), "hole": (18, 22, 60), "pat": "plain", "pc": (58, 74, 176)}),
    ("marble",  {"ball": (190, 40, 50), "hi": (240, 120, 120), "hole": (60, 10, 14), "pat": "marble", "pc": (240, 200, 200)}),
    ("onyx",    {"ball": (30, 30, 36), "hi": (90, 90, 100), "hole": (0, 0, 0), "pat": "swirl", "pc": (230, 190, 70)}),
    ("galaxy",  {"ball": (40, 30, 90), "hi": (120, 100, 200), "hole": (10, 6, 30), "pat": "stars", "pc": (240, 240, 255)}),
    ("emerald", {"ball": (20, 150, 90), "hi": (100, 230, 170), "hole": (6, 50, 30), "pat": "marble", "pc": (160, 255, 200)}),
    ("lava",    {"ball": (200, 60, 20), "hi": (255, 170, 60), "hole": (60, 10, 0), "pat": "swirl", "pc": (255, 210, 80)}),
    ("ice",     {"ball": (160, 220, 250), "hi": (240, 250, 255), "hole": (40, 90, 130), "pat": "marble", "pc": (255, 255, 255)}),
    ("llama",   {"ball": (246, 238, 216), "hi": (255, 255, 255), "hole": (90, 70, 50), "pat": "spots", "pc": (150, 110, 70)}),
])}

CATALOG["billiard"] = {"cur": "chalk", "items": _items([
    ("green",  {"cloth": (26, 112, 72), "cloth_d": (20, 92, 58), "rail": (74, 48, 30), "rail_hi": (104, 70, 44), "stick": (208, 168, 96), "stick_d": (150, 116, 60)}),
    ("blue",   {"cloth": (30, 90, 170), "cloth_d": (22, 70, 140), "rail": (60, 44, 36), "rail_hi": (92, 68, 52), "stick": (220, 200, 160), "stick_d": (160, 140, 100)}),
    ("wine",   {"cloth": (130, 30, 50), "cloth_d": (104, 22, 40), "rail": (52, 32, 24), "rail_hi": (84, 56, 40), "stick": (230, 210, 170), "stick_d": (170, 150, 110)}),
    ("black",  {"cloth": (34, 36, 42), "cloth_d": (24, 26, 30), "rail": (120, 90, 50), "rail_hi": (160, 124, 70), "stick": (240, 240, 240), "stick_d": (160, 160, 160)}),
    ("purple", {"cloth": (100, 50, 150), "cloth_d": (80, 38, 122), "rail": (40, 30, 46), "rail_hi": (70, 56, 80), "stick": (230, 190, 240), "stick_d": (160, 120, 180)}),
    ("oak",    {"cloth": (40, 130, 90), "cloth_d": (30, 108, 72), "rail": (170, 130, 80), "rail_hi": (206, 166, 110), "stick": (120, 80, 50), "stick_d": (80, 52, 30)}),
    ("ice",    {"cloth": (120, 180, 220), "cloth_d": (96, 154, 196), "rail": (210, 224, 236), "rail_hi": (246, 250, 255), "stick": (100, 160, 210), "stick_d": (60, 110, 160)}),
    ("gold",   {"cloth": (20, 80, 60), "cloth_d": (14, 62, 46), "rail": (200, 160, 60), "rail_hi": (250, 214, 110), "stick": (255, 220, 100), "stick_d": (190, 150, 50)}),
])}

def _chs(light, dark, plate, coord, white, black):
    return {"light": light, "dark": dark, "plate": plate, "coord": coord,
            "white": white, "black": black}


CATALOG["chess"] = {"cur": "pawn", "items": _items([
    ("wood",       _chs((236, 222, 196), (160, 122, 90), (44, 36, 31), (214, 198, 172), (248, 246, 240), (40, 36, 44))),
    ("marble",     _chs((232, 232, 236), (150, 154, 166), (60, 62, 70), (220, 222, 230), (255, 255, 255), (54, 56, 66))),
    ("tournament", _chs((238, 238, 210), (118, 150, 86), (40, 52, 32), (220, 230, 200), (248, 246, 240), (40, 36, 44))),
    ("blue",       _chs((222, 230, 240), (92, 130, 180), (30, 40, 60), (200, 214, 236), (248, 248, 252), (36, 40, 56))),
    ("night",      _chs((96, 102, 128), (50, 54, 74), (20, 22, 30), (150, 156, 180), (232, 234, 246), (22, 22, 30))),
    ("rose",       _chs((250, 226, 230), (214, 140, 160), (70, 40, 50), (250, 214, 220), (255, 250, 250), (70, 30, 50))),
    ("ice",        _chs((236, 246, 252), (140, 190, 220), (40, 70, 96), (210, 230, 246), (255, 255, 255), (30, 50, 80))),
    ("ebony",      _chs((240, 220, 160), (70, 54, 46), (24, 18, 14), (220, 190, 120), (255, 236, 170), (30, 24, 22))),
])}

def _dam(light, dark, plate, p0, p0_hi, p1, p1_hi, king):
    return {"light": light, "dark": dark, "plate": plate, "p0": p0, "p0_hi": p0_hi,
            "p1": p1, "p1_hi": p1_hi, "king": king}


CATALOG["dame"] = {"cur": "crown", "items": _items([
    ("wood",   _dam((222, 196, 150), (120, 84, 52), (40, 28, 20), (236, 230, 214), (255, 255, 250), (188, 60, 60), (232, 120, 120), (245, 205, 90))),
    ("bw",     _dam((230, 230, 230), (70, 70, 76), (30, 30, 34), (250, 250, 250), (255, 255, 255), (30, 30, 36), (90, 90, 100), (245, 205, 90))),
    ("marble", _dam((226, 226, 232), (130, 134, 148), (50, 52, 60), (240, 236, 226), (255, 255, 255), (60, 64, 80), (120, 126, 150), (245, 205, 90))),
    ("green",  _dam((230, 236, 200), (90, 130, 80), (30, 44, 26), (245, 240, 220), (255, 255, 250), (40, 90, 50), (90, 160, 100), (245, 205, 90))),
    ("blue",   _dam((220, 230, 244), (70, 100, 160), (24, 34, 56), (245, 245, 250), (255, 255, 255), (230, 120, 40), (255, 180, 110), (245, 205, 90))),
    ("amber",  _dam((240, 214, 160), (170, 110, 40), (60, 36, 14), (255, 236, 200), (255, 250, 235), (120, 40, 20), (180, 90, 60), (255, 230, 120))),
    ("neon",   _dam((40, 40, 60), (20, 20, 34), (10, 10, 20), (0, 230, 255), (150, 250, 255), (255, 40, 180), (255, 150, 220), (255, 255, 120))),
    ("gold",   _dam((240, 226, 190), (110, 80, 40), (30, 20, 10), (255, 224, 120), (255, 246, 200), (90, 90, 100), (170, 170, 184), (255, 255, 255))),
])}

# 2048: Farben der Kacheln 2 ... 2048 (ab 4096 wie bisher), Brett, leere Zelle,
# Ziffernfarbe: "classic" (dunkel bis 4 wie bisher) oder "lum" (dunkel auf
# hellen Kacheln, Helligkeit 299r+587g+114b > 160000).
def _t48(tiles, board, empty, text):
    return {"tiles": tiles, "board": board, "empty": empty, "text": text}


CATALOG["2048"] = {"cur": "tile", "items": _items([
    ("classic", _t48([(238, 228, 218), (237, 224, 200), (242, 177, 121), (245, 149, 99),
                      (246, 124, 95), (246, 94, 59), (237, 207, 114), (237, 204, 97),
                      (237, 200, 80), (237, 197, 63), (237, 194, 46)], (40, 44, 58), (55, 60, 78), "classic")),
    ("ocean",   _t48([(220, 236, 246), (200, 226, 244), (150, 206, 240), (110, 186, 236),
                      (80, 160, 226), (60, 130, 210), (80, 200, 200), (60, 180, 180),
                      (40, 160, 170), (30, 140, 160), (20, 110, 150)], (24, 40, 62), (36, 56, 84), "lum")),
    ("forest",  _t48([(226, 238, 214), (208, 228, 190), (170, 210, 140), (140, 196, 110),
                      (110, 176, 90), (86, 150, 70), (200, 190, 90), (180, 170, 70),
                      (150, 150, 60), (120, 130, 50), (90, 110, 40)], (30, 44, 30), (44, 62, 42), "lum")),
    ("sunset",  _t48([(255, 236, 214), (255, 220, 190), (255, 186, 130), (255, 160, 110),
                      (250, 130, 100), (240, 100, 110), (220, 90, 140), (190, 80, 160),
                      (160, 70, 170), (120, 60, 170), (90, 50, 160)], (48, 30, 48), (66, 44, 66), "lum")),
    ("neon",    _t48([(70, 70, 110), (90, 80, 140), (0, 200, 255), (0, 230, 170),
                      (120, 240, 60), (255, 230, 0), (255, 140, 0), (255, 60, 100),
                      (255, 0, 200), (180, 60, 255), (250, 250, 255)], (14, 14, 26), (30, 30, 50), "lum")),
    ("pastel",  _t48([(250, 240, 245), (240, 230, 250), (220, 236, 250), (210, 244, 230),
                      (250, 236, 200), (250, 210, 210), (230, 200, 240), (200, 220, 250),
                      (190, 240, 220), (250, 220, 170), (250, 190, 200)], (70, 66, 86), (96, 92, 114), "lum")),
    ("mono",    _t48([(240, 240, 240), (220, 220, 220), (196, 196, 196), (170, 170, 170),
                      (146, 146, 146), (122, 122, 122), (100, 100, 100), (80, 80, 80),
                      (60, 60, 60), (40, 40, 40), (20, 20, 20)], (52, 52, 56), (70, 70, 76), "lum")),
    ("candy",   _t48([(255, 230, 240), (255, 210, 230), (255, 160, 200), (250, 120, 180),
                      (200, 120, 250), (150, 140, 255), (100, 200, 255), (90, 230, 200),
                      (255, 200, 90), (255, 150, 60), (255, 90, 120)], (60, 36, 60), (84, 54, 84), "lum")),
])}

def _msw(tile, hover, bev_l, bev_d, opn, line, nums):
    return {"tile": tile, "hover": hover, "bev_l": bev_l, "bev_d": bev_d,
            "open": opn, "line": line, "nums": nums}


CATALOG["minesweeper"] = {"cur": "flag", "items": _items([
    ("classic", _msw((52, 60, 82), (64, 74, 100), (88, 99, 128), (30, 34, 48), (33, 38, 54), (24, 28, 40), "light")),
    ("retro",   _msw((190, 190, 190), (205, 205, 205), (255, 255, 255), (120, 120, 120), (176, 176, 176), (140, 140, 140), "dark")),
    ("meadow",  _msw((70, 150, 70), (86, 170, 86), (120, 200, 110), (36, 90, 36), (150, 122, 84), (120, 96, 64), "dark")),
    ("ice",     _msw((120, 180, 220), (140, 198, 234), (200, 230, 250), (70, 120, 160), (225, 238, 248), (190, 210, 228), "dark")),
    ("desert",  _msw((210, 170, 100), (225, 186, 116), (245, 214, 150), (150, 110, 60), (236, 214, 170), (200, 176, 130), "dark")),
    ("lava",    _msw((90, 34, 30), (110, 44, 36), (160, 70, 44), (36, 12, 10), (40, 20, 20), (26, 12, 12), "light")),
    ("neon",    _msw((24, 24, 48), (34, 34, 68), (0, 200, 255), (10, 10, 20), (12, 12, 24), (0, 90, 120), "light")),
    ("wood",    _msw((150, 100, 60), (170, 116, 72), (200, 150, 100), (90, 56, 30), (210, 180, 140), (170, 140, 104), "dark")),
])}

# Aim Trainer: Fadenkreuz-Form + Farbe (None = Akzent des Themes).
CATALOG["aim"] = {"cur": "ring", "items": _items([
    ("cross",  {"shape": "cross", "col": None}),
    ("dot",    {"shape": "dot", "col": None}),
    ("circle", {"shape": "circle", "col": None}),
    ("tee",    {"shape": "tee", "col": None}),
    ("gap",    {"shape": "gap", "col": (255, 255, 255)}),
    ("neon",   {"shape": "cross", "col": (200, 80, 255)}),
    ("ice",    {"shape": "circle", "col": (150, 230, 255)}),
    ("gold",   {"shape": "ring", "col": (255, 210, 70)}),
])}

# Breakout: Schläger (None = bisherige Theme-Farben).
CATALOG["breakout"] = {"cur": "brick", "items": _items([
    ("classic", {"fill": None, "edge": None, "pat": "plain"}),
    ("wood",    {"fill": (170, 120, 70), "edge": (110, 70, 40), "pat": "wood"}),
    ("metal",   {"fill": (180, 186, 196), "edge": (110, 116, 130), "pat": "metal"}),
    ("neon",    {"fill": (20, 20, 30), "edge": (0, 240, 255), "pat": "neon"}),
    ("laser",   {"fill": (240, 60, 80), "edge": (255, 200, 200), "pat": "laser"}),
    ("lava",    {"fill": (230, 90, 30), "edge": (255, 200, 80), "pat": "lava"}),
    ("rainbow", {"fill": (255, 255, 255), "edge": (255, 255, 255), "pat": "rainbow"}),
    ("gold",    {"fill": (240, 196, 70), "edge": (255, 240, 160), "pat": "gold"}),
])}

# Flappy Bird: Vogel (Körper, Schwanz, Bauch, Flügel, Schnabel), Muster
# ("stripes" mit Streifenfarbe "alt", "shine" = Glanz) und Zubehör.
def _fly(body, tail, belly, wing, beak, pat="plain", acc="none", alt=None):
    p = {"body": body, "tail": tail, "belly": belly, "wing": wing, "beak": beak,
         "pat": pat, "acc": acc}
    if alt is not None:
        p["alt"] = alt
    return p


CATALOG["flappy"] = {"cur": "feather", "items": _items([
    ("classic",  _fly((250, 205, 60), (235, 180, 50), (255, 240, 200), (230, 180, 60), (250, 150, 40))),
    ("sky",      _fly((90, 170, 245), (60, 125, 205), (225, 242, 255), (65, 135, 215), (250, 175, 60))),
    ("cherry",   _fly((232, 72, 72), (185, 45, 50), (255, 205, 195), (200, 55, 60), (250, 190, 70))),
    ("penguin",  _fly((44, 48, 62), (30, 32, 42), (245, 245, 248), (64, 70, 88), (250, 170, 50))),
    ("flamingo", _fly((250, 140, 190), (228, 98, 158), (255, 222, 236), (238, 118, 172), (60, 50, 60), acc="bow")),
    ("parrot",   _fly((80, 195, 90), (230, 75, 60), (250, 230, 110), (60, 130, 230), (70, 66, 74))),
    ("bee",      _fly((250, 210, 60), (40, 38, 34), (252, 232, 150), (215, 232, 250), (60, 50, 40),
                      pat="stripes", acc="shades", alt=(40, 36, 30))),
    ("gold",     _fly((255, 212, 72), (220, 160, 40), (255, 246, 205), (240, 190, 60), (255, 236, 180),
                      pat="shine", acc="crown")),
])}

# Anzeige-Reihenfolge = Reihenfolge der Spiele in der Sammlung.
GAMES = ("snake", "breakout", "tetris", "flappy", "2048", "minesweeper", "aim", "trex",
         "dame", "chess", "billiard", "minigolf", "bowling", "geodash")
CATALOG = {g: CATALOG[g] for g in GAMES}

# Spiele mit Skin je Sitzplatz im lokalen Mehrspieler (sonst gilt Spieler 1).
PER_SEAT = ("snake", "tetris", "minigolf", "bowling")
# Look von Spieler 2, wenn er keinen eigenen Skin hat (Gast) oder den
# gleichen wie Spieler 1 trägt - und die Skins, die mit diesem Look
# verwechselbar wären (dann bekommt Spieler 2 stattdessen den Standard).
P2_LOOK = {
    "snake": ({"body": (90, 160, 240), "head": (160, 205, 255), "pat": "plain",
               "alt": (90, 160, 240), "mix": "shown"}, ("ocean",)),
}


# -------------------------------------------------------------------------
#  Hilfen rund um den Katalog
# -------------------------------------------------------------------------

def has_shop(game):
    return game in CATALOG


def currency(game):
    return CATALOG[game]["cur"]


def items(game):
    return CATALOG[game]["items"]


def ids(game):
    return [it["id"] for it in CATALOG[game]["items"]]


def item(game, skin_id):
    for it in CATALOG[game]["items"]:
        if it["id"] == skin_id:
            return it
    return None


def default_id(game):
    return CATALOG[game]["items"][0]["id"]


def free_ids(game):
    return [it["id"] for it in CATALOG[game]["items"] if it["price"] == 0]


# -------------------------------------------------------------------------
#  Speicher
# -------------------------------------------------------------------------

def _int(v):
    if isinstance(v, bool) or not isinstance(v, int):
        return 0
    return max(0, min(MAX_COINS, v))


def _clean_entry(game, raw):
    raw = raw if isinstance(raw, dict) else {}
    known = ids(game)
    own_raw = raw.get("own") if isinstance(raw.get("own"), list) else []
    free = free_ids(game)
    own = [s for s in known if s in free or s in own_raw]
    sel = raw.get("sel")
    if sel not in own:
        sel = known[0]
    return {"c": _int(raw.get("c")), "e": _int(raw.get("e")), "own": own, "sel": sel}


def _clean(raw):
    raw = raw if isinstance(raw, dict) else {}
    return {g: _clean_entry(g, raw[g]) for g in GAMES if g in raw}


_cache = None          # Abschnitt des AKTIVEN Profils (gereinigt)


def reset_cache():
    """Vergisst den geladenen Stand (nach einem Profilwechsel)."""
    global _cache
    _cache = None


store.on_switch(reset_cache)


def _is_guest(pid):
    import profiles
    return pid == profiles.GUEST


def load(pid=None):
    """Ganzer Abschnitt (gereinigt) des aktiven bzw. genannten Profils."""
    global _cache
    if pid is None:
        if _cache is None:
            _cache = _clean(store.load_section(SECTION))
        return _cache
    if _is_guest(pid):
        return {}
    return _clean(store.load_section(SECTION, pid))


def _save(data, pid=None):
    global _cache
    data = _clean(data)
    if pid is None:
        _cache = data
    store.save_section(SECTION, {g: dict(data[g]) for g in GAMES if g in data}, pid)


def entry(game, pid=None):
    """Eintrag eines Spiels (Standardwerte, wenn noch keiner existiert)."""
    return dict(load(pid).get(game) or _clean_entry(game, {}))


def has_entry(game, pid=None):
    return game in load(pid)


def balance(game, pid=None):
    return entry(game, pid)["c"]


def owned(game, pid=None):
    return list(entry(game, pid)["own"])


def selected(game, pid=None):
    return entry(game, pid)["sel"]


def params(game, pid=None, skin_id=None):
    """Zeichen-Parameter des gewählten (oder genannten) Skins."""
    sid = skin_id if skin_id is not None else selected(game, pid)
    it = item(game, sid) or CATALOG[game]["items"][0]
    return it["p"]


def select(game, skin_id):
    """Wählt einen eigenen Skin (aktives Profil). Rückgabe: True = gewählt."""
    data = dict(load())
    e = dict(data.get(game) or _clean_entry(game, {}))
    if skin_id not in e["own"]:
        return False
    if game in data and e["sel"] == skin_id:
        return True
    e["sel"] = skin_id
    data[game] = e
    _save(data)
    return True


def buy(game, skin_id):
    """Kauft einen Skin mit der Spielwährung und wählt ihn gleich aus.

    Rückgabe: True = gekauft (oder schon im Besitz und jetzt gewählt),
    False = zu wenig Guthaben / unbekannter Skin.
    """
    it = item(game, skin_id)
    if it is None:
        return False
    data = dict(load())
    e = dict(data.get(game) or _clean_entry(game, {}))
    if skin_id in e["own"]:
        return select(game, skin_id)
    if e["c"] < it["price"]:
        return False
    e["c"] -= it["price"]
    e["own"] = [s for s in ids(game) if s in e["own"] or s == skin_id]
    e["sel"] = skin_id
    data[game] = e
    _save(data)
    _check_achievements(data)
    return True


def book(game, amounts):
    """Schreibt verdiente Einheiten gut: {profil_id: n}. Gast/0 werden
    übersprungen; je Profil genau ein Speichern. Rückgabe: gebuchte Summe
    des aktiven Profils (für die Game-Over-Einblendung)."""
    if not has_shop(game):
        return 0
    import profiles
    active = profiles.active_id()
    shown = 0
    for pid, n in amounts.items():
        n = _int(n)
        if n <= 0 or pid is None or _is_guest(pid):
            continue
        own_cache = pid == active
        data = dict(load(None if own_cache else pid))
        e = dict(data.get(game) or _clean_entry(game, {}))
        e["c"] = min(MAX_COINS, e["c"] + n)
        e["e"] = min(MAX_COINS, e["e"] + n)
        data[game] = e
        _save(data, None if own_cache else pid)
        if own_cache:
            shown += n
    return shown


def bought_count(data=None):
    """Gekaufte (nicht kostenlose) Skins über alle Spiele."""
    data = load() if data is None else data
    n = 0
    for g, e in data.items():
        free = free_ids(g)
        n += sum(1 for s in e["own"] if s not in free)
    return n


def complete_count(data=None):
    """Spiele, in denen alle Skins gehören."""
    data = load() if data is None else data
    return sum(1 for g, e in data.items() if len(e["own"]) == len(ids(g)))


def _check_achievements(data):
    try:
        import achievements
        achievements.event("skin_first")
        achievements.event("skin_10", bought_count(data))
        full = complete_count(data)
        achievements.event("skin_full3", full)
        if full >= len(GAMES):
            achievements.event("skin_all")
    except Exception:
        pass


P2_LOOK_ID = "_p2"


def seat_skin(game, player_ids, seat=0):
    """(skin_id, params) eines Sitzplatzes im laufenden Spiel.

    Sitz 0 = aktives Profil (bzw. player_ids[0]); Sitz 1 = Profil von
    Spieler 2 (Gast -> Standard). In Spielen ohne Skin je Sitz (Brett,
    Tuch) gilt immer der Skin von Spieler 1. Trägt Spieler 2 den gleichen
    Skin wie Spieler 1 (oder ist er Gast), bekommt er den Ausweich-Look aus
    P2_LOOK (id "_p2"), sofern das Spiel einen hat.
    """
    import profiles
    active = profiles.active_id()
    p1 = player_ids[0] if player_ids and player_ids[0] else active
    s1 = selected(game, None if p1 == active else p1)
    if seat == 0 or game not in PER_SEAT:
        return s1, params(game, skin_id=s1)
    p2 = player_ids[1] if player_ids and len(player_ids) > 1 else None
    if p2 is None or _is_guest(p2):
        s2 = None
    else:
        s2 = selected(game, None if p2 == active else p2)
    look = P2_LOOK.get(game)
    if look is None:
        # Kein Ausweich-Look: Gast spielt mit dem Standard-Skin.
        sid = default_id(game) if s2 is None else s2
        return sid, params(game, skin_id=sid)
    if s2 is not None and s2 != s1:
        return s2, params(game, skin_id=s2)
    p2look, clash = look
    if s1 in clash:
        sid = default_id(game)
        return sid, params(game, skin_id=sid)
    return P2_LOOK_ID, p2look
