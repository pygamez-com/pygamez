/*
 * skinshop.js - Shop-Screen eines Spiels + die 14 Währungs-Symbole
 * ================================================================
 * Nachbau von skinshop.py. Knopf "Shop" im Vorspiel-Screen (app.js).
 *
 * Oben ein Raster mit allen Skins (Vorschau, Name, Preis bzw. Haken), darunter
 * die Detailzeile mit Guthaben, Skin-Name und dem Knopf Kaufen / Auswählen.
 * Die Vorschau zeichnet das Spiel selbst über die statische Methode
 * skinPreview(ctx, rect, params, anim) seiner Klasse. Daten: skins.js.
 */
(function () {
  "use strict";

  const PG = window.PG;
  const { ui, draw, t } = PG;
  const COLS = 4;

  // ---------------------------------------------------------------------
  //  Währungs-Symbole (reine Primitive, r = Radius des Symbols)
  // ---------------------------------------------------------------------
  function pt(cx, cy, r, fx, fy) {
    return [Math.round(cx + fx * r), Math.round(cy + fy * r)];
  }
  const fl = Math.floor;

  /** Zeichnet das Symbol einer Spielwährung mittig auf (cx, cy). */
  function drawCurrency(ctx, cx, cy, r, cur) {
    cx = Math.trunc(cx);
    cy = Math.trunc(cy);
    r = Math.max(4, Math.trunc(r));
    const lw = Math.max(1, fl(r / 5));
    const dark = [40, 30, 30];
    if (cur === "apple") {
      draw.circle(ctx, [220, 50, 60], [cx, cy + fl(r / 8)], r - fl(r / 8));
      draw.circle(ctx, [255, 150, 150], pt(cx, cy, r, -0.35, -0.15), Math.max(1, fl(r / 4)));
      draw.line(ctx, [110, 70, 40], pt(cx, cy, r, 0, -0.55), pt(cx, cy, r, 0.1, -1.0), lw);
      draw.ellipse(ctx, [90, 200, 90], [cx + fl(r / 8), cy - r, fl(r / 2) + 1, fl(r / 3) + 1]);
    } else if (cur === "bone") {
      const col = [240, 236, 222];
      draw.line(ctx, col, pt(cx, cy, r, -0.55, 0.55), pt(cx, cy, r, 0.55, -0.55), Math.max(2, fl(r / 2)));
      for (const [fx, fy] of [[-0.75, 0.45], [-0.45, 0.75], [0.75, -0.45], [0.45, -0.75]]) {
        draw.circle(ctx, col, pt(cx, cy, r, fx, fy), Math.max(2, fl(r / 3)));
      }
    } else if (cur === "shard") {
      const pts = [pt(cx, cy, r, 0, -1), pt(cx, cy, r, 0.6, 0), pt(cx, cy, r, 0, 1), pt(cx, cy, r, -0.6, 0)];
      draw.polygon(ctx, [90, 230, 255], pts);
      draw.polygon(ctx, [220, 250, 255], [pts[0], pts[1], [cx, cy]]);
      draw.polygon(ctx, [30, 90, 150], pts, lw);
    } else if (cur === "crystal") {
      const pts = [pt(cx, cy, r, -0.5, -0.8), pt(cx, cy, r, 0.5, -0.8), pt(cx, cy, r, 0.95, -0.2),
        pt(cx, cy, r, 0, 1), pt(cx, cy, r, -0.95, -0.2)];
      draw.polygon(ctx, [200, 120, 255], pts);
      draw.line(ctx, [240, 210, 255], pt(cx, cy, r, -0.95, -0.2), pt(cx, cy, r, 0.95, -0.2), lw);
      draw.polygon(ctx, [90, 40, 140], pts, lw);
    } else if (cur === "tee") {
      draw.polygon(ctx, [250, 250, 250], [pt(cx, cy, r, -0.8, -0.9), pt(cx, cy, r, 0.8, -0.9),
        pt(cx, cy, r, 0.15, -0.45), pt(cx, cy, r, -0.15, -0.45)]);
      draw.rect(ctx, [250, 250, 250], [cx - Math.max(1, fl(r / 6)), cy - fl(r / 2), Math.max(2, fl(r / 3)), r + fl(r / 2)]);
      draw.circle(ctx, [90, 200, 110], [cx, cy + r], Math.max(1, fl(r / 4)));
    } else if (cur === "pin") {
      draw.circle(ctx, [248, 248, 244], [cx, cy - fl(r / 2)], Math.max(2, fl(r / 3)));
      draw.ellipse(ctx, [248, 248, 244], [cx - fl(r / 2), cy - fl(r / 4), r, r + fl(r / 4)]);
      draw.rect(ctx, [216, 60, 60], [cx - fl(r / 3), cy - fl(r / 4) + 1, 2 * fl(r / 3) + 1, Math.max(1, fl(r / 5))]);
    } else if (cur === "chalk") {
      const rc = [cx - r + fl(r / 4), cy - fl(r / 2), 2 * r - fl(r / 2), r];
      draw.rect(ctx, [70, 150, 230], rc);
      draw.rect(ctx, [40, 100, 170], rc, lw);
      draw.circle(ctx, [30, 70, 130], [cx, cy], Math.max(1, fl(r / 4)));
    } else if (cur === "pawn") {
      const col = [246, 240, 226];
      draw.circle(ctx, col, [cx, cy - fl(r / 2)], Math.max(2, fl(r / 3)));
      draw.polygon(ctx, col, [pt(cx, cy, r, -0.25, -0.25), pt(cx, cy, r, 0.25, -0.25),
        pt(cx, cy, r, 0.55, 0.7), pt(cx, cy, r, -0.55, 0.7)]);
      draw.rect(ctx, col, [cx - Math.trunc(r * 0.75), cy + Math.trunc(r * 0.65), Math.trunc(r * 1.5) + 1, Math.max(2, fl(r / 3))]);
    } else if (cur === "crown") {
      const pts = [pt(cx, cy, r, -0.9, 0.6), pt(cx, cy, r, -0.9, -0.5), pt(cx, cy, r, -0.45, 0),
        pt(cx, cy, r, 0, -0.8), pt(cx, cy, r, 0.45, 0), pt(cx, cy, r, 0.9, -0.5), pt(cx, cy, r, 0.9, 0.6)];
      draw.polygon(ctx, [250, 205, 70], pts);
      draw.polygon(ctx, [150, 100, 20], pts, lw);
    } else if (cur === "tile") {
      const rc = new PG.Rect(cx - r + 1, cy - r + 1, 2 * r - 1, 2 * r - 1);
      draw.rect(ctx, [237, 194, 46], rc, 0, Math.max(2, fl(r / 3)));
      const k = Math.max(2, fl(r / 2));
      draw.rect(ctx, [255, 236, 160], rc.inflate(-2 * k, -2 * k), 0, Math.max(1, fl(r / 5)));
    } else if (cur === "flag") {
      draw.line(ctx, [220, 220, 230], pt(cx, cy, r, -0.4, -0.9), pt(cx, cy, r, -0.4, 0.9), lw + 1);
      draw.polygon(ctx, [235, 90, 90], [pt(cx, cy, r, -0.35, -0.9), pt(cx, cy, r, 0.8, -0.45), pt(cx, cy, r, -0.35, 0.05)]);
      draw.line(ctx, [220, 220, 230], pt(cx, cy, r, -0.85, 0.9), pt(cx, cy, r, 0.45, 0.9), lw + 1);
    } else if (cur === "ring") {
      draw.circle(ctx, [240, 80, 80], [cx, cy], r);
      draw.circle(ctx, [250, 250, 250], [cx, cy], Math.max(2, fl((r * 2) / 3)));
      draw.circle(ctx, [240, 80, 80], [cx, cy], Math.max(1, fl(r / 3)));
    } else if (cur === "brick") {
      const rc = new PG.Rect(cx - r, cy - fl(r / 2) - 1, 2 * r + 1, r + 2);
      draw.rect(ctx, [214, 96, 64], rc, 0, Math.max(1, fl(r / 5)));
      draw.line(ctx, [255, 170, 140], [rc.x + 2, rc.y + 2], [rc.right - 3, rc.y + 2], 1);
      draw.line(ctx, [130, 50, 30], [cx, rc.y], [cx, rc.bottom - 1], 1);
    } else if (cur === "feather") {
      const pts = [pt(cx, cy, r, -0.6, 0.6), pt(cx, cy, r, -0.12, 0.4), pt(cx, cy, r, 0.34, 0.19),
        pt(cx, cy, r, 0.6, -0.23), pt(cx, cy, r, 0.75, -0.75), pt(cx, cy, r, 0.23, -0.6),
        pt(cx, cy, r, -0.19, -0.34), pt(cx, cy, r, -0.4, 0.12)];
      draw.polygon(ctx, [235, 240, 250], pts);
      draw.polygon(ctx, [150, 160, 190], pts, lw);
      draw.line(ctx, [170, 130, 80], pt(cx, cy, r, -0.85, 0.85), pt(cx, cy, r, 0.62, -0.62), lw);
    } else {
      draw.circle(ctx, ui.GOLD, [cx, cy], r);
      draw.circle(ctx, dark, [cx, cy], r, lw);
    }
  }
  PG.drawCurrency = drawCurrency;

  /** Kürzt text mit "…", bis er in room Pixel passt. */
  function fit(fnt, text, room) {
    if (fnt.width(text) <= room) return text;
    while (text && fnt.width(text + "…") > room) text = text.slice(0, -1);
    return text ? text.replace(/\s+$/, "") + "…" : "";
  }

  // ---------------------------------------------------------------------
  //  Shop-Screen
  // ---------------------------------------------------------------------
  class ShopScreen {
    constructor(app, entry, onClose) {
      this.app = app;
      this.entry = entry;
      this.isMenu = true;
      this.gameOver = false;
      this.paused = false;
      this.cls = entry.cls;
      this.key = entry.meta.key;
      this.onClose = onClose || null;
      this.anim = 0;
      this.toast = 0;
      this.hover = null;
      this.width = PG.W;
      this.height = PG.H;
      this.accent = ui.gameColor(entry.id);
      this.name = t("shop.name");
      this.cur = PG.skins.currency(this.key);
      this.items = PG.skins.items(this.key);
      this.cursor = Math.max(0, PG.skins.ids(this.key).indexOf(PG.skins.selected(this.key)));
      this.build();
    }

    get wantsEscape() {
      return true;
    }

    isAction(key, action) {
      return ["p1", "p2"].some((p) => (PG.CONTROLS[p] || {})[action] === key);
    }

    // ----- Layout ---------------------------------------------------------
    build() {
      const W = this.width, H = this.height;
      const compact = H < 420;
      this.titleFont = ui.font(compact ? 26 : 30, true);
      this.balFont = ui.font(compact ? 15 : 17, true);
      this.nameFont = ui.font(compact ? 12 : 14);
      this.priceFont = ui.font(compact ? 11 : 13, true);
      this.detailFont = ui.font(compact ? 15 : 18, true);
      this.btnFont = ui.font(compact ? 14 : 16, true);
      const top = compact ? 88 : 98;
      const gw = Math.min(W - 36, 760);
      const gap = Math.max(6, fl(W / 100));
      const detailH = compact ? 34 : 44;
      const bottom = H - (compact ? 30 : 36);
      const rows = fl((this.items.length + COLS - 1) / COLS);
      const avail = bottom - top - detailH - gap * 2;
      const cw = (gw - gap * (COLS - 1)) / COLS;
      const ch = Math.min(cw * 0.92, (avail - gap * (rows - 1)) / rows);
      this.grid = [];
      const x0 = fl(W / 2) - gw / 2;
      for (let i = 0; i < this.items.length; i++) {
        const gx = i % COLS, gy = fl(i / COLS);
        this.grid.push(new PG.Rect(Math.trunc(x0 + gx * (cw + gap)), Math.trunc(top + gy * (ch + gap)),
          Math.trunc(cw), Math.trunc(ch)));
      }
      const dy = this.grid[this.grid.length - 1].bottom + gap * 2;
      this.detail = new PG.Rect(fl(W / 2) - fl(gw / 2), dy, gw, detailH);
      const bw = Math.trunc(gw * 0.34);
      this.buyRect = new PG.Rect(this.detail.right - bw - 4, dy + 4, bw, detailH - 8);
    }

    // ----- Logik ----------------------------------------------------------
    update(dt) {
      this.anim += dt || 0;
      if (this.toast > 0) this.toast = Math.max(0, this.toast - (dt || 0));
    }

    close() {
      if (this.onClose) this.onClose();
      else this.app.backToMenu();
    }

    activate(i) {
      const sid = this.items[i].id;
      if (PG.skins.owned(this.key).indexOf(sid) >= 0) {
        if (PG.skins.selected(this.key) !== sid) PG.skins.select(this.key, sid);
        PG.audio.play("select");
        return;
      }
      if (PG.skins.buy(this.key, sid)) {
        PG.audio.play("win");
        const r = this.grid[i];
        ui.spawnBurst(r.centerx, r.centery, this.accent);
      } else {
        PG.audio.play("hit");
        this.toast = 1.6;
      }
    }

    move(d) {
      this.cursor = PG.mod(this.cursor + d, this.items.length);
      PG.audio.play("move");
    }

    handleEvent(e) {
      const n = this.items.length;
      if (e.kind === "keydown") {
        const k = e.key;
        if (k === "Escape") this.close();
        else if (k === "Return" || k === "space" || k === "KP_Enter") this.activate(this.cursor);
        else if (k === "Left" || this.isAction(k, "left")) this.move(-1);
        else if (k === "Right" || this.isAction(k, "right")) this.move(1);
        else if (k === "Up" || this.isAction(k, "up")) this.move(n > COLS ? -COLS : -1);
        else if (k === "Down" || this.isAction(k, "down")) this.move(n > COLS ? COLS : 1);
      } else if (e.kind === "mousemove") {
        this.hover = null;
        this.grid.forEach((rc, i) => {
          if (rc.collidepoint(e.pos)) this.hover = "card" + i;
        });
        if (this.buyRect.collidepoint(e.pos)) this.hover = "buy";
        this.app.canvas.style.cursor = this.hover ? "pointer" : "";
      } else if (e.kind === "mousedown") {
        for (let i = 0; i < this.grid.length; i++) {
          if (this.grid[i].collidepoint(e.pos)) {
            this.cursor = i;
            if (PG.skins.owned(this.key).indexOf(this.items[i].id) >= 0) this.activate(i);
            else PG.audio.play("move");
            return;
          }
        }
        if (this.buyRect.collidepoint(e.pos)) this.activate(this.cursor);
      }
    }

    // ----- Zeichnen -------------------------------------------------------
    preview(ctx, rect, params) {
      const fn = this.cls && this.cls.skinPreview;
      if (typeof fn !== "function") return;
      ctx.save();
      ctx.beginPath();
      ctx.rect(rect.x, rect.y, rect.w, rect.h);
      ctx.clip();
      try {
        fn.call(this.cls, ctx, rect, params, this.anim);
      } catch (err) {
        console.error(err);
      }
      ctx.restore();
    }

    draw(ctx) {
      const W = this.width, H = this.height;
      ui.drawBackground(ctx, W, H, false);
      ui.drawTitle(ctx, W, PG.gameName(this.entry), { subtitle: t("shop.subtitle"), y: 26, big: this.titleFont, accent: this.accent });
      const own = PG.skins.owned(this.key);
      const sel = PG.skins.selected(this.key);
      const coins = PG.skins.balance(this.key);
      // Raster
      this.grid.forEach((rc, i) => {
        const it = this.items[i];
        const sid = it.id;
        const mine = own.indexOf(sid) >= 0;
        const chosen = sid === sel;
        const cur = i === this.cursor;
        const hover = this.hover === "card" + i;
        draw.rect(ctx, cur || hover ? ui.BTN_SEL : ui.BTN, rc, 0, 10);
        const nameStr = fit(this.nameFont, t("skin." + this.key + "." + sid), rc.w - 8);
        const ny = rc.bottom - this.nameFont.height - 4;
        const prev = new PG.Rect(rc.x + 6, rc.y + 6, rc.w - 12, ny - rc.y - 8);
        if (prev.w > 4 && prev.h > 4) {
          this.preview(ctx, prev, it.p);
          if (!mine) draw.rect(ctx, [...ui.BTN.slice(0, 3), 120], prev);
        }
        ui.text(ctx, nameStr, rc.centerx, rc.bottom - 4, this.nameFont, mine ? ui.TEXT : ui.TEXT_DIM, "midbottom");
        const sel2 = cur || chosen;
        draw.rect(ctx, sel2 ? this.accent : ui.BORDER, rc, sel2 ? 2 : 1, 10);
        if (chosen) {
          draw.circle(ctx, this.accent, [rc.right - 11, rc.y + 11], 7);
          draw.lines(ctx, ui.BG_TOP, false, [[rc.right - 14, rc.y + 11], [rc.right - 12, rc.y + 14], [rc.right - 8, rc.y + 8]], 2);
        } else if (!mine) {
          const pf = this.priceFont;
          const str = String(it.price);
          const pw = pf.width(str), ph = pf.height;
          const pr = new PG.Rect(rc.right - 6 - pw, rc.y + 5, pw, ph);
          const plate = pr.inflate(ph + 8, 4);
          plate.right = rc.right - 3;
          draw.rect(ctx, ui.PANEL, plate, 0, fl(plate.h / 2));
          ui.text(ctx, str, pr.x, pr.y, pf, coins >= it.price ? ui.GOLD : ui.TEXT_FAINT);
          const rr = Math.max(4, fl(ph / 2) - 1);
          drawCurrency(ctx, pr.x - rr - 3, pr.centery, rr, this.cur);
        }
      });
      // Detailzeile: Guthaben (Symbol + Zahl) | Skin-Name | Knopf
      const d = this.detail;
      ui.drawPanel(ctx, d, { radius: 10, shadow: false });
      const it = this.items[this.cursor];
      const sid = it.id;
      const cstr = String(coins);
      const r = Math.max(6, fl(this.balFont.height / 2) - 1);
      drawCurrency(ctx, d.x + 12 + r, d.centery, r, this.cur);
      ui.text(ctx, cstr, d.x + 2 * r + 18, d.centery, this.balFont, ui.GOLD, "midleft");
      const sep = d.x + 2 * r + 30 + this.balFont.width(cstr);
      draw.line(ctx, ui.BORDER, [sep - 6, d.y + 8], [sep - 6, d.bottom - 9]);
      const nm = fit(this.detailFont, t("skin." + this.key + "." + sid), this.buyRect.x - sep - 10);
      ui.text(ctx, nm, sep + 4, d.centery, this.detailFont, ui.TEXT, "midleft");
      let label, on;
      if (sid === sel) {
        label = t("shop.chosen");
        on = false;
      } else if (own.indexOf(sid) >= 0) {
        label = t("shop.choose");
        on = true;
      } else {
        label = t("shop.buy", { n: it.price });
        on = coins >= it.price;
      }
      const b = this.buyRect;
      const hover = this.hover === "buy";
      draw.rect(ctx, on ? ui.mix(this.accent, ui.BTN, 0.25) : ui.BTN, b, 0, 8);
      draw.rect(ctx, on || hover ? this.accent : ui.BORDER, b, 1, 8);
      ui.text(ctx, fit(this.btnFont, label, b.w - 10), b.centerx, b.centery, this.btnFont, on ? ui.TEXT : ui.TEXT_DIM, "center");
      ui.drawFooter(ctx, W, H, fit(ui.font(13), t("shop.hint"), W - 20));
      // "Zu wenig ..." kurz über der Detailzeile
      if (this.toast > 0) {
        const fnt = ui.font(13, true);
        const msg = fit(fnt, t("shop.too_poor", { cur: t("cur." + this.cur) }), W - 20);
        ui.text(ctx, msg, fl(W / 2), d.top - 3, fnt, [240, 110, 110], "midbottom");
      }
    }
  }
  PG.ShopScreen = ShopScreen;
  PG.shopFit = fit;
})();
