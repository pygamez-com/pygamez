# -*- coding: utf-8 -*-
"""Headless-Audit der Skin-Shops (skins.py, skinshop.py, Game.earn/book_coins).

Geprüft wird:

Katalog   (1) 14 Shop-Spiele in Sammlungs-Reihenfolge, je 8 oder 12 Skins
              (Skin-Update 2) mit eindeutigen Ids, Preisstufen PRICES[:n]
              (T-Rex: TREX_PRICES mit 4 Gratis-Altfarben),
              erster Skin gratis, 13 verschiedene Währungen; jede Spielklasse
              mit Shop hat skin_preview, kein anderes Spiel hat einen Shop.
Daten     (2) _clean ist streng (bool/negativ/zu groß/unbekannte Ids/sel ohne
              Besitz/fremde Spiele), Gratis-Skins gehören immer, Reihenfolge
              = Katalog; buy/select/book inkl. Gast, zweites Profil, Kappe.
Spiel     (3) Game.earn puffert (Gast/Menü/Sitz 2 im Einzelspieler verdienen
              nichts), book_coins bucht genau einmal; seat_skin mit
              Ausweich-Look (Snake) und Standard für den Gast;
              replay_use_skins (alte Aufnahmen = Standard).
          (4) Verdienst-Hooks: jedes der 14 Spiele ruft earn(); Minesweeper
              (Sieg je Stufe), Aim (10 Treffer, Genauigkeit), Breakout
              (10 Steine, Goldstein, Level) dynamisch.
Erfolge   (5) skin_first / skin_10 / skin_full3 / skin_all schalten passend
              frei; 278 Erfolge insgesamt.
Anzeige   (6) skin_preview aller Skins in drei Größen (zeichnet etwas,
              wirft nie); ShopScreen in 5 Auflösungen x 14 Sprachen,
              Kaufen/Auswählen/zu-wenig per Tastatur, Esc schließt;
              Vorspiel-Screen hat den Shop-Knopf genau bei den 14 Spielen.
Texte     (7) alle Shop-Schlüssel (pregame.shop, shop.*, cur.*, skin.*.*,
              ach.skin_*) in allen 14 Sprachen, Platzhalter vorhanden,
              kein Wortfilter-Fehlalarm.

Aufruf aus dem Repo-Root:  python tests/audit_skins.py
Exit-Code 0 = alle Prüfungen bestanden.
"""
import json
import os
import re
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
os.chdir(REPO)

import pygame
pygame.init()
pygame.display.set_mode((640, 480))

import store
store._DIR = tempfile.mkdtemp(prefix="pgz-audit-skins-")
store._PATH = os.path.join(store._DIR, "mem.json")
store._LEGACY_HS_PATH = os.path.join(store._DIR, "highscores.json")
import replay
replay._PATH = os.path.join(store._DIR, "replay.json")
import settings as settings_mod
settings_mod.save_settings = lambda s: None
import i18n
i18n.init()
import ui
import swear
import profiles
import achievements
import skins
import skinshop
import menu
from game_base import Game, InputEvent
from games import ALL_GAMES

GS = json.loads(json.dumps(settings_mod.DEFAULTS))
FAILS = []
RES = ((480, 360), (640, 480), (800, 600), (960, 720), (1280, 960))
LANGS = [e[0] if isinstance(e, (tuple, list)) else e for e in i18n.AVAILABLE]
CLS = {c.highscore_key: c for c in ALL_GAMES}
EXPECTED = ("snake", "breakout", "tetris", "flappy", "2048", "minesweeper", "aim", "trex",
            "dame", "chess", "billiard", "minigolf", "bowling", "geodash")


def check(ok, label, detail=""):
    print("  %-4s %s%s" % ("OK" if ok else "FAIL", label,
                           ("  -> " + str(detail)) if detail and not ok else ""))
    if not ok:
        FAILS.append(label)
    return ok


def fresh():
    """Leerer Speicher (nur das Standard-Profil)."""
    for f in os.listdir(store._DIR):
        try:
            os.remove(os.path.join(store._DIR, f))
        except OSError:
            pass
    skins.reset_cache()
    achievements.reset_cache()
    for fn in getattr(store, "_switch_callbacks", []):
        try:
            fn()
        except Exception:
            pass


class FakeApp:
    def __init__(self):
        self.settings = json.loads(json.dumps(GS))
        self.shown = []
        self.closed = 0

    def show_screen(self, scr):
        self.shown.append(scr)

    def back_to_menu(self):
        self.closed += 1


def make(key, mode="single", w=640, h=480):
    surf = pygame.Surface((w, h))
    g = CLS[key](surf, w, h, mode, json.loads(json.dumps(GS)))
    return g, surf


# ===========================================================================
print("\n== (1) Katalog")
check(skins.GAMES == EXPECTED, "14 Shop-Spiele in Sammlungs-Reihenfolge", skins.GAMES)
check(list(skins.CATALOG) == list(EXPECTED), "CATALOG-Reihenfolge = GAMES")
curs = [skins.currency(g) for g in skins.GAMES]
check(len(set(curs)) == 14, "14 verschiedene Währungen", curs)
for g in skins.GAMES:
    its = skins.items(g)
    ids = [it["id"] for it in its]
    prices = tuple(it["price"] for it in its)
    n = len(its)
    want = (skins.TREX_PRICES if g == "trex" else skins.PRICES)[:n]
    ok = (n in (8, 12) and len(set(ids)) == n and prices == want
          and all(re.fullmatch(r"[a-z0-9]+", s) for s in ids)
          and isinstance(its[0]["p"], dict))
    check(ok, "Katalog %s: %d Skins, Preise, Ids" % (g, n), (ids, prices))
    check(g in CLS and callable(getattr(CLS[g], "skin_preview", None)),
          "Spielklasse %s hat skin_preview" % g)
others = [c.highscore_key for c in ALL_GAMES if skins.has_shop(c.highscore_key)]
check(sorted(others) == sorted(EXPECTED), "nur die 14 Spiele haben einen Shop", others)
for cur in curs:
    s = pygame.Surface((40, 40), pygame.SRCALPHA)
    skinshop.draw_currency(s, 20, 20, 14, cur)
    check(pygame.mask.from_surface(s).count() > 40, "Währungssymbol %s zeichnet" % cur)

# ===========================================================================
print("\n== (2) Daten")
fresh()
raw = {
    "snake": {"c": True, "e": -5, "own": ["coral", "nope", 3], "sel": "nope"},
    "trex": {"c": 10 ** 12, "e": "x", "own": "bad", "sel": "gold"},
    "nogame": {"c": 5},
    "tetris": "kaputt",
}
cl = skins._clean(raw)
check(list(cl) == ["snake", "tetris", "trex"], "fremde Spiele fliegen raus, Reihenfolge = Katalog", list(cl))
check(cl["snake"] == {"c": 0, "e": 0, "own": ["classic", "coral"], "sel": "classic"},
      "bool/negativ -> 0, unbekannte Ids weg, sel ohne Besitz -> Standard", cl["snake"])
check(cl["trex"]["c"] == skins.MAX_COINS and cl["trex"]["own"] == ["grey", "green", "orange", "blue"]
      and cl["trex"]["sel"] == "grey", "Kappe MAX_COINS, T-Rex-Gratisfarben gehören immer", cl["trex"])
check(cl["tetris"]["own"] == ["classic"] and cl["tetris"]["c"] == 0, "kaputter Eintrag -> Standard")

P1 = profiles.active_id()
check(skins.balance("snake") == 0 and not skins.has_entry("snake"), "leerer Start")
check(not skins.buy("snake", "coral") and not skins.has_entry("snake"), "zu wenig -> nichts gespeichert")
check(skins.book("snake", {P1: 100}) == 100 and skins.balance("snake") == 100, "book schreibt gut")
check(skins.buy("snake", "coral") and skins.balance("snake") == 70
      and skins.selected("snake") == "coral", "buy zieht ab und wählt aus")
check(skins.buy("snake", "coral") and skins.balance("snake") == 70, "schon im Besitz -> nur auswählen")
check(skins.select("snake", "classic") and not skins.select("snake", "gold")
      and skins.selected("snake") == "classic", "select nur eigene Skins")
check(not skins.buy("snake", "doesnotexist"), "unbekannter Skin -> False")
check(skins.book("snake", {profiles.GUEST: 50, None: 9}) == 0 and skins.balance("snake") == 70,
      "Gast/None verdienen nichts")
skins.reset_cache()
disk = store.load_section(skins.SECTION)
check(disk.get("snake") == {"c": 70, "e": 100, "own": ["classic", "coral"], "sel": "classic"},
      "Rundlauf über mem.json", disk)
P2, err = profiles.create("Zwei")
if P2:
    shown = skins.book("snake", {P1: 5, P2: 40})
    check(shown == 5 and skins.balance("snake") == 75 and skins.balance("snake", P2) == 40,
          "zweites Profil bekommt eigenes Guthaben, Anzeige nur aktives", (shown, skins.balance("snake", P2)))
    check(skins.load(P2).get("snake", {}).get("c") == 40 and skins.load()["snake"]["c"] == 75,
          "Cache des aktiven Profils unberührt")
else:
    check(False, "zweites Profil anlegen", err)
skins.book("snake", {P1: skins.MAX_COINS})
check(skins.balance("snake") == skins.MAX_COINS, "Guthaben-Kappe beim Buchen")

# ===========================================================================
print("\n== (3) Spiel: earn / book_coins / Sitzplätze / Replays")
fresh()
g, _ = make("snake", "multi")
g.player_ids = [None, profiles.GUEST]
g.earn(4, 0)
g.earn(3, 1)
g.earn(0, 0)
g.earn(-2, 0)
g.earn(1, 2)
check(g.coins_pending(0) == 4 and g.coins_pending(1) == 3, "earn puffert je Sitz")
check(g.book_coins() == 4 and skins.balance("snake") == 4, "book_coins: Gast bekommt nichts")
check(g.book_coins() == 0 and skins.balance("snake") == 4, "book_coins bucht genau einmal")
check(g.skin_id(1) == skins.P2_LOOK_ID, "Snake-Gast -> Ausweich-Look", g.skin_id(1))
g1, _ = make("snake", "single")
g1.earn(5, 1)
check(g1.coins_pending(1) == 0, "Sitz 2 im Einzelspieler verdient nichts")
gm, _ = make("snake", "single")
gm.is_menu = True
gm.earn(5, 0)
check(gm.coins_pending(0) == 0, "Menü-Hintergrund verdient nichts")
skins.book("snake", {P1: 500})
skins.buy("snake", "ocean")
g, _ = make("snake", "multi")
g.player_ids = [None, profiles.GUEST]
check(g.skin_id(0) == "ocean" and g.skin_id(1) == "classic",
      "verwechselbarer P1-Skin -> Gast bekommt Standard", (g.skin_id(0), g.skin_id(1)))
skins.book("tetris", {P1: 500})
skins.buy("tetris", "neon")
g, _ = make("tetris", "multi")
g.player_ids = [None, profiles.GUEST]
check(g.skin_id(0) == "neon" and g.skin_id(1) == "classic", "Tetris je Sitz, Gast = Standard")
g, _ = make("chess", "multi")
g.player_ids = [None, profiles.GUEST]
check(g.skin_id(1) == g.skin_id(0), "Brett-Spiele: immer Skin von Spieler 1")
g, _ = make("snake", "single")
g.replay_use_skins({"meta": {}})
check(g.skin_id(0) == "classic", "alte Aufnahme ohne sk -> Standard")
g.replay_use_skins({"meta": {"sk": ["gold", "_p2"]}})
check(g.skin_id(0) == "gold" and g.skin_id(1) == "_p2", "Aufnahme mit sk -> aufgenommene Skins")
g.replay_use_skins({"meta": {"sk": ["nonsense", 5]}})
check(g.skin_id(0) == "classic", "unbekannte sk-Ids -> Standard")
check(g.replay_skin_ids() == ["classic"], "replay_skin_ids Einzelspieler", g.replay_skin_ids())

# ===========================================================================
print("\n== (4) Verdienst-Hooks")
FILES = {"snake": "snake", "breakout": "breakout", "tetris": "tetris", "flappy": "flappy", "2048": "game2048",
         "minesweeper": "minesweeper", "aim": "aimtrainer", "trex": "trexrunner",
         "dame": "dame", "chess": "chess", "billiard": "billiard", "minigolf": "minigolf",
         "bowling": "bowling", "geodash": "geodash"}
for k, f in FILES.items():
    src = open(os.path.join(REPO, "games", f + ".py"), encoding="utf-8").read()
    check(".earn(" in src, "games/%s.py ruft earn()" % f)
main_src = open(os.path.join(REPO, "main.py"), encoding="utf-8").read()
check("book_coins()" in main_src, "main.py bucht über book_coins()")

fresh()
import games.minesweeper as ms
for i, (preset, *_rest) in enumerate(ms.PRESETS):
    g, _ = make("minesweeper")
    g.preset_index = i
    g._start_play()
    g._click_cell((1, 1))
    for c in list(g.numbers):
        if c not in g.revealed and not g.game_over:
            g._reveal(c)
    check(g.won and g.coins_pending() == ms.EARN_WIN[preset],
          "Minesweeper-Sieg %s -> %d Fahnen" % (preset, ms.EARN_WIN[preset]), g.coins_pending())
g, _ = make("minesweeper")
g._start_play()
g._click_cell((1, 1))
mine = next(iter(g.mines))
g._reveal(mine)
check(g.game_over and not g.won and g.coins_pending() == 0, "Minesweeper-Niederlage -> nichts")

g, _ = make("aim", "precision")
g._start_run()
tg = g.targets[0]
for i in range(19):
    g.shots += 1
    g._register_hit(tg, (0.0, 1.6, 10.0), 10.0)
check(g.coins_pending() == 1, "Aim: 1 Ring je 10 Treffer", g.coins_pending())
g.shots += 6          # 19/25 = 76 %
g._finish_run()
check(g.coins_pending() == 1, "Aim: unter 80 % kein Genauigkeits-Bonus", g.coins_pending())
g, _ = make("aim", "precision")
g._start_run()
for i in range(20):
    g.shots += 1
    g._register_hit(g.targets[0], (0.0, 1.6, 10.0), 10.0)
g.shots += 5          # 20/25 = 80 %
g._finish_run()
check(g.coins_pending() == 2 + 3, "Aim: ab 80 % (>= 20 Schüsse) +3", g.coins_pending())

import games.breakout as bo
g, _ = make("breakout")
g._start_run()
for b in [b for b in g.bricks if b.breakable][:20]:
    b.kind = bo.Brick.NORMAL
    g.bricks.remove(b)
    g._pop_brick(b, chain=False)
check(g.coins_pending() == 2, "Breakout: 1 Stein je 10 Steine", g.coins_pending())
gold = [b for b in g.bricks if b.breakable][0]
gold.kind = bo.Brick.GOLD
g.bricks.remove(gold)
g._pop_brick(gold, chain=False)
check(g.coins_pending() == 2 + 3, "Breakout: Goldstein +3", g.coins_pending())
g.bricks = [b for b in g.bricks if not b.breakable]
g.ball_hängt = False
g.update(1 / 60)
check(g.coins_pending() >= 2 + 3 + 5, "Breakout: Level geschafft +5", g.coins_pending())

import games.flappy as fb
g, _ = make("flappy")
g._new_game()
for _ in range(7):
    g.pipes = [dict(x=g.bird_x - g.pipe_w, gy=g.height * 0.5, gap=g.height * 0.3, passed=False)]
    g._move_pipes(0.0)
check(g.coins_pending() == 2, "Flappy Bird: 1 Feder je 3 Röhren", g.coins_pending())
g.pipes = []
g.bird_y = g.height * 0.4
g.pickups = [dict(x=g.bird_x, y=g.bird_y, kind="coin", taken=False)]
g._collisions()
check(g.coins_pending() == 3, "Flappy Bird: Münze +1", g.coins_pending())
g.score = 26
g._finish()
check(g.coins_pending() == 3 + fb.EARN_MEDAL["silber"], "Flappy Bird: Silber-Medaille +4", g.coins_pending())

# ===========================================================================
print("\n== (5) Erfolge")
fresh()
check(len(achievements.all_defs()) == 278, "278 Erfolge", len(achievements.all_defs()))
for aid in ("skin_first", "skin_10", "skin_full3", "skin_all"):
    check(achievements.by_id(aid) is not None, "Erfolg %s definiert" % aid)
skins.book("2048", {P1: 100})
skins.buy("2048", "ocean")
u = achievements.unlocked()
check("skin_first" in u and "skin_10" not in u, "erster Kauf -> skin_first")
for g in skins.GAMES[:3]:
    skins.book(g, {P1: 5000})
    for it in skins.items(g):
        skins.buy(g, it["id"])
u = achievements.unlocked()
check("skin_10" in u and "skin_full3" in u and "skin_all" not in u,
      "10 Käufe / 3 volle Shops", sorted(k for k in u if k.startswith("skin")))
for g in skins.GAMES:
    skins.book(g, {P1: 5000})
    for it in skins.items(g):
        skins.buy(g, it["id"])
check("skin_all" in achievements.unlocked(), "alle Shops komplett -> skin_all")
ALL_SKINS = sum(len(skins.items(g)) for g in skins.GAMES)
check(skins.complete_count() == 14 and skins.bought_count() == ALL_SKINS - 14 - 3,
      "Zähler bought/complete", (skins.bought_count(), skins.complete_count()))

# ===========================================================================
print("\n== (6) Anzeige")
bad = []
for g in skins.GAMES:
    cls = CLS[g]
    for it in skins.items(g):
        for (w, h) in ((60, 44), (110, 80), (220, 160)):
            s = pygame.Surface((w + 20, h + 20))
            s.fill((10, 200, 10))
            r = pygame.Rect(10, 10, w, h)
            try:
                cls.skin_preview(s, r, it["p"], 1.3)
            except Exception as exc:
                bad.append("%s/%s %dx%d: %r" % (g, it["id"], w, h, exc))
                continue
            changed = pygame.mask.from_threshold(s, (10, 200, 10), (1, 1, 1, 255)).count()
            if (w + 20) * (h + 20) - changed < 30:
                bad.append("%s/%s %dx%d leer" % (g, it["id"], w, h))
check(not bad, "skin_preview: %d Skins x 3 Größen" % ALL_SKINS, bad[:6])

fresh()
bad = []
for lang in LANGS:
    i18n.set_language(lang, persist=False)
    for (w, h) in RES:
        for g in ("snake", "chess", "minesweeper", "breakout"):
            app = FakeApp()
            try:
                surf = pygame.Surface((w, h))
                scr = skinshop.ShopScreen(surf, w, h, app, CLS[g])
                scr.update(0.1)
                scr.draw()
            except Exception as exc:
                bad.append("%s %dx%d %s: %r" % (lang, w, h, g, exc))
i18n.set_language("de", persist=False)
check(not bad, "ShopScreen: 14 Sprachen x 5 Auflösungen", bad[:5])

fresh()
app = FakeApp()
closed = []
surf = pygame.Surface((640, 480))
scr = skinshop.ShopScreen(surf, 640, 480, app, CLS["minesweeper"], on_close=lambda: closed.append(1))
scr.handle_event(InputEvent(InputEvent.KEYDOWN, key="Right"))
check(scr.cursor == 1, "Pfeil rechts bewegt den Cursor", scr.cursor)
scr.handle_event(InputEvent(InputEvent.KEYDOWN, key="Return"))
scr.update(0.1)
scr.draw()
check(not skins.has_entry("minesweeper") or "retro" not in skins.owned("minesweeper"),
      "Enter ohne Guthaben kauft nichts")
skins.book("minesweeper", {P1: 30})
scr.handle_event(InputEvent(InputEvent.KEYDOWN, key="Return"))
check("retro" in skins.owned("minesweeper") and skins.balance("minesweeper") == 0
      and skins.selected("minesweeper") == "retro", "Enter kauft und wählt aus")
scr.handle_event(InputEvent(InputEvent.KEYDOWN, key="Left"))
scr.handle_event(InputEvent(InputEvent.KEYDOWN, key="Return"))
check(skins.selected("minesweeper") == "classic", "Enter auf eigenem Skin wählt aus")
scr.handle_event(InputEvent(InputEvent.KEYDOWN, key="Escape"))
check(closed == [1], "Esc schließt den Shop", closed)

shop_label = i18n.t("pregame.shop")
wrong = []
for cls in ALL_GAMES:
    app = FakeApp()
    try:
        pg = menu.PreGameScreen(pygame.Surface((640, 480)), 640, 480, app, cls)
    except Exception as exc:
        wrong.append("%s: %r" % (cls.highscore_key, exc))
        continue
    has = any(b[0] == shop_label for b in pg.buttons)
    if has != skins.has_shop(cls.highscore_key):
        wrong.append(cls.highscore_key)
check(not wrong, "Shop-Knopf genau bei den 14 Spielen", wrong)

# ===========================================================================
print("\n== (7) Texte")
keys = ["pregame.shop", "shop.name", "shop.subtitle", "shop.buy", "shop.choose",
        "shop.chosen", "shop.too_poor", "shop.hint", "shop.earned"]
keys += ["cur." + c for c in curs]
keys += ["skin.%s.%s" % (g, s) for g in skins.GAMES for s in skins.ids(g)]
keys += ["ach.%s.%s" % (a, f) for a in ("skin_first", "skin_10", "skin_full3", "skin_all")
         for f in ("name", "desc")]
PH = {"shop.buy": ["{n}"], "shop.too_poor": ["{cur}"], "shop.earned": ["{n}", "{cur}"]}
missing, ph_bad, dirty = [], [], []
for lang in LANGS:
    data = i18n._load_lang_file(lang)
    for k in keys:
        v = data.get(k)
        if not isinstance(v, str) or not v.strip():
            missing.append("%s:%s" % (lang, k))
            continue
        for p in PH.get(k, []):
            if p not in v:
                ph_bad.append("%s:%s" % (lang, k))
        plain = re.sub(r"\{[a-z_]+\}", "", v)
        if not swear.is_clean(plain):
            dirty.append("%s:%s=%s" % (lang, k, v))
check(not missing, "alle %d Shop-Texte in 14 Sprachen" % len(keys),
      "%d fehlen, z.B. %s" % (len(missing), missing[:4]))
check(not ph_bad, "Platzhalter {n}/{cur} vorhanden", ph_bad[:6])
check(not dirty, "kein Wortfilter-Fehlalarm", dirty[:6])

print()
if FAILS:
    print("FEHLGESCHLAGEN: %d Prüfung(en)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("Alle Prüfungen bestanden.")
