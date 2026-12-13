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
# Seit dem Skin-Update 2 (13.12.2026) 12 Skins je Spiel: die ersten acht
# behalten Platz und Preis, die vier neuen bilden die dritte Reihe.
PRICES = (0, 30, 60, 100, 150, 225, 325, 450, 550, 700, 850, 1000)
TREX_PRICES = (0, 0, 0, 0, 60, 150, 325, 450, 550, 700, 850, 1000)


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
    # Skin-Update 2: Raute, glühende Risse, Sterne, Zuckerstange
    ("python",  {"body": (176, 140, 80), "head": (214, 184, 120), "pat": "diamond", "alt": (84, 58, 34)}),
    ("lava",    {"body": (70, 36, 32), "head": (120, 56, 40), "pat": "lava", "alt": (255, 140, 40)}),
    ("galaxy",  {"body": (44, 32, 100), "head": (120, 96, 210), "pat": "stars", "alt": (210, 225, 255)}),
    ("candy",   {"body": (250, 244, 244), "head": (255, 214, 222), "pat": "candy", "alt": (226, 40, 64)}),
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
    # Skin-Update 2
    ("lava",   {"body": (96, 44, 36), "acc": "none", "pat": "lava", "alt": (255, 140, 40)}),
    ("ninja",  {"body": (60, 62, 76), "acc": "ninja"}),
    ("astro",  {"body": (226, 230, 238), "acc": "astro"}),
    ("pirate", {"body": (150, 120, 84), "acc": "pirate"}),
], prices=TREX_PRICES)}

CATALOG["geodash"] = {"cur": "shard", "items": _items([
    ("lama",   {"p1": (185, 242, 58), "p2": (58, 214, 242), "face": "lama"}),
    ("fire",   {"p1": (255, 120, 40), "p2": (255, 220, 60), "face": "smile"}),
    ("ice",    {"p1": (150, 230, 255), "p2": (40, 110, 220), "face": "visor"}),
    ("candy",  {"p1": (255, 110, 200), "p2": (255, 240, 250), "face": "lama"}),
    ("night",  {"p1": (120, 90, 240), "p2": (30, 240, 200), "face": "visor"}),
    ("toxic",  {"p1": (40, 200, 80), "p2": (200, 255, 60), "face": "star"}),
    ("shadow", {"p1": (70, 70, 84), "p2": (230, 60, 80), "face": "smile"}),
    ("gold",   {"p1": (255, 200, 50), "p2": (255, 250, 210), "face": "star"}),
    # Skin-Update 2
    ("robot",  {"p1": (150, 160, 175), "p2": (210, 220, 230), "face": "robot"}),
    ("cat",    {"p1": (255, 160, 60), "p2": (255, 236, 210), "face": "cat"}),
    ("neon",   {"p1": (20, 240, 220), "p2": (255, 60, 200), "face": "visor"}),
    ("rainbow", {"p1": (255, 80, 160), "p2": (255, 255, 255), "face": "smile", "fx": "rainbow"}),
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
                     (180, 90, 70), (120, 100, 90), (210, 140, 80), "wood")),
    ("metal",   _tet((150, 200, 210), (210, 200, 150), (180, 160, 200), (160, 200, 160),
                     (210, 160, 160), (150, 160, 210), (210, 180, 150), "metal")),
    ("gold",    _tet((240, 240, 250), (255, 215, 80), (205, 127, 50), (180, 220, 140),
                     (230, 120, 90), (150, 170, 220), (255, 180, 60), "glass")),
    # Skin-Update 2
    ("candy",   _tet((110, 220, 255), (255, 228, 90), (226, 120, 255), (110, 240, 150),
                     (255, 104, 140), (124, 146, 255), (255, 168, 84), "jelly")),
    ("stone",   _tet((150, 170, 182), (192, 180, 140), (170, 150, 172), (150, 176, 140),
                     (186, 144, 134), (140, 150, 176), (190, 160, 128), "stone")),
    ("ocean",   _tet((90, 220, 240), (240, 226, 170), (120, 140, 240), (80, 210, 170),
                     (240, 128, 118), (40, 110, 200), (250, 170, 110), "bubble")),
    ("lava",    _tet((255, 200, 80), (255, 230, 120), (255, 120, 60), (240, 160, 40),
                     (230, 60, 40), (200, 80, 60), (255, 150, 50), "ember")),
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
    # Skin-Update 2
    ("basket",  {"ball": (240, 120, 40), "rim": (60, 30, 20), "pat": "basket", "trail": "tint"}),
    ("planet",  {"ball": (120, 110, 220), "rim": (230, 200, 120), "pat": "planet", "trail": "tint"}),
    ("disco",   {"ball": (200, 206, 220), "rim": (110, 116, 130), "pat": "disco", "trail": "rainbow"}),
    ("moon",    {"ball": (210, 210, 200), "rim": (130, 130, 124), "pat": "moon", "trail": "tint"}),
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
    # Skin-Update 2
    ("earth",   {"ball": (40, 100, 200), "hi": (150, 200, 255), "hole": (10, 30, 70), "pat": "earth", "pc": (60, 160, 70)}),
    ("candy",   {"ball": (250, 250, 250), "hi": (255, 255, 255), "hole": (120, 20, 30), "pat": "candy", "pc": (220, 40, 60)}),
    ("neon",    {"ball": (20, 20, 34), "hi": (90, 90, 140), "hole": (0, 0, 0), "pat": "neon", "pc": (0, 240, 220)}),
    ("pearl",   {"ball": (236, 230, 220), "hi": (255, 255, 255), "hole": (120, 110, 100), "pat": "pearl", "pc": (255, 210, 230)}),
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
    # Skin-Update 2
    ("red",    {"cloth": (170, 40, 40), "cloth_d": (140, 30, 30), "rail": (60, 36, 28), "rail_hi": (96, 62, 44), "stick": (226, 200, 150), "stick_d": (160, 130, 90)}),
    ("neon",   {"cloth": (24, 22, 48), "cloth_d": (0, 200, 255), "rail": (30, 30, 44), "rail_hi": (255, 40, 180), "stick": (0, 230, 255), "stick_d": (255, 40, 180)}),
    ("galaxy", {"cloth": (30, 20, 70), "cloth_d": (210, 200, 255), "rail": (20, 16, 40), "rail_hi": (130, 100, 220), "stick": (200, 190, 255), "stick_d": (110, 90, 200)}),
    ("royal",  {"cloth": (30, 50, 140), "cloth_d": (24, 40, 116), "rail": (70, 30, 60), "rail_hi": (220, 180, 80), "stick": (240, 220, 160), "stick_d": (190, 150, 60)}),
])}

def _chs(light, dark, plate, coord, white, black, tex="plain"):
    return {"light": light, "dark": dark, "plate": plate, "coord": coord,
            "white": white, "black": black, "tex": tex}


CATALOG["chess"] = {"cur": "pawn", "items": _items([
    ("wood",       _chs((236, 222, 196), (160, 122, 90), (44, 36, 31), (214, 198, 172), (248, 246, 240), (40, 36, 44), "wood")),
    ("marble",     _chs((232, 232, 236), (150, 154, 166), (60, 62, 70), (220, 222, 230), (255, 255, 255), (54, 56, 66), "marble")),
    ("tournament", _chs((238, 238, 210), (118, 150, 86), (40, 52, 32), (220, 230, 200), (248, 246, 240), (40, 36, 44))),
    ("blue",       _chs((222, 230, 240), (92, 130, 180), (30, 40, 60), (200, 214, 236), (248, 248, 252), (36, 40, 56), "gloss")),
    ("night",      _chs((96, 102, 128), (50, 54, 74), (20, 22, 30), (150, 156, 180), (232, 234, 246), (22, 22, 30))),
    ("rose",       _chs((250, 226, 230), (214, 140, 160), (70, 40, 50), (250, 214, 220), (255, 250, 250), (70, 30, 50), "gloss")),
    ("ice",        _chs((236, 246, 252), (140, 190, 220), (40, 70, 96), (210, 230, 246), (255, 255, 255), (30, 50, 80), "frost")),
    ("ebony",      _chs((240, 220, 160), (70, 54, 46), (24, 18, 14), (220, 190, 120), (255, 236, 170), (30, 24, 22), "wood")),
    # Skin-Update 2
    ("walnut",     _chs((226, 196, 150), (110, 74, 46), (40, 26, 16), (200, 170, 120), (250, 240, 220), (50, 32, 24), "wood")),
    ("emerald",    _chs((220, 240, 226), (40, 130, 90), (16, 50, 36), (180, 220, 196), (250, 252, 248), (24, 44, 36), "marble")),
    ("coral",      _chs((255, 232, 220), (240, 128, 110), (90, 40, 40), (255, 210, 196), (255, 252, 250), (80, 30, 40), "gloss")),
    ("glass",      _chs((220, 236, 248), (120, 160, 200), (30, 44, 64), (200, 220, 240), (255, 255, 255), (40, 50, 70), "frost")),
])}

def _dam(light, dark, plate, p0, p0_hi, p1, p1_hi, king, tex="plain"):
    return {"light": light, "dark": dark, "plate": plate, "p0": p0, "p0_hi": p0_hi,
            "p1": p1, "p1_hi": p1_hi, "king": king, "tex": tex}


CATALOG["dame"] = {"cur": "crown", "items": _items([
    ("wood",   _dam((222, 196, 150), (120, 84, 52), (40, 28, 20), (236, 230, 214), (255, 255, 250), (188, 60, 60), (232, 120, 120), (245, 205, 90), "wood")),
    ("bw",     _dam((230, 230, 230), (70, 70, 76), (30, 30, 34), (250, 250, 250), (255, 255, 255), (30, 30, 36), (90, 90, 100), (245, 205, 90))),
    ("marble", _dam((226, 226, 232), (130, 134, 148), (50, 52, 60), (240, 236, 226), (255, 255, 255), (60, 64, 80), (120, 126, 150), (245, 205, 90), "marble")),
    ("green",  _dam((230, 236, 200), (90, 130, 80), (30, 44, 26), (245, 240, 220), (255, 255, 250), (40, 90, 50), (90, 160, 100), (245, 205, 90))),
    ("blue",   _dam((220, 230, 244), (70, 100, 160), (24, 34, 56), (245, 245, 250), (255, 255, 255), (230, 120, 40), (255, 180, 110), (245, 205, 90))),
    ("amber",  _dam((240, 214, 160), (170, 110, 40), (60, 36, 14), (255, 236, 200), (255, 250, 235), (120, 40, 20), (180, 90, 60), (255, 230, 120), "wood")),
    ("neon",   _dam((40, 40, 60), (20, 20, 34), (10, 10, 20), (0, 230, 255), (150, 250, 255), (255, 40, 180), (255, 150, 220), (255, 255, 120), "neon")),
    ("gold",   _dam((240, 226, 190), (110, 80, 40), (30, 20, 10), (255, 224, 120), (255, 246, 200), (90, 90, 100), (170, 170, 184), (255, 255, 255), "marble")),
    # Skin-Update 2
    ("candy",  _dam((255, 228, 236), (240, 150, 180), (120, 50, 80), (255, 250, 250), (255, 255, 255), (110, 200, 240), (190, 235, 255), (255, 220, 90), "candy")),
    ("stone",  _dam((196, 192, 184), (110, 108, 104), (50, 48, 46), (230, 226, 216), (255, 252, 245), (60, 62, 70), (120, 124, 136), (245, 205, 90), "stone")),
    ("ice",    _dam((230, 244, 252), (130, 180, 215), (30, 60, 90), (250, 254, 255), (255, 255, 255), (40, 90, 150), (110, 170, 230), (200, 240, 255), "ice")),
    ("royal",  _dam((236, 224, 246), (96, 56, 140), (40, 20, 60), (250, 236, 180), (255, 250, 220), (130, 40, 80), (200, 90, 130), (255, 214, 70), "marble")),
])}

# 2048: Farben der Kacheln 2 ... 2048 (ab 4096 wie bisher), Brett, leere Zelle,
# Ziffernfarbe: "classic" (dunkel bis 4 wie bisher) oder "lum" (dunkel auf
# hellen Kacheln, Helligkeit 299r+587g+114b > 160000).
def _t48(tiles, board, empty, text, style="soft"):
    return {"tiles": tiles, "board": board, "empty": empty, "text": text, "style": style}


CATALOG["2048"] = {"cur": "tile", "items": _items([
    ("classic", _t48([(238, 228, 218), (237, 224, 200), (242, 177, 121), (245, 149, 99),
                      (246, 124, 95), (246, 94, 59), (237, 207, 114), (237, 204, 97),
                      (237, 200, 80), (237, 197, 63), (237, 194, 46)], (40, 44, 58), (55, 60, 78), "classic")),
    ("ocean",   _t48([(220, 236, 246), (200, 226, 244), (150, 206, 240), (110, 186, 236),
                      (80, 160, 226), (60, 130, 210), (80, 200, 200), (60, 180, 180),
                      (40, 160, 170), (30, 140, 160), (20, 110, 150)], (24, 40, 62), (36, 56, 84), "lum", "gloss")),
    ("forest",  _t48([(226, 238, 214), (208, 228, 190), (170, 210, 140), (140, 196, 110),
                      (110, 176, 90), (86, 150, 70), (200, 190, 90), (180, 170, 70),
                      (150, 150, 60), (120, 130, 50), (90, 110, 40)], (30, 44, 30), (44, 62, 42), "lum")),
    ("sunset",  _t48([(255, 236, 214), (255, 220, 190), (255, 186, 130), (255, 160, 110),
                      (250, 130, 100), (240, 100, 110), (220, 90, 140), (190, 80, 160),
                      (160, 70, 170), (120, 60, 170), (90, 50, 160)], (48, 30, 48), (66, 44, 66), "lum")),
    ("neon",    _t48([(70, 70, 110), (90, 80, 140), (0, 200, 255), (0, 230, 170),
                      (120, 240, 60), (255, 230, 0), (255, 140, 0), (255, 60, 100),
                      (255, 0, 200), (180, 60, 255), (250, 250, 255)], (14, 14, 26), (30, 30, 50), "lum", "gloss")),
    ("pastel",  _t48([(250, 240, 245), (240, 230, 250), (220, 236, 250), (210, 244, 230),
                      (250, 236, 200), (250, 210, 210), (230, 200, 240), (200, 220, 250),
                      (190, 240, 220), (250, 220, 170), (250, 190, 200)], (70, 66, 86), (96, 92, 114), "lum")),
    ("mono",    _t48([(240, 240, 240), (220, 220, 220), (196, 196, 196), (170, 170, 170),
                      (146, 146, 146), (122, 122, 122), (100, 100, 100), (80, 80, 80),
                      (60, 60, 60), (40, 40, 40), (20, 20, 20)], (52, 52, 56), (70, 70, 76), "lum", "pixel")),
    ("candy",   _t48([(255, 230, 240), (255, 210, 230), (255, 160, 200), (250, 120, 180),
                      (200, 120, 250), (150, 140, 255), (100, 200, 255), (90, 230, 200),
                      (255, 200, 90), (255, 150, 60), (255, 90, 120)], (60, 36, 60), (84, 54, 84), "lum", "gloss")),
    # Skin-Update 2
    ("lava",    _t48([(120, 40, 30), (150, 50, 30), (180, 60, 30), (205, 75, 30),
                      (225, 95, 30), (240, 120, 30), (250, 145, 40), (255, 170, 50),
                      (255, 195, 70), (255, 220, 100), (255, 240, 150)], (34, 16, 14), (52, 26, 22), "lum", "ember")),
    ("galaxy",  _t48([(60, 50, 110), (70, 60, 140), (80, 80, 170), (70, 110, 200),
                      (60, 150, 220), (90, 190, 230), (150, 120, 240), (190, 100, 230),
                      (230, 90, 200), (250, 120, 170), (255, 200, 120)], (12, 10, 30), (26, 22, 52), "lum", "stars")),
    ("retro",   _t48([(224, 248, 208), (200, 232, 170), (176, 216, 140), (155, 200, 110),
                      (136, 184, 80), (118, 166, 60), (100, 146, 50), (80, 124, 44),
                      (60, 100, 40), (44, 80, 36), (28, 60, 30)], (20, 40, 20), (40, 64, 36), "lum", "pixel")),
    ("wood",    _t48([(238, 214, 170), (228, 196, 146), (216, 178, 124), (204, 160, 104),
                      (190, 142, 88), (176, 124, 72), (160, 108, 60), (142, 92, 50),
                      (124, 78, 42), (106, 64, 34), (88, 52, 28)], (54, 36, 24), (74, 52, 36), "lum", "wood")),
])}

def _msw(tile, hover, bev_l, bev_d, opn, line, nums, tex="plain"):
    return {"tile": tile, "hover": hover, "bev_l": bev_l, "bev_d": bev_d,
            "open": opn, "line": line, "nums": nums, "tex": tex}


CATALOG["minesweeper"] = {"cur": "flag", "items": _items([
    ("classic", _msw((52, 60, 82), (64, 74, 100), (88, 99, 128), (30, 34, 48), (33, 38, 54), (24, 28, 40), "light", "soft")),
    ("retro",   _msw((190, 190, 190), (205, 205, 205), (255, 255, 255), (120, 120, 120), (176, 176, 176), (140, 140, 140), "dark", "retro")),
    ("meadow",  _msw((70, 150, 70), (86, 170, 86), (120, 200, 110), (36, 90, 36), (150, 122, 84), (120, 96, 64), "dark", "grass")),
    ("ice",     _msw((120, 180, 220), (140, 198, 234), (200, 230, 250), (70, 120, 160), (225, 238, 248), (190, 210, 228), "dark", "ice")),
    ("desert",  _msw((210, 170, 100), (225, 186, 116), (245, 214, 150), (150, 110, 60), (236, 214, 170), (200, 176, 130), "dark", "sand")),
    ("lava",    _msw((90, 34, 30), (110, 44, 36), (160, 70, 44), (36, 12, 10), (40, 20, 20), (26, 12, 12), "light", "lava")),
    ("neon",    _msw((24, 24, 48), (34, 34, 68), (0, 200, 255), (10, 10, 20), (12, 12, 24), (0, 90, 120), "light", "neon")),
    ("wood",    _msw((150, 100, 60), (170, 116, 72), (200, 150, 100), (90, 56, 30), (210, 180, 140), (170, 140, 104), "dark", "wood")),
    # Skin-Update 2
    ("candy",   _msw((240, 150, 190), (250, 170, 205), (255, 220, 235), (190, 90, 130), (255, 240, 246), (235, 200, 215), "dark", "candy")),
    ("space",   _msw((30, 30, 64), (40, 40, 84), (90, 90, 160), (12, 12, 30), (14, 14, 30), (34, 34, 60), "light", "stars")),
    ("ocean",   _msw((40, 110, 170), (54, 128, 190), (110, 180, 230), (20, 60, 100), (210, 236, 246), (170, 206, 226), "dark", "wave")),
    ("stone",   _msw((128, 128, 134), (142, 142, 148), (178, 178, 184), (74, 74, 80), (200, 196, 188), (166, 162, 154), "dark", "stone")),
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
    # Skin-Update 2
    ("sniper",  {"shape": "sniper", "col": (120, 255, 140)}),
    ("star",    {"shape": "star", "col": (255, 236, 110)}),
    ("chevron", {"shape": "chevron", "col": (255, 120, 90)}),
    ("rainbow", {"shape": "cross", "col": None, "fx": "rainbow"}),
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
    # Skin-Update 2
    ("candy",   {"fill": (250, 244, 244), "edge": (222, 44, 70), "pat": "candy"}),
    ("ice",     {"fill": (150, 210, 245), "edge": (240, 252, 255), "pat": "ice"}),
    ("circuit", {"fill": (24, 112, 64), "edge": (214, 174, 70), "pat": "circuit"}),
    ("galaxy",  {"fill": (28, 20, 64), "edge": (190, 150, 255), "pat": "galaxy"}),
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
    # Skin-Update 2
    ("owl",      _fly((150, 110, 70), (110, 80, 50), (235, 215, 180), (120, 88, 58), (240, 180, 60), acc="tufts")),
    ("phoenix",  _fly((240, 90, 40), (255, 170, 40), (255, 220, 120), (215, 60, 30), (255, 226, 120),
                      pat="flame", acc="crest", alt=(255, 240, 150))),
    ("robot",    _fly((170, 180, 196), (120, 130, 150), (212, 220, 230), (130, 140, 160), (250, 170, 60),
                      pat="bolts", acc="antenna")),
    ("crow",     _fly((52, 52, 64), (34, 34, 44), (92, 92, 110), (70, 70, 86), (240, 190, 70), acc="tophat")),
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
