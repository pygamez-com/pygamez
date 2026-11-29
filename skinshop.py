# -*- coding: utf-8 -*-
"""
skinshop.py
===========
Der Shop-Screen eines Spiels (Knopf "Shop" im Vorspiel-Screen, siehe
menu.PreGameScreen) und die Symbole der 14 Spielwährungen.

Oben steht das Guthaben, darunter ein Raster mit allen Skins (Vorschau, Name,
Preis bzw. Haken) und unten die Detailzeile mit Kaufen / Auswählen. Die
Vorschau zeichnet das Spiel selbst über die Klassenmethode
``skin_preview(surface, rect, params, anim)``. Daten: skins.py.
"""

import math

import pygame

import skins
import ui
from game_base import InputEvent
from i18n import t
from menu import _Screen

COLS = 4


# -------------------------------------------------------------------------
#  Währungs-Symbole (reine Primitive, r = Radius des Symbols)
# -------------------------------------------------------------------------

def _pt(cx, cy, r, fx, fy):
    return (int(round(cx + fx * r)), int(round(cy + fy * r)))


def draw_currency(s, cx, cy, r, cur):
    """Zeichnet das Symbol einer Spielwährung mittig auf (cx, cy)."""
    cx, cy, r = int(cx), int(cy), max(4, int(r))
    lw = max(1, r // 5)
    dark = (40, 30, 30)
    if cur == "apple":
        pygame.draw.circle(s, (220, 50, 60), (cx, cy + r // 8), r - r // 8)
        pygame.draw.circle(s, (255, 150, 150), _pt(cx, cy, r, -0.35, -0.15), max(1, r // 4))
        pygame.draw.line(s, (110, 70, 40), _pt(cx, cy, r, 0, -0.55), _pt(cx, cy, r, 0.1, -1.0), lw)
        pygame.draw.ellipse(s, (90, 200, 90), pygame.Rect(cx + r // 8, cy - r, r // 2 + 1, r // 3 + 1))
    elif cur == "bone":
        col = (240, 236, 222)
        pygame.draw.line(s, col, _pt(cx, cy, r, -0.55, 0.55), _pt(cx, cy, r, 0.55, -0.55), max(2, r // 2))
        for fx, fy in ((-0.75, 0.45), (-0.45, 0.75), (0.75, -0.45), (0.45, -0.75)):
            pygame.draw.circle(s, col, _pt(cx, cy, r, fx, fy), max(2, r // 3))
    elif cur == "shard":
        pts = [_pt(cx, cy, r, 0, -1), _pt(cx, cy, r, 0.6, 0), _pt(cx, cy, r, 0, 1), _pt(cx, cy, r, -0.6, 0)]
        pygame.draw.polygon(s, (90, 230, 255), pts)
        pygame.draw.polygon(s, (220, 250, 255), [pts[0], pts[1], (cx, cy)])
        pygame.draw.polygon(s, (30, 90, 150), pts, lw)
    elif cur == "crystal":
        pts = [_pt(cx, cy, r, -0.5, -0.8), _pt(cx, cy, r, 0.5, -0.8), _pt(cx, cy, r, 0.95, -0.2),
               _pt(cx, cy, r, 0, 1), _pt(cx, cy, r, -0.95, -0.2)]
        pygame.draw.polygon(s, (200, 120, 255), pts)
        pygame.draw.line(s, (240, 210, 255), _pt(cx, cy, r, -0.95, -0.2), _pt(cx, cy, r, 0.95, -0.2), lw)
        pygame.draw.polygon(s, (90, 40, 140), pts, lw)
    elif cur == "tee":
        pygame.draw.polygon(s, (250, 250, 250), [_pt(cx, cy, r, -0.8, -0.9), _pt(cx, cy, r, 0.8, -0.9),
                                                 _pt(cx, cy, r, 0.15, -0.45), _pt(cx, cy, r, -0.15, -0.45)])
        pygame.draw.rect(s, (250, 250, 250), pygame.Rect(cx - max(1, r // 6), cy - r // 2, max(2, r // 3), r + r // 2))
        pygame.draw.circle(s, (90, 200, 110), (cx, cy + r), max(1, r // 4))
    elif cur == "pin":
        pygame.draw.circle(s, (248, 248, 244), (cx, cy - r // 2), max(2, r // 3))
        pygame.draw.ellipse(s, (248, 248, 244), pygame.Rect(cx - r // 2, cy - r // 4, r, r + r // 4))
        pygame.draw.rect(s, (216, 60, 60), pygame.Rect(cx - r // 3, cy - r // 4 + 1, 2 * (r // 3) + 1, max(1, r // 5)))
    elif cur == "chalk":
        pygame.draw.rect(s, (70, 150, 230), pygame.Rect(cx - r + r // 4, cy - r // 2, 2 * r - r // 2, r))
        pygame.draw.rect(s, (40, 100, 170), pygame.Rect(cx - r + r // 4, cy - r // 2, 2 * r - r // 2, r), lw)
        pygame.draw.circle(s, (30, 70, 130), (cx, cy), max(1, r // 4))
    elif cur == "pawn":
        col = (246, 240, 226)
        pygame.draw.circle(s, col, (cx, cy - r // 2), max(2, r // 3))
        pygame.draw.polygon(s, col, [_pt(cx, cy, r, -0.25, -0.25), _pt(cx, cy, r, 0.25, -0.25),
                                     _pt(cx, cy, r, 0.55, 0.7), _pt(cx, cy, r, -0.55, 0.7)])
        pygame.draw.rect(s, col, pygame.Rect(cx - int(r * 0.75), cy + int(r * 0.65), int(r * 1.5) + 1, max(2, r // 3)))
    elif cur == "crown":
        pts = [_pt(cx, cy, r, -0.9, 0.6), _pt(cx, cy, r, -0.9, -0.5), _pt(cx, cy, r, -0.45, 0),
               _pt(cx, cy, r, 0, -0.8), _pt(cx, cy, r, 0.45, 0), _pt(cx, cy, r, 0.9, -0.5),
               _pt(cx, cy, r, 0.9, 0.6)]
        pygame.draw.polygon(s, (250, 205, 70), pts)
        pygame.draw.polygon(s, (150, 100, 20), pts, lw)
    elif cur == "tile":
        rect = pygame.Rect(cx - r + 1, cy - r + 1, 2 * r - 1, 2 * r - 1)
        pygame.draw.rect(s, (237, 194, 46), rect, border_radius=max(2, r // 3))
        pygame.draw.rect(s, (255, 236, 160), rect.inflate(-2 * max(2, r // 2), -2 * max(2, r // 2)),
                         border_radius=max(1, r // 5))
    elif cur == "flag":
        pygame.draw.line(s, (220, 220, 230), _pt(cx, cy, r, -0.4, -0.9), _pt(cx, cy, r, -0.4, 0.9), lw + 1)
        pygame.draw.polygon(s, (235, 90, 90), [_pt(cx, cy, r, -0.35, -0.9), _pt(cx, cy, r, 0.8, -0.45),
                                               _pt(cx, cy, r, -0.35, 0.05)])
        pygame.draw.line(s, (220, 220, 230), _pt(cx, cy, r, -0.85, 0.9), _pt(cx, cy, r, 0.45, 0.9), lw + 1)
    elif cur == "ring":
        pygame.draw.circle(s, (240, 80, 80), (cx, cy), r)
        pygame.draw.circle(s, (250, 250, 250), (cx, cy), max(2, r * 2 // 3))
        pygame.draw.circle(s, (240, 80, 80), (cx, cy), max(1, r // 3))
    elif cur == "brick":
        rect = pygame.Rect(cx - r, cy - r // 2 - 1, 2 * r + 1, r + 2)
        pygame.draw.rect(s, (214, 96, 64), rect, border_radius=max(1, r // 5))
        pygame.draw.line(s, (255, 170, 140), (rect.x + 2, rect.y + 2), (rect.right - 3, rect.y + 2), 1)
        pygame.draw.line(s, (130, 50, 30), (cx, rect.y), (cx, rect.bottom - 1), 1)
    elif cur == "feather":
        pts = [_pt(cx, cy, r, -0.6, 0.6), _pt(cx, cy, r, -0.12, 0.4), _pt(cx, cy, r, 0.34, 0.19),
               _pt(cx, cy, r, 0.6, -0.23), _pt(cx, cy, r, 0.75, -0.75), _pt(cx, cy, r, 0.23, -0.6),
               _pt(cx, cy, r, -0.19, -0.34), _pt(cx, cy, r, -0.4, 0.12)]
        pygame.draw.polygon(s, (235, 240, 250), pts)
        pygame.draw.polygon(s, (150, 160, 190), pts, lw)
        pygame.draw.line(s, (170, 130, 80), _pt(cx, cy, r, -0.85, 0.85), _pt(cx, cy, r, 0.62, -0.62), lw)
    else:
        pygame.draw.circle(s, ui.GOLD, (cx, cy), r)
        pygame.draw.circle(s, dark, (cx, cy), r, lw)


def _fit(fnt, text, room):
    if fnt.size(text)[0] <= room:
        return text
    while text and fnt.size(text + "…")[0] > room:
        text = text[:-1]
    return text.rstrip() + "…" if text else ""


# -------------------------------------------------------------------------
#  Shop-Screen
# -------------------------------------------------------------------------

class ShopScreen(_Screen):
    """Skins eines Spiels ansehen, kaufen und auswählen."""

    name = "Shop"

    def __init__(self, surface, width, height, app, game_cls, on_close=None):
        self.game_cls = game_cls
        self.key = game_cls.highscore_key
        self.on_close = on_close
        self.anim = 0.0
        self.toast = 0.0
        self._hover = None
        super().__init__(surface, width, height, app)
        self.accent = ui.game_color(game_cls.__name__)
        self.name = t("shop.name")
        self.cur = skins.currency(self.key)
        self.items = skins.items(self.key)
        self.cursor = max(0, skins.ids(self.key).index(skins.selected(self.key)))
        self._build()

    # ----- Layout ---------------------------------------------------------

    def on_surface_changed(self):
        self._build()

    def _build(self):
        W, H = self.width, self.height
        compact = H < 420
        self._title_font = ui.font(26 if compact else 30, bold=True)
        self._bal_font = ui.font(15 if compact else 17, bold=True)
        self._name_font = ui.font(12 if compact else 14)
        self._price_font = ui.font(11 if compact else 13, bold=True)
        self._detail_font = ui.font(15 if compact else 18, bold=True)
        self._btn_font = ui.font(14 if compact else 16, bold=True)
        top = 88 if compact else 98
        gw = min(W - 36, 760)
        gap = max(6, W // 100)
        detail_h = (34 if compact else 44)
        bottom = H - (30 if compact else 36)
        rows = (len(self.items) + COLS - 1) // COLS
        avail = bottom - top - detail_h - gap * 2
        cw = (gw - gap * (COLS - 1)) / COLS
        ch = min(cw * 0.92, (avail - gap * (rows - 1)) / rows)
        self.grid = []
        x0 = W // 2 - gw / 2
        for i in range(len(self.items)):
            gx, gy = i % COLS, i // COLS
            self.grid.append(pygame.Rect(int(x0 + gx * (cw + gap)), int(top + gy * (ch + gap)),
                                         int(cw), int(ch)))
        dy = self.grid[-1].bottom + gap * 2
        self.detail = pygame.Rect(W // 2 - gw // 2, dy, gw, detail_h)
        bw = int(gw * 0.34)
        self.buy_rect = pygame.Rect(self.detail.right - bw - 4, dy + 4, bw, detail_h - 8)

    # ----- Logik ----------------------------------------------------------

    def update(self, dt):
        self.anim += dt
        if self.toast > 0:
            self.toast = max(0.0, self.toast - dt)

    def _close(self):
        if self.on_close:
            self.on_close()
        else:
            self.app.back_to_menu()

    def _activate(self, i):
        it = self.items[i]
        sid = it["id"]
        if sid in skins.owned(self.key):
            if skins.selected(self.key) != sid:
                skins.select(self.key, sid)
            self.play_sound("select")
            return
        if skins.buy(self.key, sid):
            self.play_sound("win")
            r = self.grid[i]
            ui.spawn_burst(r.centerx, r.centery, self.accent)
        else:
            self.play_sound("hit")
            self.toast = 1.6

    def _move(self, d):
        self.cursor = (self.cursor + d) % len(self.items)
        self.play_sound("move")

    def handle_event(self, event):
        n = len(self.items)
        if event.kind == InputEvent.KEYDOWN:
            k = event.key
            if k == "Escape":
                self._close()
            elif k in ("Return", "space"):
                self._activate(self.cursor)
            elif k == "Left" or self.is_action(k, "left"):
                self._move(-1)
            elif k == "Right" or self.is_action(k, "right"):
                self._move(1)
            elif k == "Up" or self.is_action(k, "up"):
                self._move(-COLS if n > COLS else -1)
            elif k == "Down" or self.is_action(k, "down"):
                self._move(COLS if n > COLS else 1)
        elif event.kind == InputEvent.MOUSEMOVE:
            self._hover = None
            for i, rc in enumerate(self.grid):
                if rc.collidepoint(event.pos):
                    self._hover = ("card", i)
            if self.buy_rect.collidepoint(event.pos):
                self._hover = ("buy", 0)
        elif event.kind == InputEvent.MOUSEDOWN:
            for i, rc in enumerate(self.grid):
                if rc.collidepoint(event.pos):
                    self.cursor = i
                    if self.items[i]["id"] in skins.owned(self.key):
                        self._activate(i)
                    else:
                        self.play_sound("move")
                    return
            if self.buy_rect.collidepoint(event.pos):
                self._activate(self.cursor)

    # ----- Zeichnen -------------------------------------------------------

    def _preview(self, s, rect, params):
        fn = getattr(self.game_cls, "skin_preview", None)
        if fn is None:
            return
        clip = s.get_clip()
        s.set_clip(rect.clip(clip) if clip else rect)
        try:
            fn(s, rect, params, self.anim)
        finally:
            s.set_clip(clip)

    def draw(self):
        s = self.surface
        W, H = self.width, self.height
        ui.draw_background(s, W, H, stars=False)
        ui.draw_title(s, W, str(self.game_cls.name), subtitle=t("shop.subtitle"),
                      y=26, big=self._title_font, accent=self.accent)
        own = skins.owned(self.key)
        sel = skins.selected(self.key)
        coins = skins.balance(self.key)
        # Raster
        for i, rc in enumerate(self.grid):
            it = self.items[i]
            sid = it["id"]
            mine = sid in own
            chosen = sid == sel
            cur = i == self.cursor
            hover = self._hover == ("card", i)
            pygame.draw.rect(s, ui.BTN_SEL if (cur or hover) else ui.BTN, rc, border_radius=10)
            name = self._name_font.render(
                _fit(self._name_font, t("skin.%s.%s" % (self.key, sid)), rc.w - 8),
                True, ui.TEXT if mine else ui.TEXT_DIM)
            ny = rc.bottom - name.get_height() - 4
            prev = pygame.Rect(rc.x + 6, rc.y + 6, rc.w - 12, ny - rc.y - 8)
            if prev.w > 4 and prev.h > 4:
                self._preview(s, prev, it["p"])
                if not mine:
                    veil = pygame.Surface(prev.size, pygame.SRCALPHA)
                    veil.fill((*ui.BTN, 120))
                    s.blit(veil, prev.topleft)
            s.blit(name, name.get_rect(midbottom=(rc.centerx, rc.bottom - 4)))
            border = self.accent if (cur or chosen) else ui.BORDER
            pygame.draw.rect(s, border, rc, 2 if (cur or chosen) else 1, border_radius=10)
            if chosen:
                pygame.draw.circle(s, self.accent, (rc.right - 11, rc.y + 11), 7)
                pygame.draw.lines(s, ui.BG_TOP, False, [(rc.right - 14, rc.y + 11),
                                                        (rc.right - 12, rc.y + 14),
                                                        (rc.right - 8, rc.y + 8)], 2)
            elif not mine:
                pim = self._price_font.render(str(it["price"]), True,
                                              ui.GOLD if coins >= it["price"] else ui.TEXT_FAINT)
                pr = pim.get_rect(topright=(rc.right - 6, rc.y + 5))
                plate = pr.inflate(pim.get_height() + 8, 4)
                plate.right = rc.right - 3
                pygame.draw.rect(s, ui.PANEL, plate, border_radius=plate.h // 2)
                s.blit(pim, pr)
                rr = max(4, pim.get_height() // 2 - 1)
                draw_currency(s, pr.x - rr - 3, pr.centery, rr, self.cur)
        # Detailzeile: Guthaben (Symbol + Zahl) | Skin-Name | Knopf
        d = self.detail
        ui.draw_panel(s, d, radius=10, shadow=False)
        it = self.items[self.cursor]
        sid = it["id"]
        cimg = self._bal_font.render(str(coins), True, ui.GOLD)
        r = max(6, cimg.get_height() // 2 - 1)
        draw_currency(s, d.x + 12 + r, d.centery, r, self.cur)
        s.blit(cimg, cimg.get_rect(midleft=(d.x + 2 * r + 18, d.centery)))
        sep = d.x + 2 * r + 30 + cimg.get_width()
        pygame.draw.line(s, ui.BORDER, (sep - 6, d.y + 8), (sep - 6, d.bottom - 9))
        nm = self._detail_font.render(
            _fit(self._detail_font, t("skin.%s.%s" % (self.key, sid)), self.buy_rect.x - sep - 10),
            True, ui.TEXT)
        s.blit(nm, nm.get_rect(midleft=(sep + 4, d.centery)))
        if sid == sel:
            label, on = t("shop.chosen"), False
        elif sid in own:
            label, on = t("shop.choose"), True
        else:
            label = t("shop.buy", n=it["price"])
            on = coins >= it["price"]
        b = self.buy_rect
        hover = self._hover == ("buy", 0)
        pygame.draw.rect(s, (ui.mix(self.accent, ui.BTN, 0.25) if on else ui.BTN), b,
                         border_radius=8)
        pygame.draw.rect(s, self.accent if (on or hover) else ui.BORDER, b, 1, border_radius=8)
        bimg = self._btn_font.render(_fit(self._btn_font, label, b.w - 10), True,
                                     ui.TEXT if on else ui.TEXT_DIM)
        s.blit(bimg, bimg.get_rect(center=b.center))
        ui.draw_footer(s, W, H, _fit(ui.font(13), t("shop.hint"), W - 20))
        # "Zu wenig ..." kurz über der Detailzeile
        if self.toast > 0:
            fnt = ui.font(13, bold=True)
            msg = _fit(fnt, t("shop.too_poor", cur=t("cur." + self.cur)), W - 20)
            img = fnt.render(msg, True, (240, 110, 110))
            s.blit(img, img.get_rect(midbottom=(W // 2, d.top - 3)))
