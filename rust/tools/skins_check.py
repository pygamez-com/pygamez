# -*- coding: utf-8 -*-
"""
skins_check.py
==============
Kreuztest der Skin-Shops: dieselben Befehle laufen ueber ``skins.py`` (+
``game_base.Game.earn``/``book_coins``/``skin``/``replay_use_skins``) und ueber
``pgz-core/src/skins.rs`` + ``pgz-engine/src/game.rs`` (Beispiel ``skins_io``),
jeweils in einem frischen Datenordner mit derselben Ausgangs-``mem.json``.
Verglichen werden die Antworten Zeile fuer Zeile und die geschriebene
``mem.json`` Byte fuer Byte (nur die Ziffern der Zeitstempel maskiert).

    cargo build -p pgz-engine --release --offline --example skins_io
    .venv/Scripts/python.exe rust/tools/skins_check.py

Abgedeckt: frischer Speicher, ``_clean`` (bool/negativ/zu gross/Kommazahl,
unbekannte Ids, fremde Spiele, kaputte Eintraege, sel ohne Besitz, Gratis-
Skins in Katalog-Reihenfolge), buy/select (zu wenig, schon im Besitz,
unbekannt), book (Gast, None, 0, negativ, Kappe, zwei Profile, Anzeige nur
aktives), Erfolge skin_first/skin_10/skin_full3/skin_all, Profilwechsel
(Cache), seat_skin (Ausweich-Look, Verwechslung, Gast, zweites Profil, Brett-
Spiele), Game.earn/book_coins (Menue, Sitz 2 im Einzelspieler, Gast, zweites
Profil, genau einmal), replay_use_skins (alte/unbekannte/_p2-Aufnahmen).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
from vergleich import maskiert  # noqa: E402  (Zeitstempel)
EXE = os.path.join(os.path.abspath(os.environ.get("CARGO_TARGET_DIR") or os.path.join(WURZEL, "rust.output")),
                   "release", "examples", "skins_io.exe")
PY = os.path.join(WURZEL, ".venv", "Scripts", "python.exe")
if not os.path.exists(PY):
    PY = sys.executable

PY_SEITE = r'''
import json, os, sys
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
sys.path.insert(0, %(wurzel)r)
import pygame
pygame.init()
import store
store._DIR = %(daten)r
store._PATH = os.path.join(store._DIR, "mem.json")
store._LEGACY_HS_PATH = os.path.join(store._DIR, "highscores.json")
import settings as settings_mod
settings_mod.save_settings = lambda s: None
import i18n
i18n.init()
i18n.set_language("de", persist=False)
import achievements
import profiles
import skins
from game_base import Game

GS = json.loads(json.dumps(settings_mod.DEFAULTS))
spiel = [None]

def j(v):
    return json.dumps(v, separators=(",", ":"), ensure_ascii=False)

def pid_of(w, i):
    return None if len(w) <= i or w[i] == "-" else w[i]

for zeile in open(%(befehle)r, encoding="utf-8").read().splitlines():
    w = zeile.split()
    if not w:
        continue
    c = w[0]
    g = w[1] if len(w) > 1 else ""
    if c == "load":
        out = j(skins.load(pid_of(w, 1)))
    elif c == "reset_cache":
        skins.reset_cache(); out = "ok"
    elif c == "entry":
        out = j(skins.entry(g, pid_of(w, 2)))
    elif c == "has_entry":
        out = j(skins.has_entry(g, pid_of(w, 2)))
    elif c == "balance":
        out = j(skins.balance(g, pid_of(w, 2)))
    elif c == "owned":
        out = j(skins.owned(g, pid_of(w, 2)))
    elif c == "selected":
        out = j(skins.selected(g, pid_of(w, 2)))
    elif c == "select":
        out = j(skins.select(g, w[2]))
    elif c == "buy":
        out = j(skins.buy(g, w[2]))
    elif c == "book":
        out = j(skins.book(g, dict((p, n) for p, n in json.loads(w[2]))))
    elif c == "bought":
        out = j(skins.bought_count())
    elif c == "complete":
        out = j(skins.complete_count())
    elif c == "seat":
        sid, p = skins.seat_skin(g, json.loads(w[2]), int(w[3]))
        out = j([sid, p])
    elif c == "raw":
        store.save_section(skins.SECTION, json.loads(w[1])); out = "ok"
    elif c == "switch":
        out = j(profiles.switch(w[1]))
    elif c == "achv":
        out = j(sorted(k for k in achievements.unlocked() if k.startswith("skin")))
    elif c == "game":
        key, mode = w[1], w[2]
        class G(Game):
            highscore_key = key
            def update(self, dt): pass
            def draw(self): pass
            def handle_event(self, ev): pass
        spiel[0] = G(pygame.Surface((64, 48)), 64, 48, mode=mode, game_settings=GS)
        spiel[0].player_ids = [pid_of(w, 3), pid_of(w, 4)]
        out = "ok"
    elif c == "menu":
        spiel[0].is_menu = w[1] == "1"; out = "ok"
    elif c == "earn":
        spiel[0].earn(int(w[1]), int(w[2])); out = j([spiel[0].coins_pending(0), spiel[0].coins_pending(1)])
    elif c == "book_coins":
        out = j(spiel[0].book_coins())
    elif c == "skin_id":
        out = j(spiel[0].skin_id(int(w[1])))
    elif c == "skin":
        out = j(spiel[0].skin(int(w[1])))
    elif c == "replay_skin_ids":
        out = j(spiel[0].replay_skin_ids())
    elif c == "use_skins":
        spiel[0].replay_use_skins(json.loads(w[1])); out = j([spiel[0].skin_id(0), spiel[0].skin_id(1)])
    else:
        out = "? " + c
    print("%%s -> %%s" %% (zeile, out))
'''

FRISCH = {"mem": {"lang": "de"}}
# Zwei Profile: p1 aktiv, p2 "Zwei" mit eigenem Shop-Stand.
ZWEI = {"mem": {"lang": "de"},
        "profiles": {"active": "p1", "order": ["p1", "p2"],
                     "list": {"p1": {"name": "Eins", "icon": "llama", "color": 0,
                                     "created": "2026-01-01 10:00", "seen": "2026-01-01 10:00"},
                              "p2": {"name": "Zwei", "icon": "star", "color": 1,
                                     "created": "2026-01-01 10:00", "seen": "2026-01-01 10:00"}}},
        "players": {"p1": {"skins": {"snake": {"c": 500, "e": 600, "own": ["classic", "coral", "ocean"],
                                               "sel": "ocean"},
                                     "tetris": {"c": 20, "e": 20, "own": ["classic", "neon"], "sel": "neon"}}},
                    "p2": {"skins": {"snake": {"c": 0, "e": 0, "own": ["classic", "sun"], "sel": "sun"},
                                     "bowling": {"c": 7, "e": 7, "own": ["blue", "ice"], "sel": "ice"}}}}}
# Kaputter Abschnitt (wird beim Laden bereinigt, beim Speichern neu geschrieben).
KAPUTT = {"mem": {"lang": "de"},
          "skins": {"snake": {"c": True, "e": -5, "own": ["coral", "nope", 3, "gold"], "sel": "nope"},
                    "trex": {"c": 10 ** 12, "e": "x", "own": "bad", "sel": "gold"},
                    "nogame": {"c": 5}, "tetris": "kaputt",
                    "2048": {"c": 12.5, "e": 3, "own": ["ocean", "classic", "ocean"], "sel": "ocean",
                             "extra": 1},
                    "chess": {"c": 99, "own": ["ebony"], "sel": "ebony"}, "geodash": []}}

FAELLE = [
    ("frisch", FRISCH, """load
has_entry snake
balance snake
owned trex
selected trex
entry chess
buy snake coral
has_entry snake
select snake classic
has_entry snake
select snake gold
book snake [["p1",100]]
buy snake coral
balance snake
buy snake coral
select snake classic
buy snake doesnotexist
book snake [["guest",50],[null,9],["p1",0],["p1",-3]]
book pong [["p1",5]]
achv
reset_cache
load
book snake [["p1",2000000000]]
balance snake
entry snake
book trex [["p1",60]]
buy trex pink
owned trex
bought
complete
achv"""),
    ("alle", FRISCH, """book snake [["p1",5000]]
book breakout [["p1",5000]]
book tetris [["p1",5000]]
buy snake coral
buy snake ocean
buy snake sun
buy snake night
buy snake tiger
buy snake rainbow
buy snake gold
achv
buy breakout wood
buy breakout metal
buy breakout neon
buy breakout laser
achv
buy breakout lava
buy breakout rainbow
buy breakout gold
buy tetris pastel
buy tetris neon
buy tetris retro
buy tetris glass
buy tetris wood
buy tetris metal
buy tetris gold
bought
complete
achv
book 2048 [["p1",5000]]
book flappy [["p1",5000]]
book minesweeper [["p1",5000]]
book aim [["p1",5000]]
book trex [["p1",5000]]
book dame [["p1",5000]]
book chess [["p1",5000]]
book billiard [["p1",5000]]
book minigolf [["p1",5000]]
book bowling [["p1",5000]]
book geodash [["p1",5000]]
buy 2048 ocean
buy 2048 forest
buy 2048 sunset
buy 2048 neon
buy 2048 pastel
buy 2048 mono
buy 2048 candy
buy minesweeper retro
buy minesweeper meadow
buy minesweeper ice
buy minesweeper desert
buy minesweeper lava
buy minesweeper neon
buy minesweeper wood
buy aim dot
buy aim circle
buy aim tee
buy aim gap
buy aim neon
buy aim ice
buy aim gold
buy trex pink
buy trex purple
buy trex bones
buy trex gold
buy dame bw
buy dame marble
buy dame green
buy dame blue
buy dame amber
buy dame neon
buy dame gold
buy chess marble
buy chess tournament
buy chess blue
buy chess night
buy chess rose
buy chess ice
buy chess ebony
buy billiard blue
buy billiard wine
buy billiard black
buy billiard purple
buy billiard oak
buy billiard ice
buy billiard gold
buy minigolf red
buy minigolf orange
buy minigolf neon
buy minigolf blue
buy minigolf soccer
buy minigolf gold
buy minigolf rainbow
buy bowling marble
buy bowling onyx
buy bowling galaxy
buy bowling emerald
buy bowling lava
buy bowling ice
achv
buy bowling llama
buy geodash fire
buy geodash ice
buy geodash candy
buy geodash night
buy geodash toxic
buy geodash shadow
buy geodash gold
bought
complete
achv
buy flappy sky
buy flappy cherry
buy flappy penguin
buy flappy flamingo
buy flappy parrot
buy flappy bee
buy flappy gold
bought
complete
achv
load"""),
    ("kaputt", KAPUTT, """load
entry snake
entry trex
entry 2048
entry chess
has_entry geodash
has_entry tetris
select 2048 classic
load
raw {"snake":{"c":1.0,"e":2,"own":["classic"],"sel":"classic"},"bowling":{"c":-1,"e":false}}
load
reset_cache
load
entry bowling
buy bowling marble"""),
    ("zwei_profile", ZWEI, """load
load p2
load guest
balance snake p2
selected bowling p2
selected bowling guest
book snake [["p1",5],["p2",40],["guest",9]]
balance snake
balance snake p2
book bowling [["p2",1000000000],["p2",3]]
entry bowling p2
seat snake [null,null] 0
seat snake [null,null] 1
seat snake [null,"guest"] 1
seat snake [null,"p2"] 1
seat snake ["p2","p1"] 1
seat snake ["p2","p2"] 1
seat tetris [null,"guest"] 1
seat tetris [null,"p2"] 1
seat bowling [null,"p2"] 1
seat bowling [null,"guest"] 1
seat chess [null,"p2"] 1
seat chess ["p2",null] 0
select snake coral
seat snake [null,"guest"] 1
select snake classic
seat snake [null,"guest"] 1
seat snake [null,null] 1
switch p2
load
balance snake
buy snake coral
balance snake
switch p1
load
balance snake
balance snake p2
achv"""),
    ("spiel", ZWEI, """game snake multi - guest
earn 4 0
earn 3 1
earn 0 0
earn -2 0
earn 1 2
skin_id 0
skin_id 1
skin 1
replay_skin_ids
book_coins
book_coins
balance snake
game snake multi - p2
earn 5 0
earn 6 1
book_coins
balance snake
balance snake p2
game snake multi p2 p1
earn 2 0
earn 3 1
book_coins
balance snake
balance snake p2
game snake multi p1 p1
earn 2 0
earn 3 1
book_coins
balance snake
game snake single - -
earn 5 1
earn 2 0
replay_skin_ids
menu 1
earn 9 0
menu 0
book_coins
game tetris multi - guest
skin_id 0
skin_id 1
replay_skin_ids
use_skins {"meta":{}}
use_skins {"meta":{"sk":["gold","_p2"]}}
use_skins {"meta":{"sk":["nonsense",5]}}
use_skins {"meta":{"sk":"x"}}
use_skins []
game snake single - -
use_skins {"meta":{}}
use_skins {"meta":{"sk":["gold","_p2"]}}
use_skins {"meta":{"sk":["rainbow","coral"]}}
use_skins {"meta":{"sk":["rainbow"]}}
skin 1
game pong single - -
earn 3 0
book_coins
skin_id 0
use_skins {"meta":{"sk":["gold"]}}
skin_id 0
game geodash single - -
earn 7 0
book_coins
balance geodash
load"""),
]


def lauf(befehle, daten, mem, rust):
    if os.path.exists(daten):
        shutil.rmtree(daten)
    os.makedirs(daten)
    with open(os.path.join(daten, "mem.json"), "w", encoding="utf-8") as f:
        json.dump(mem, f)
    if rust:
        env = dict(os.environ, PYGAMEZ_DATA_DIR=daten)
        r = subprocess.run([EXE, befehle], capture_output=True, text=True, env=env, encoding="utf-8")
    else:
        code = PY_SEITE % {"wurzel": WURZEL, "daten": daten, "befehle": befehle}
        r = subprocess.run([PY, "-c", code], capture_output=True, text=True, cwd=WURZEL, encoding="utf-8")
    return (r.stdout + r.stderr).strip().splitlines()


def main():
    if not os.path.exists(EXE):
        raise SystemExit("Erst bauen: cargo build -p pgz-engine --release --offline --example skins_io")
    ordner = tempfile.mkdtemp(prefix="pgz_skins_")
    schlecht = 0
    for name, mem, befehle in FAELLE:
        datei = os.path.join(ordner, name + ".txt")
        with open(datei, "w", encoding="utf-8") as f:
            f.write(befehle + "\n")
        dp, dr = os.path.join(ordner, name + "_py"), os.path.join(ordner, name + "_rs")
        ap, ar = lauf(datei, dp, mem, False), lauf(datei, dr, mem, True)
        fehler = None
        for i, (x, y) in enumerate(zip(ap, ar)):
            if x != y:
                fehler = "Zeile %d: py=%r rust=%r" % (i + 1, x, y)
                break
        if fehler is None and len(ap) != len(ar):
            fehler = "%d gegen %d Zeilen (py: %s)" % (len(ap), len(ar), ap[-1:])
        if fehler is None:
            with open(os.path.join(dp, "mem.json"), "rb") as f:
                mp = maskiert(f.read().decode("utf-8"))
            with open(os.path.join(dr, "mem.json"), "rb") as f:
                mr = maskiert(f.read().decode("utf-8"))
            if mp != mr:
                fehler = "mem.json verschieden (%d gegen %d Bytes)" % (len(mp), len(mr))
        schlecht += fehler is not None
        print("%-6s %-14s %d Befehle%s" % ("ok" if fehler is None else "FEHLER", name, len(ap),
                                           "" if fehler is None else "  " + fehler), flush=True)
    print("Abweichungen: %d   (Ordner: %s)" % (schlecht, ordner))
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main())
