# -*- coding: utf-8 -*-
"""
trexrunner.py
=============
T-Rex Runner - der endlose Wüstenlauf (Hommage an das Chrome-Dino-Spiel).

- Ein T-Rex läuft von links, du springst über Kakteen und duckst dich unter
  Flugsauriern hindurch. Das Tempo steigt kontinuierlich mit der Strecke.
- Variable Sprunghöhe: je länger du die Sprungtaste hältst, desto höher
  springt der Dino (kürzer Antippen = kleiner Hopser). In der Luft nach unten
  = schneller Fall.
- Flugsaurier tauchen auf drei Höhen auf: hoch = ducken, tief/mittig = springen.
- Tag/Nacht-Wechsel mit Sternenhimmel und Mond, Parallax-Wolken, scrollender
  Boden mit Bodenwellen. Alle 100 Punkte ein kurzer Ton + Blinken.
- Optionen (bleiben erhalten, settings["trex"]): Schwierigkeit (chill/normal/
  hardcore), Figur/Skin und Tag/Nacht an/aus - im Startbildschirm umschaltbar.

Steuerung: Leertaste/Pfeil-hoch/Aktion = Springen (halten für höher),
Pfeil-runter = Ducken/schneller fallen. Nach Game Over: Enter/Leertaste = neu.
"""

import random

import pygame

import settings as settings_mod
import ui
from game_base import Game, InputEvent
from i18n import t

# ---- Farbpaletten (Tag / Nacht) - werden für weiche Übergänge interpoliert.
DAY = dict(sky=(244, 246, 250), ground=(84, 84, 92), line=(120, 120, 130),
           obj=(74, 78, 90), cloud=(210, 214, 224), star=(244, 246, 250),
           text=(60, 64, 78), dim=(120, 126, 140))
NIGHT = dict(sky=(24, 26, 42), ground=(150, 154, 168), line=(110, 116, 140),
             obj=(198, 202, 216), cloud=(70, 76, 104), star=(250, 250, 210),
             text=(226, 230, 242), dim=(150, 156, 178))

# Skins kommen aus dem Skin-Shop (skins.py, "trex"): Körperfarbe des Dinos
# (Tag / Nacht wird davon leicht abgeleitet) + Zubehör. Die vier alten
# Farben sind gratis; die frühere Einstellung settings.trex.skin (Index in
# diese Liste) wird einmalig übernommen.
LEGACY_SKINS = ["grey", "green", "orange", "blue"]

DIFFS = ["chill", "normal", "hardcore"]
# (Start-Tempo, Beschleunigung px/s^2, Vogel-ab-Score) - jeweils Design-Einheiten.
DIFF_PARAMS = {
    "chill":    (300.0, 5.0, 250),
    "normal":   (380.0, 8.0, 150),
    "hardcore": (470.0, 12.0, 60),
}

READY, RUN, OVER = "ready", "run", "over"

# Hindernis-Typen: (Kennung, ist_vogel, Höhen-Offset-Faktor)
BIRD_HIGH, BIRD_MID, BIRD_LOW = "bird_high", "bird_mid", "bird_low"


class TRexRunnerGame(Game):
    name = "T-Rex"
    highscore_key = "trex"
    supports_multiplayer = False

    # ===================================================== Skins
    @staticmethod
    def _migrate_skin(tr):
        """Übernimmt die alte Skin-Einstellung (0-3) einmalig in den Shop."""
        import skins
        if skins.has_entry("trex"):
            return
        try:
            idx = int(tr.get("skin", 1))
        except (TypeError, ValueError):
            idx = 1
        skins.select("trex", LEGACY_SKINS[max(0, min(3, idx))])

    def _cycle_skin(self):
        """Taste C: zum nächsten eigenen Skin wechseln."""
        import skins
        own = skins.owned("trex")
        cur = skins.selected("trex")
        nxt = own[(own.index(cur) + 1) % len(own)] if cur in own else own[0]
        skins.select("trex", nxt)
        self.__dict__.pop("_skin_cache", None)

    @classmethod
    def skin_preview(cls, s, rect, p, anim):
        """Shop-Vorschau: der stehende Dino mit Zubehör."""
        u = min(rect.w / 64.0, rect.h / 56.0)
        w, h = int(44 * u), int(46 * u)
        r = pygame.Rect(0, 0, w, h)
        r.center = (rect.centerx + int(4 * u), rect.centery + int(2 * u))
        cls._paint_dino(s, r, u, tuple(p["body"]), p.get("acc", "none"), 0, False,
                        p.get("pat", "plain"), tuple(p.get("alt", (255, 140, 40))))

    @staticmethod
    def _paint_dino(s, r, u, body, acc, f, ducking, pat="plain", alt=(255, 140, 40)):
        """Zeichnet den Dino in Rechteck r (u = Maßstab, f = Bein-Phase):
        Rückenzacken, heller Bauch, Augenglanz, Nasenloch, Maul, Ärmchen mit
        Kralle und Füße; Muster "lava" (glühende Risse in Farbe alt)."""
        dark = tuple(int(c * 0.6) for c in body)
        light = ui.mix(body, (255, 255, 255), 0.35)
        px = max(1, int(u))
        if ducking:
            # Geduckt: langgestreckter Körper mit Zacken
            for k in range(4):
                bx = r.x + int((6 + k * 7) * u)
                pygame.draw.polygon(s, dark, [(bx, r.y + int(2 * u)), (bx + int(3 * u), r.y - int(3 * u)),
                                              (bx + int(6 * u), r.y + int(2 * u))])
            pygame.draw.rect(s, body, r, border_radius=int(6 * u))
            pygame.draw.rect(s, light, (r.x + int(8 * u), r.bottom - int(6 * u), r.w - int(22 * u), int(4 * u)),
                             border_radius=int(2 * u))
            if pat == "lava":
                pygame.draw.lines(s, alt, False, [(r.x + int(8 * u), r.y + int(5 * u)), (r.x + int(14 * u), r.y + int(9 * u)),
                                                  (r.x + int(20 * u), r.y + int(6 * u))], px)
            eye = (r.right - int(8 * u), r.y + int(7 * u))
            pygame.draw.circle(s, (250, 250, 250), eye, max(2, int(3 * u)))
            pygame.draw.circle(s, (20, 20, 20), eye, max(1, int(1.5 * u)))
            pygame.draw.rect(s, (255, 255, 255), (eye[0] - px, eye[1] - px, px, px))
            pygame.draw.rect(s, dark, (r.right - int(3 * u), r.y + int(4 * u), px, px))
            pygame.draw.line(s, dark, (r.right - int(9 * u), r.y + int(13 * u)), (r.right - int(2 * u), r.y + int(13 * u)), px)
            # Beinchen mit Füßen
            for i in range(2):
                lx = r.x + int((10 + i * 22) * u)
                ly = r.bottom
                dh = int((6 if (i + f) % 2 else 3) * u)
                pygame.draw.rect(s, dark, (lx, ly, int(5 * u), dh))
                pygame.draw.rect(s, dark, (lx, ly + dh - px, int(8 * u), px))
            head = pygame.Rect(r.right - int(16 * u), r.y, int(16 * u), int(12 * u))
            TRexRunnerGame._paint_acc(s, head, r, u, acc, dark, True, eye)
            return
        # Stehend/Springend: Zacken + Körper + Kopf + Schwanz
        head = pygame.Rect(r.right - int(20 * u), r.y, int(20 * u), int(18 * u))
        for k in range(3):
            bx = r.x + int((8 + k * 6) * u)
            pygame.draw.polygon(s, dark, [(bx, r.y + int(12 * u)), (bx + int(3 * u), r.y + int(5 * u)),
                                          (bx + int(6 * u), r.y + int(12 * u))])
        pygame.draw.rect(s, body, (r.x + int(6 * u), r.y + int(10 * u),
                                   r.w - int(10 * u), r.h - int(18 * u)),
                         border_radius=int(5 * u))
        pygame.draw.rect(s, light, (r.x + int(16 * u), r.y + int(20 * u), int(20 * u), int(14 * u)),
                         border_radius=int(5 * u))
        pygame.draw.rect(s, body, head, border_radius=int(4 * u))
        # Schwanz
        pygame.draw.polygon(s, body, [
            (r.x + int(6 * u), r.y + int(14 * u)),
            (r.x - int(8 * u), r.y + int(8 * u)),
            (r.x + int(6 * u), r.y + int(24 * u))])
        if pat == "lava":
            for pts in (((10, 16), (16, 22), (13, 28)), ((22, 13), (27, 18), (32, 17)), ((2, 13), (6, 17))):
                pygame.draw.lines(s, alt, False, [(r.x + int(x * u), r.y + int(y * u)) for x, y in pts], px)
        # Maul, Nasenloch, Auge mit Glanz
        pygame.draw.line(s, dark, (head.right - int(9 * u), head.y + int(13 * u)),
                         (head.right - int(2 * u), head.y + int(13 * u)), px)
        pygame.draw.rect(s, dark, (head.right - int(3 * u), head.y + int(4 * u), px, px))
        eye = (head.right - int(6 * u), head.y + int(6 * u))
        pygame.draw.circle(s, (250, 250, 250), eye, max(2, int(3 * u)))
        pygame.draw.circle(s, (20, 20, 20), eye, max(1, int(1.5 * u)))
        pygame.draw.rect(s, (255, 255, 255), (eye[0] - px, eye[1] - px, px, px))
        # Ärmchen mit Kralle
        pygame.draw.rect(s, dark, (r.x + int(33 * u), r.y + int(22 * u), int(5 * u), max(1, int(2 * u))))
        pygame.draw.rect(s, dark, (r.x + int(37 * u), r.y + int(22 * u), max(1, int(2 * u)), int(3 * u)))
        # Beine mit Füßen
        for i in range(2):
            lx = r.x + int((10 + i * 14) * u)
            ly = r.bottom - int(10 * u)
            dh = int((10 if (i + f) % 2 else 5) * u)
            pygame.draw.rect(s, dark, (lx, ly, int(6 * u), dh))
            pygame.draw.rect(s, dark, (lx, ly + dh - max(1, int(2 * u)), int(9 * u), max(1, int(2 * u))))
        TRexRunnerGame._paint_acc(s, head, r, u, acc, dark, False, eye)

    @staticmethod
    def _paint_acc(s, head, r, u, acc, dark, ducking, eye):
        """Zubehör: Schleife, Kappe, Knochen, Krone, Stirnband, Helm, Piratenhut."""
        px = max(1, int(u))
        if acc == "bow":
            cx, cy = head.x + int(5 * u), head.y + int(1 * u)
            left = [(cx, cy), (cx - int(6 * u), cy - int(4 * u)), (cx - int(6 * u), cy + int(4 * u))]
            right = [(cx, cy), (cx + int(6 * u), cy - int(4 * u)), (cx + int(6 * u), cy + int(4 * u))]
            pygame.draw.polygon(s, (255, 70, 150), left)
            pygame.draw.polygon(s, (255, 70, 150), right)
            if u >= 1.5:
                pygame.draw.polygon(s, (190, 40, 110), left, 1)
                pygame.draw.polygon(s, (190, 40, 110), right, 1)
            pygame.draw.circle(s, (255, 190, 220), (cx, cy), max(1, int(2 * u)))
        elif acc == "cap":
            cap = pygame.Rect(head.x + int(1 * u), head.y - int(5 * u), head.w - int(4 * u), int(7 * u))
            pygame.draw.rect(s, (60, 40, 120), cap, border_radius=int(3 * u))
            pygame.draw.rect(s, (44, 28, 92), (cap.right - int(2 * u), cap.bottom - int(3 * u),
                                               int(8 * u), int(3 * u)))
            pygame.draw.line(s, (96, 72, 170), (cap.x + int(3 * u), cap.y + px), (cap.right - int(4 * u), cap.y + px), 1)
            pygame.draw.circle(s, (255, 220, 90), (cap.centerx, cap.y + int(2 * u)), max(1, int(1.5 * u)))
        elif acc == "bones":
            if ducking:
                xs = [r.x + int(k * u) for k in (8, 16, 24, 32)]
                y0, y1 = r.y + int(4 * u), r.bottom - int(4 * u)
            else:
                xs = [r.x + int(k * u) for k in (12, 18, 24)]
                y0, y1 = r.y + int(14 * u), r.bottom - int(14 * u)
            for x in xs:
                pygame.draw.line(s, dark, (x, y0), (x, y1), max(1, int(2 * u)))
            pygame.draw.circle(s, dark, eye, max(3, int(4 * u)), px)
        elif acc == "crown":
            cx, by = head.centerx - int(1 * u), head.y + int(1 * u)
            pts = [(cx - int(7 * u), by), (cx - int(7 * u), by - int(7 * u)), (cx - int(3 * u), by - int(3 * u)),
                   (cx, by - int(8 * u)), (cx + int(3 * u), by - int(3 * u)), (cx + int(7 * u), by - int(7 * u)),
                   (cx + int(7 * u), by)]
            pygame.draw.polygon(s, (255, 214, 70), pts)
            pygame.draw.polygon(s, (170, 120, 20), pts, max(1, int(u)))
            for gx, gc in ((-4, (80, 160, 255)), (0, (240, 60, 80)), (4, (80, 220, 120))):
                pygame.draw.circle(s, gc, (cx + int(gx * u), by - int(2 * u)), max(1, int(u)))
        elif acc == "ninja":
            band = (220, 50, 60)
            pygame.draw.rect(s, band, (head.x, head.y + int(1 * u), head.w, max(2, int(2.5 * u))))
            kx, ky = head.x, head.y + int(2 * u)
            pygame.draw.line(s, band, (kx, ky), (kx - int(7 * u), ky - int(3 * u)), max(1, int(2 * u)))
            pygame.draw.line(s, band, (kx, ky), (kx - int(6 * u), ky + int(4 * u)), max(1, int(2 * u)))
        elif acc == "astro":
            rr = int(head.w * 0.68)
            pygame.draw.circle(s, (200, 230, 255), head.center, rr, max(1, int(1.5 * u)))
            pygame.draw.arc(s, (255, 255, 255), (head.centerx - rr + int(3 * u), head.centery - rr + int(3 * u),
                                                 2 * rr - int(6 * u), 2 * rr - int(6 * u)), 1.9, 2.8, px)
            pygame.draw.rect(s, (150, 160, 180), (head.x - int(1 * u), head.bottom - int(1 * u),
                                                  head.w + int(2 * u), max(2, int(3 * u))))
        elif acc == "pirate":
            pygame.draw.line(s, (20, 20, 20), (head.x + int(2 * u), head.y + int(2 * u)), eye, px)
            pygame.draw.circle(s, (20, 20, 20), eye, max(2, int(3 * u)))
            hat = [(head.x - int(3 * u), head.y + int(1 * u)), (head.centerx, head.y - int(8 * u)),
                   (head.right + int(3 * u), head.y + int(1 * u))]
            pygame.draw.polygon(s, (30, 26, 32), hat)
            pygame.draw.line(s, (200, 170, 70), hat[0], hat[2], px)
            pygame.draw.circle(s, (240, 240, 240), (head.centerx, head.y - int(3 * u)), max(1, int(1.5 * u)))

    # ===================================================== Aufbau / Reset
    def reset(self):
        self.game_over = False
        self.score = 0

        tr = self.settings.get("trex", {}) if isinstance(self.settings, dict) else {}
        self.diff = tr.get("difficulty", "normal")
        if self.diff not in DIFFS:
            self.diff = "normal"
        self._migrate_skin(tr)
        self.night_on = bool(tr.get("night", True))

        self._make_fonts()

        import highscore
        self.best = highscore.load_highscores().get(self.highscore_key, 0)

        self._layout()
        self._new_run()
        self.state = READY

    def _make_fonts(self):
        """Schriftgrößen aus der Fensterhöhe ableiten (Theme-Schriftart).

        Der Punktestand nutzt eine Monospace-Schrift, damit die Ziffern im
        Chrome-Stil ("HI 00512  00047") nicht wackeln.
        """
        h = self.height
        self._big = ui.font(max(26, h // 12), bold=True)
        self._mid = ui.font(max(16, h // 24), bold=True)
        self._small = ui.font(max(12, h // 32))
        self._tiny = ui.font(max(11, h // 36))
        self._mono = ui.font(max(14, h // 26), bold=True, mono=True)

    def on_surface_changed(self):
        self._make_fonts()
        self._layout()
        # Sterne über die neue Fläche verteilen (sonst decken sie nach einem
        # Wechsel auf eine größere Auflösung nur den alten Bereich ab).
        self.stars = [(random.uniform(0, self.width),
                       random.uniform(0, self.gy * 0.7),
                       random.choice((1, 1, 2))) for _ in range(46)]

    def _layout(self):
        self.scale = self.height / 480.0
        self.gy = int(self.height * 0.80)          # Bodenlinie (y)
        self.dino_x = int(self.width * 0.16)
        self.dino_w = int(44 * self.scale)
        self.dino_h = int(48 * self.scale)
        self.duck_w = int(60 * self.scale)
        self.duck_h = int(28 * self.scale)

    def _new_run(self):
        base, accel, _ = DIFF_PARAMS[self.diff]
        self.speed = base * self.scale
        self.base_speed = base * self.scale
        self.accel = accel * self.scale
        self.max_speed = 900 * self.scale
        self.dist = 0.0
        self.score = 0
        self.next_milestone = 100

        # Dino-Zustand
        self.dy = 0.0            # vertikaler Versatz über dem Boden (positiv = oben)
        self.vy = 0.0
        self.on_ground = True
        self.ducking = False
        self.jump_held = False
        self.duck_held = False
        self.run_frame = 0.0
        self.dead_t = 0.0
        self.blink = 0.0

        self.obstacles = []      # dicts: x, w, h, bird, oy, flap
        self.spawn_gap = self._rand_gap() * 0.6
        self.clouds = []
        for _ in range(3):
            self.clouds.append([random.uniform(0, self.width),
                                random.uniform(self.height * 0.12,
                                               self.height * 0.42),
                                random.uniform(0.25, 0.5)])
        self.stars = [(random.uniform(0, self.width),
                       random.uniform(0, self.gy * 0.7),
                       random.choice((1, 1, 2))) for _ in range(46)]
        self.ground_bumps = [random.uniform(0, self.width) for _ in range(24)]
        # Tag/Nacht: 0 = Tag, 1 = Nacht (weich interpoliert)
        self.night = 0.0
        self.night_target = 0.0
        self._next_flip = 300

    def _rand_gap(self):
        """Zufälliger horizontaler Abstand zum nächsten Hindernis (px)."""
        # Mindestabstand skaliert mit dem Tempo (schnell = mehr Platz zum Reagieren).
        base = random.uniform(320, 560) * self.scale
        return base * (self.speed / self.base_speed) ** 0.5

    def _save_setting(self, key, value):
        if isinstance(self.settings, dict):
            self.settings.setdefault("trex", {})[key] = value
            settings_mod.save_settings(self.settings)

    # ===================================================== Eingabe
    def handle_event(self, event):
        if self.state == READY:
            self._handle_ready(event)
            return
        if self.state == OVER:
            if event.kind == InputEvent.KEYDOWN and \
                    event.key in ("Return", "space", "Up"):
                self._new_run()
                self.state = RUN
                self.play_sound("select")
            elif event.kind == InputEvent.MOUSEDOWN:
                self._new_run()
                self.state = RUN
                self.play_sound("select")
            return

        # ---- RUN
        if event.kind == InputEvent.KEYDOWN:
            k = event.key
            if k in ("space", "Up", "w", "W") or self.is_action(k, "action") \
                    or self.is_action(k, "up"):
                self.jump_held = True
                self._try_jump()
            elif k in ("Down", "s", "S") or self.is_action(k, "down"):
                self.duck_held = True
        elif event.kind == InputEvent.KEYUP:
            # WICHTIG: dieselben Tasten prüfen wie beim KEYDOWN (inkl. der frei
            # belegbaren Aktionstasten) - sonst bleibt der Sprung "hängen".
            k = event.key
            if k in ("space", "Up", "w", "W") or self.is_action(k, "action") \
                    or self.is_action(k, "up"):
                self.jump_held = False
            elif k in ("Down", "s", "S") or self.is_action(k, "down"):
                self.duck_held = False
        elif event.kind == InputEvent.MOUSEDOWN:
            self.jump_held = True
            self._try_jump()
        elif event.kind == InputEvent.MOUSEUP:
            self.jump_held = False

    def _handle_ready(self, event):
        if event.kind == InputEvent.KEYDOWN:
            k = event.key
            if k in ("1", "2", "3"):
                self.diff = DIFFS[int(k) - 1]
                self._save_setting("difficulty", self.diff)
                self._new_run()
                self.play_sound("click")
            elif k in ("n", "N"):
                self.night_on = not self.night_on
                self._save_setting("night", self.night_on)
                self.play_sound("click")
            elif k in ("c", "C"):
                self._cycle_skin()
                self.play_sound("click")
            elif k in ("space", "Up", "Return", "w", "W") \
                    or self.is_action(k, "action"):
                self.state = RUN
                self.jump_held = True
                self._try_jump()
                self.play_sound("select")
        elif event.kind == InputEvent.MOUSEDOWN:
            self.state = RUN
            self.jump_held = True
            self._try_jump()
            self.play_sound("select")

    def _try_jump(self):
        if self.on_ground and self.state == RUN:
            self.vy = -620 * self.scale
            self.on_ground = False
            self.ducking = False
            self.play_sound("bounce")

    # ===================================================== Update
    def update(self, dt):
        dt = min(dt, 0.05)
        if self.blink > 0:
            self.blink -= dt
        for c in self.clouds:                      # Wolken driften immer
            c[0] -= self.base_speed * c[2] * dt * (0.4 if self.state != RUN else 1.0)
            if c[0] < -60 * self.scale:
                c[0] = self.width + random.uniform(20, 120) * self.scale
                c[1] = random.uniform(self.height * 0.12, self.height * 0.42)

        if self.state == OVER:
            self.dead_t += dt
            self._update_night(dt)
            return
        if self.state != RUN:
            self.run_frame += dt * 6
            self._update_night(dt)
            return

        # Tempo + Strecke
        self.speed = min(self.max_speed, self.speed + self.accel * dt)
        self.dist += self.speed * dt
        old = self.score
        self.score = int(self.dist / (10 * self.scale))
        if self.score // 100 > old // 100 and self.score >= self.next_milestone:
            self.next_milestone += 100
            self.blink = 0.6
            self.play_sound("point")

        self._update_dino(dt)
        self._update_obstacles(dt)
        self._update_night(dt)
        self.run_frame += dt * (6 + self.speed / (120 * self.scale))

    def _update_dino(self, dt):
        if self.on_ground:
            self.ducking = self.duck_held
        else:
            # Schwerkraft; beim Halten der Sprungtaste im Aufstieg schwächer
            g = 1800 * self.scale
            if self.jump_held and self.vy < 0:
                g = 1150 * self.scale
            self.vy += g * dt
            if self.duck_held:                     # schneller Fall
                self.vy += 2600 * self.scale * dt
            self.dy -= self.vy * dt
            if self.dy <= 0:
                self.dy = 0.0
                self.vy = 0.0
                self.on_ground = True
                self.ducking = self.duck_held

    def _dino_rect(self):
        if self.ducking and self.on_ground:
            w, h = self.duck_w, self.duck_h
        else:
            w, h = self.dino_w, self.dino_h
        x = self.dino_x
        y = self.gy - int(self.dy) - h
        return pygame.Rect(x, y, w, h)

    def _update_obstacles(self, dt):
        for o in self.obstacles:
            o["x"] -= self.speed * dt
            if o["bird"]:
                o["flap"] += dt * 8
        self.obstacles = [o for o in self.obstacles if o["x"] + o["w"] > -4]

        # Nachschub, sobald genug Platz hinter dem letzten Hindernis ist.
        self.spawn_gap -= self.speed * dt
        if self.spawn_gap <= 0:
            self._spawn()
            self.spawn_gap = self._rand_gap()

        # Kollision
        dr = self._dino_rect().inflate(int(-8 * self.scale), int(-8 * self.scale))
        for o in self.obstacles:
            r = pygame.Rect(int(o["x"]), int(o["oy"]), int(o["w"]), int(o["h"]))
            r.inflate_ip(int(-5 * self.scale), int(-6 * self.scale))
            if dr.colliderect(r):
                self._die()
                return

    def _spawn(self):
        _, _, bird_at = DIFF_PARAMS[self.diff]
        allow_bird = self.score >= bird_at
        if allow_bird and random.random() < 0.28:
            kind = random.choice((BIRD_HIGH, BIRD_MID, BIRD_LOW))
            w = int(46 * self.scale)
            h = int(30 * self.scale)
            off = {BIRD_HIGH: 92, BIRD_MID: 58, BIRD_LOW: 26}[kind]
            oy = self.gy - int(off * self.scale) - h
            self.obstacles.append(dict(x=float(self.width + 20 * self.scale),
                                       w=w, h=h, bird=True, oy=oy,
                                       flap=0.0, kind=kind))
        else:
            variant = random.random()
            if variant < 0.4:
                w, h = int(18 * self.scale), int(36 * self.scale)
                spikes = 1
            elif variant < 0.72:
                w, h = int(26 * self.scale), int(50 * self.scale)
                spikes = 1
            else:                                  # Gruppe
                spikes = random.choice((2, 3))
                w, h = int((14 * spikes + 6) * self.scale), int(40 * self.scale)
            oy = self.gy - h
            self.obstacles.append(dict(x=float(self.width + 20 * self.scale),
                                       w=w, h=h, bird=False, oy=oy,
                                       spikes=spikes))

    def _update_night(self, dt):
        if not self.night_on:
            self.night += (0.0 - self.night) * min(1.0, dt * 3)
            return
        if self.state == RUN and self.score >= self._next_flip:
            self.night_target = 1.0 - self.night_target
            self._next_flip += 250
            # Erfolg: der Nachtabschnitt der Strecke ist erreicht.
            if self.night_target > 0:
                self.ach_event("trex_night")
        self.night += (self.night_target - self.night) * min(1.0, dt * 1.4)

    def _die(self):
        self.state = OVER
        self.game_over = True                      # main.py sichert den Highscore
        self.earn(self.score // 100)               # Skin-Shop: 1 Knochen je 100 Punkte
        self.dead_t = 0.0
        self.ducking = False
        if self.score > self.best:
            self.best = self.score
        self.play_sound("gameover")

    # ===================================================== Zeichnen
    def _pal(self, key):
        d, n = DAY[key], NIGHT[key]
        f = self.night
        return tuple(int(d[i] + (n[i] - d[i]) * f) for i in range(3))

    def draw(self):
        s = self.surface
        s.fill(self._pal("sky"))
        self._draw_sky(s)
        self._draw_ground(s)
        self._draw_obstacles(s)
        self._draw_dino(s)
        self._draw_hud(s)
        if self.state == READY:
            self._draw_ready(s)
        elif self.state == OVER:
            self._draw_over(s)

    def _draw_sky(self, s):
        # Sonne (Tag) / Mond (Nacht)
        cx = int(self.width * 0.82)
        cy = int(self.height * 0.20)
        r = int(24 * self.scale)
        if self.night > 0.35:
            star_col = self._pal("star")
            for (sx, sy, sr) in self.stars:
                s.fill(star_col, (int(sx), int(sy), sr, sr))
            pygame.draw.circle(s, (232, 234, 220), (cx, cy), r)
            pygame.draw.circle(s, self._pal("sky"),
                               (cx + int(9 * self.scale),
                                cy - int(6 * self.scale)), r)
        else:
            pygame.draw.circle(s, (250, 214, 120), (cx, cy), r)
            pygame.draw.circle(s, (250, 224, 150), (cx, cy), int(r * 1.5), 2)
        # Wolken
        col = self._pal("cloud")
        for (x, y, _sp) in self.clouds:
            self._draw_cloud(s, int(x), int(y), col)

    def _draw_cloud(self, s, x, y, col):
        u = int(9 * self.scale)
        pygame.draw.ellipse(s, col, (x, y, u * 5, u * 2))
        pygame.draw.ellipse(s, col, (x + u, y - u, u * 3, u * 2))

    def _draw_ground(self, s):
        gy = self.gy
        pygame.draw.line(s, self._pal("line"), (0, gy), (self.width, gy),
                         max(2, int(2 * self.scale)))
        # Bodenwellen / Kieselsteine, scrollend
        off = (self.dist * 0.5) % self.width if self.state != READY else 0
        col = self._pal("line")
        for bx in self.ground_bumps:
            x = int((bx - off) % self.width)
            pygame.draw.line(s, col, (x, gy + int(6 * self.scale)),
                             (x + int(10 * self.scale), gy + int(6 * self.scale)),
                             max(1, int(self.scale)))

    def _draw_dino(self, s):
        r = self._dino_rect()
        sk = self.skin() or {"body": (86, 200, 130), "acc": "none"}
        body = tuple(sk["body"])
        if self.night > 0.5:                       # nachts leicht aufhellen
            body = tuple(min(255, int(c + 60 * (self.night - 0.5) * 2))
                         for c in body)
        ducking = self.ducking and self.on_ground
        # Beine laufen nur am Boden animiert (geduckt immer)
        if ducking or (self.on_ground and self.state == RUN):
            f = int(self.run_frame) % 2
        else:
            f = 0
        self._paint_dino(s, r, self.scale, body, sk.get("acc", "none"), f, ducking,
                         sk.get("pat", "plain"), tuple(sk.get("alt", (255, 140, 40))))

    def _draw_obstacles(self, s):
        col = self._pal("obj")
        u = self.scale
        for o in self.obstacles:
            x, oy, w, h = int(o["x"]), int(o["oy"]), int(o["w"]), int(o["h"])
            if o["bird"]:
                cy = oy + h // 2
                pygame.draw.ellipse(s, col, (x + int(8 * u), cy - int(5 * u),
                                             int(28 * u), int(12 * u)))
                # Kopf + Schnabel
                pygame.draw.circle(s, col, (x + w - int(4 * u), cy), int(6 * u))
                pygame.draw.polygon(s, col, [
                    (x + w, cy - int(2 * u)), (x + w + int(8 * u), cy),
                    (x + w, cy + int(2 * u))])
                # Flügel: auf/ab
                up = (o["flap"] % 2) < 1
                if up:
                    pygame.draw.polygon(s, col, [
                        (x + int(10 * u), cy), (x + int(24 * u), cy),
                        (x + int(14 * u), cy - int(16 * u))])
                else:
                    pygame.draw.polygon(s, col, [
                        (x + int(10 * u), cy), (x + int(24 * u), cy),
                        (x + int(14 * u), cy + int(16 * u))])
            else:
                spikes = o.get("spikes", 1)
                cw = w // spikes
                for i in range(spikes):
                    bx = x + i * cw
                    stem = pygame.Rect(bx + cw // 2 - int(3 * u), oy,
                                       int(6 * u), h)
                    pygame.draw.rect(s, col, stem)
                    # Arme
                    ay = oy + h // 3
                    pygame.draw.rect(s, col, (bx + cw // 2 - int(9 * u), ay,
                                              int(6 * u), int(3 * u)))
                    pygame.draw.rect(s, col, (bx + cw // 2 - int(9 * u),
                                              ay - int(8 * u), int(3 * u),
                                              int(10 * u)))
                    pygame.draw.rect(s, col, (bx + cw // 2 + int(3 * u),
                                              ay + int(4 * u), int(6 * u),
                                              int(3 * u)))
                    pygame.draw.rect(s, col, (bx + cw // 2 + int(6 * u),
                                              ay - int(4 * u), int(3 * u),
                                              int(10 * u)))

    def _draw_hud(self, s):
        # Score rechts oben, Chrome-Stil: "HI 00512  00047"
        cur = f"{self.score:05d}"
        hi = f"{self.best:05d}"
        blink_on = self.blink > 0 and int(self.blink * 8) % 2 == 0
        col = self._pal("dim")
        txt = self._mono.render(f"HI {hi}", True, col)
        s.blit(txt, (self.width - txt.get_width() - int(90 * self.scale), 12))
        if not blink_on:
            cimg = self._mono.render(cur, True, self._pal("text"))
            s.blit(cimg, (self.width - cimg.get_width() - 14, 12))

    def _draw_ready(self, s):
        cx = self.width // 2
        title = self._big.render(t("trex.title"), True, self._pal("text"))
        s.blit(title, title.get_rect(center=(cx, int(self.height * 0.24))))
        if int(pygame.time.get_ticks() / 500) % 2 == 0:
            ps = self._mid.render(t("trex.press_start"), True, self._pal("text"))
            s.blit(ps, ps.get_rect(center=(cx, int(self.height * 0.36))))
        ctrl = self._small.render(t("trex.controls"), True, self._pal("dim"))
        s.blit(ctrl, ctrl.get_rect(center=(cx, int(self.height * 0.44))))
        # Optionszeile
        onoff = t("common.on") if self.night_on else t("common.off")
        opts = "  ·  ".join([
            f"[1-3] {t('trex.difficulty')}: {t('trex.diff.' + self.diff)}",
            f"[N] {t('trex.night')}: {onoff}",
            f"[C] {t('trex.skin')}: {t('skin.trex.' + str(self.skin_id()))}",
        ])
        oimg = self._tiny.render(opts, True, self._pal("dim"))
        s.blit(oimg, oimg.get_rect(center=(cx, int(self.height * 0.52))))

    def _draw_over(self, s):
        cx = self.width // 2
        cy = int(self.height * 0.34)
        go = self._big.render(t("common.game_over"), True, self._pal("text"))
        s.blit(go, go.get_rect(center=(cx, cy)))
        if self.score >= self.best and self.score > 0:
            rec = self._small.render(t("trex.new_record"), True, ui.GOLD)
            s.blit(rec, rec.get_rect(center=(cx, cy + int(30 * self.scale))))
        if int(self.dead_t * 2) % 2 == 0:
            hint = self._small.render(t("common.enter_restart"), True,
                                      self._pal("dim"))
            s.blit(hint, hint.get_rect(center=(cx, cy + int(58 * self.scale))))
