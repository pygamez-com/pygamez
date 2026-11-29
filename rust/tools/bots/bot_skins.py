"""Bot fuer die Skin-Shop-Laeufe: verdient im Python-Lauf etwas Spielwaehrung
und fuehrt bis zum Game Over (Chip "+N <Waehrung>" ueber dem Highscore-Banner).
Er entscheidet nur aus dem Spielzustand, zieht selbst keinen Zufall. Daraus
stammen die Laeufe ``*_skins_chip`` in ``rust/tools/regression.py``.

    .venv\\Scripts\\python.exe rust\\tools\\bots\\bot_skins.py <ordner> <spiel> <frames> [--daten <ordner>]
    .venv\\Scripts\\python.exe rust\\tools\\vergleich.py <spiel> --frames <frames> --keys-file <ordner>\\sk_keys.txt

Spiele:
    minesweeper   Anfaenger: Return, Klick in die Mitte, dann jede sichere
                  verdeckte Zelle anklicken bis zum Sieg (3 Fahnen)
    snake         Return, gierig zu ``SN_APFEL`` (Vorgabe 4) Aepfeln, danach
                  geradeaus in die Wand
    flappy        Return, fliegt wie bots/bot_flappy.py bis ``FB_ZIEL`` Punkte
                  (Vorgabe 12, Bronze-Medaille), dann nichts mehr -> Absturz
Ausgabe zusaetzlich: die Folge in Kurzform (``_*N`` = N leere Bilder, fuer
``regression.spur``).
"""
import os
import sys
sys.path.insert(0, "rust/tools")
import vergleich  # noqa: E402

sp, spiel, frames = sys.argv[1], sys.argv[2], int(sys.argv[3])
rest = sys.argv[4:]
if "--daten" in rest:
    vergleich.VORLAGE = os.path.abspath(rest[rest.index("--daten") + 1])
APFEL = int(os.environ.get("SN_APFEL", "4"))
ZIEL = int(os.environ.get("FB_ZIEL", "12"))

spur = []
orig = vergleich.ereignis
zustand = {"start": False, "erst": False, "kopf": None, "n": 0}
DIRS = {(0, -1): "Up", (0, 1): "Down", (-1, 0): "Left", (1, 0): "Right"}


def mines(g):
    if not zustand["start"]:
        zustand["start"] = True
        return "Return"
    if g.game_over or g.state != "play":
        return ""
    zustand["n"] += 1
    if zustand["n"] % 3:
        return ""
    c = g.cell
    if g.first_click:
        x, y = g.cols // 2, g.rows // 2
        return "@%d:%d" % (g.bx + x * c + c // 2, g.by + y * c + c // 2)
    for y in range(g.rows):
        for x in range(g.cols):
            if (x, y) not in g.revealed and (x, y) not in g.mines:
                return "@%d:%d" % (g.bx + x * c + c // 2, g.by + y * c + c // 2)
    return ""


def frei(g, c):
    x, y = c
    if not (0 <= x < g.cols and 0 <= y < g.rows):
        return False
    if (x, y) in g.obstacles:
        return False
    return all((x, y) not in sn.body[1:] for sn in g.snakes)


def snake(g):
    if not zustand["start"]:
        zustand["start"] = True
        return "Return"
    if g.game_over or g.state != "play" or not g.snakes:
        return ""
    sn = g.snakes[0]
    kopf = sn.body[-1]
    if kopf == zustand["kopf"]:
        return ""                          # je Zelle hoechstens ein Tastendruck
    zustand["kopf"] = kopf
    if sn.apples >= APFEL:
        return ""                          # geradeaus in die Wand
    ziele = sorted(g.foods)
    best, bestd = None, None
    for d in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        if d == (-sn.direction[0], -sn.direction[1]):
            continue
        n = (kopf[0] + d[0], kopf[1] + d[1])
        if not frei(g, n):
            continue
        dist = min((abs(n[0] - z[0]) + abs(n[1] - z[1]) for z in ziele), default=0)
        if best is None or dist < bestd:
            best, bestd = d, dist
    if best is None or best == tuple(sn.direction):
        return ""
    return DIRS[best]


def flappy(g):
    if not zustand["start"]:
        zustand["start"] = True
        return "Return"
    if g.state == "ready":
        return "space"
    if g.state != "play" or g.score >= ZIEL:
        return ""
    ziel = g.height * 0.45
    for p in g.pipes:
        if p["x"] + g.pipe_w > g.bird_x - g.bird_r:
            ziel = p["gy"] + p["gap"] * 0.12
            break
    return "space" if g.bird_y > ziel and g.bird_v > -60 else ""


def bot(game, k, IE):
    taste = {"minesweeper": mines, "snake": snake, "flappy": flappy}[spiel](game)
    spur.append(taste)
    if taste:
        orig(game, taste, IE)


vergleich.ereignis = bot
d = vergleich.datenordner(sp, "bot_probe")
vergleich.python_lauf(spiel, "single", 7, frames, ["x"] * frames, d, os.path.join(sp, "bot.png"))
with open(os.path.join(sp, "sk_keys.txt"), "w") as f:
    f.write(",".join(spur))
kurz, leer = [], 0
for taste in spur:
    if taste:
        if leer:
            kurz.append("_*%d" % leer)
        kurz.append(taste)
        leer = 0
    else:
        leer += 1
print("fertig", len(spur))
print(" ".join(kurz))
