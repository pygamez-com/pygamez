//! shop.rs
//! =======
//! Der Shop-Screen eines Spiels (Knopf "Shop" im Vorspiel-Screen) und die
//! Symbole der 14 Spielwaehrungen - Zeile fuer Zeile aus `skinshop.py`.
//!
//! Oben steht der Titel, darunter ein Raster mit allen Skins (Vorschau,
//! Name, Preis bzw. Haken) und unten die Detailzeile mit Guthaben, Name und
//! Kaufen / Auswaehlen. Die Vorschau zeichnet das Spiel selbst
//! (`pgz_games::skinprev::skin_preview`). Daten: `pgz_core::skins`.

use pgz_core::i18n::{t, tf};
use pgz_core::skins::{self, Skin};
use pgz_engine::dailyarchive::fit_text;
use pgz_engine::game::{Game, GameBase, GameInfo, InputEvent, Kind};
use pgz_engine::pg::{self, draw, Color, Font, Rect, RectExt, SurfExt, Surface};
use pgz_engine::shell::{self, Cmd};
use pgz_engine::{py, ui};

const COLS: usize = 4;

// ---------------------------------------------------------------------------
//  Waehrungs-Symbole (reine Primitive, r = Radius des Symbols)
// ---------------------------------------------------------------------------

/// `_pt(cx, cy, r, fx, fy)`
fn pt(cx: i32, cy: i32, r: i32, fx: f64, fy: f64) -> (i32, i32) {
    (py::roundi(cx as f64 + fx * r as f64), py::roundi(cy as f64 + fy * r as f64))
}

/// `draw_currency(s, cx, cy, r, cur)` - Symbol einer Spielwaehrung mittig
/// auf (cx, cy).
pub fn draw_currency(s: &mut Surface, cx: i32, cy: i32, r: i32, cur: &str) {
    let r = 4.max(r);
    let lw = 1.max(r / 5);
    let dark = (40u8, 30u8, 30u8);
    let p = |fx: f64, fy: f64| pt(cx, cy, r, fx, fy);
    match cur {
        "apple" => {
            draw::circle(s, (220u8, 50u8, 60u8), (cx, cy + r / 8), r - r / 8, 0);
            draw::circle(s, (255u8, 150u8, 150u8), p(-0.35, -0.15), 1.max(r / 4), 0);
            draw::line(s, (110u8, 70u8, 40u8), p(0.0, -0.55), p(0.1, -1.0), lw);
            draw::ellipse(s, (90u8, 200u8, 90u8), Rect::new(cx + r / 8, cy - r, r / 2 + 1, r / 3 + 1), 0);
        }
        "bone" => {
            let col = (240u8, 236u8, 222u8);
            draw::line(s, col, p(-0.55, 0.55), p(0.55, -0.55), 2.max(r / 2));
            for (fx, fy) in [(-0.75, 0.45), (-0.45, 0.75), (0.75, -0.45), (0.45, -0.75)] {
                draw::circle(s, col, p(fx, fy), 2.max(r / 3), 0);
            }
        }
        "shard" => {
            let pts = [p(0.0, -1.0), p(0.6, 0.0), p(0.0, 1.0), p(-0.6, 0.0)];
            draw::polygon(s, (90u8, 230u8, 255u8), &pts, 0);
            draw::polygon(s, (220u8, 250u8, 255u8), &[pts[0], pts[1], (cx, cy)], 0);
            draw::polygon(s, (30u8, 90u8, 150u8), &pts, lw);
        }
        "crystal" => {
            let pts = [p(-0.5, -0.8), p(0.5, -0.8), p(0.95, -0.2), p(0.0, 1.0), p(-0.95, -0.2)];
            draw::polygon(s, (200u8, 120u8, 255u8), &pts, 0);
            draw::line(s, (240u8, 210u8, 255u8), p(-0.95, -0.2), p(0.95, -0.2), lw);
            draw::polygon(s, (90u8, 40u8, 140u8), &pts, lw);
        }
        "tee" => {
            draw::polygon(s, (250u8, 250u8, 250u8), &[p(-0.8, -0.9), p(0.8, -0.9), p(0.15, -0.45), p(-0.15, -0.45)], 0);
            draw::rect(s, (250u8, 250u8, 250u8), Rect::new(cx - 1.max(r / 6), cy - r / 2, 2.max(r / 3), r + r / 2), 0);
            draw::circle(s, (90u8, 200u8, 110u8), (cx, cy + r), 1.max(r / 4), 0);
        }
        "pin" => {
            draw::circle(s, (248u8, 248u8, 244u8), (cx, cy - r / 2), 2.max(r / 3), 0);
            draw::ellipse(s, (248u8, 248u8, 244u8), Rect::new(cx - r / 2, cy - r / 4, r, r + r / 4), 0);
            draw::rect(s, (216u8, 60u8, 60u8), Rect::new(cx - r / 3, cy - r / 4 + 1, 2 * (r / 3) + 1, 1.max(r / 5)), 0);
        }
        "chalk" => {
            let rc = Rect::new(cx - r + r / 4, cy - r / 2, 2 * r - r / 2, r);
            draw::rect(s, (70u8, 150u8, 230u8), rc, 0);
            draw::rect(s, (40u8, 100u8, 170u8), rc, lw);
            draw::circle(s, (30u8, 70u8, 130u8), (cx, cy), 1.max(r / 4), 0);
        }
        "pawn" => {
            let col = (246u8, 240u8, 226u8);
            draw::circle(s, col, (cx, cy - r / 2), 2.max(r / 3), 0);
            draw::polygon(s, col, &[p(-0.25, -0.25), p(0.25, -0.25), p(0.55, 0.7), p(-0.55, 0.7)], 0);
            let rf = r as f64;
            draw::rect(
                s,
                col,
                Rect::new(cx - (rf * 0.75) as i32, cy + (rf * 0.65) as i32, (rf * 1.5) as i32 + 1, 2.max(r / 3)),
                0,
            );
        }
        "crown" => {
            let pts = [
                p(-0.9, 0.6),
                p(-0.9, -0.5),
                p(-0.45, 0.0),
                p(0.0, -0.8),
                p(0.45, 0.0),
                p(0.9, -0.5),
                p(0.9, 0.6),
            ];
            draw::polygon(s, (250u8, 205u8, 70u8), &pts, 0);
            draw::polygon(s, (150u8, 100u8, 20u8), &pts, lw);
        }
        "tile" => {
            let rc = Rect::new(cx - r + 1, cy - r + 1, 2 * r - 1, 2 * r - 1);
            draw::rect_r(s, (237u8, 194u8, 46u8), rc, 0, 2.max(r / 3));
            let k = -2 * 2.max(r / 2);
            draw::rect_r(s, (255u8, 236u8, 160u8), rc.inflate(k, k), 0, 1.max(r / 5));
        }
        "flag" => {
            draw::line(s, (220u8, 220u8, 230u8), p(-0.4, -0.9), p(-0.4, 0.9), lw + 1);
            draw::polygon(s, (235u8, 90u8, 90u8), &[p(-0.35, -0.9), p(0.8, -0.45), p(-0.35, 0.05)], 0);
            draw::line(s, (220u8, 220u8, 230u8), p(-0.85, 0.9), p(0.45, 0.9), lw + 1);
        }
        "ring" => {
            draw::circle(s, (240u8, 80u8, 80u8), (cx, cy), r, 0);
            draw::circle(s, (250u8, 250u8, 250u8), (cx, cy), 2.max(r * 2 / 3), 0);
            draw::circle(s, (240u8, 80u8, 80u8), (cx, cy), 1.max(r / 3), 0);
        }
        "brick" => {
            let rc = Rect::new(cx - r, cy - r / 2 - 1, 2 * r + 1, r + 2);
            draw::rect_r(s, (214u8, 96u8, 64u8), rc, 0, 1.max(r / 5));
            draw::line(s, (255u8, 170u8, 140u8), (rc.x + 2, rc.y + 2), (rc.right() - 3, rc.y + 2), 1);
            draw::line(s, (130u8, 50u8, 30u8), (cx, rc.y), (cx, rc.bottom() - 1), 1);
        }
        "feather" => {
            let pts = [
                p(-0.6, 0.6),
                p(-0.12, 0.4),
                p(0.34, 0.19),
                p(0.6, -0.23),
                p(0.75, -0.75),
                p(0.23, -0.6),
                p(-0.19, -0.34),
                p(-0.4, 0.12),
            ];
            draw::polygon(s, (235u8, 240u8, 250u8), &pts, 0);
            draw::polygon(s, (150u8, 160u8, 190u8), &pts, lw);
            draw::line(s, (170u8, 130u8, 80u8), p(-0.85, 0.85), p(0.62, -0.62), lw);
        }
        _ => {
            draw::circle(s, ui::gold(), (cx, cy), r, 0);
            draw::circle(s, dark, (cx, cy), r, lw);
        }
    }
}

// ---------------------------------------------------------------------------
//  Shop-Screen
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Copy, PartialEq)]
enum Hover {
    Card(usize),
    Buy,
}

/// `skinshop.ShopScreen` - Skins eines Spiels ansehen, kaufen und auswaehlen.
pub struct ShopScreen {
    b: GameBase,
    info: GameInfo,
    key: &'static str,
    /// Rueckweg: Vorspiel-Screen dieses Spiels (`on_close=self._reopen`).
    back: Option<String>,
    anim: f64,
    toast: f64,
    hover: Option<Hover>,
    cur: &'static str,
    items: &'static [skins::Item],
    cursor: usize,
    title_font: Font,
    bal_font: Font,
    name_font: Font,
    price_font: Font,
    detail_font: Font,
    btn_font: Font,
    grid: Vec<Rect>,
    detail: Rect,
    buy_rect: Rect,
}

impl ShopScreen {
    /// `ShopScreen(surface, w, h, app, game_cls, on_close)`
    pub fn new(mut b: GameBase, info: GameInfo, back: Option<String>) -> ShopScreen {
        // Akzentfarbe des Spiels (Python setzt sie nach super().__init__).
        b.accent = ui::game_color(info.class_name);
        let key = info.key;
        let items = skins::items(key);
        let sel = skins::selected(key, None);
        let cursor = skins::ids(key).iter().position(|s| *s == sel).unwrap_or(0);
        let mut s = ShopScreen {
            b,
            info,
            key,
            back,
            anim: 0.0,
            toast: 0.0,
            hover: None,
            cur: skins::currency(key),
            items,
            cursor,
            title_font: ui::fb(30),
            bal_font: ui::fb(17),
            name_font: ui::f(14),
            price_font: ui::fb(13),
            detail_font: ui::fb(18),
            btn_font: ui::fb(16),
            grid: Vec::new(),
            detail: Rect::new(0, 0, 0, 0),
            buy_rect: Rect::new(0, 0, 0, 0),
        };
        s.build();
        s
    }

    // ----- Layout ---------------------------------------------------------

    fn build(&mut self) {
        let (w, h) = (self.b.width, self.b.height);
        let compact = h < 420;
        self.title_font = ui::fb(if compact { 26 } else { 30 });
        self.bal_font = ui::fb(if compact { 15 } else { 17 });
        self.name_font = ui::f(if compact { 12 } else { 14 });
        self.price_font = ui::fb(if compact { 11 } else { 13 });
        self.detail_font = ui::fb(if compact { 15 } else { 18 });
        self.btn_font = ui::fb(if compact { 14 } else { 16 });
        let top = if compact { 88 } else { 98 };
        let gw = (w - 36).min(760);
        let gap = 6.max(py::fdiv32(w, 100));
        let detail_h = if compact { 34 } else { 44 };
        let bottom = h - if compact { 30 } else { 36 };
        let n = self.items.len() as i32;
        let rows = py::fdiv32(n + COLS as i32 - 1, COLS as i32);
        let avail = bottom - top - detail_h - gap * 2;
        let cw = (gw - gap * (COLS as i32 - 1)) as f64 / COLS as f64;
        let ch = (cw * 0.92).min((avail - gap * (rows - 1)) as f64 / rows as f64);
        self.grid.clear();
        let x0 = py::fdiv32(w, 2) as f64 - gw as f64 / 2.0;
        for i in 0..n as usize {
            let (gx, gy) = ((i % COLS) as f64, (i / COLS) as f64);
            self.grid.push(Rect::new(
                (x0 + gx * (cw + gap as f64)) as i32,
                (top as f64 + gy * (ch + gap as f64)) as i32,
                cw as i32,
                ch as i32,
            ));
        }
        let dy = self.grid.last().map(|r| r.bottom()).unwrap_or(top) + gap * 2;
        self.detail = Rect::new(py::fdiv32(w, 2) - py::fdiv32(gw, 2), dy, gw, detail_h);
        let bw = (gw as f64 * 0.34) as i32;
        self.buy_rect = Rect::new(self.detail.right() - bw - 4, dy + 4, bw, detail_h - 8);
    }

    // ----- Logik ----------------------------------------------------------

    fn close(&mut self) {
        match &self.back {
            Some(k) => shell::post(Cmd::PreGame(k.clone())),
            None => shell::post(Cmd::BackToMenu),
        }
    }

    fn activate(&mut self, i: usize) {
        let it = &self.items[i];
        let sid = it.id.as_str();
        if skins::owned(self.key, None).iter().any(|s| s == sid) {
            if skins::selected(self.key, None) != sid {
                skins::select(self.key, sid);
            }
            self.b.play_sound("select");
            return;
        }
        if skins::buy(self.key, sid) {
            self.b.play_sound("win");
            let r = self.grid[i];
            ui::spawn_burst(r.centerx() as f64, r.centery() as f64, Some(self.b.accent), 18, 260.0);
        } else {
            self.b.play_sound("hit");
            self.toast = 1.6;
        }
    }

    fn mv(&mut self, d: i64) {
        self.cursor = py::pmod(self.cursor as i64 + d, self.items.len() as i64) as usize;
        self.b.play_sound("move");
    }

    // ----- Zeichnen -------------------------------------------------------

    fn preview(&self, s: &mut Surface, rect: Rect, params: Skin) {
        let Some(f) = pgz_games::skinprev::skin_preview(self.key) else { return };
        let clip = s.get_clip();
        s.set_clip(Some(rect.clip(clip)));
        f(s, rect, params, self.anim);
        s.set_clip(Some(clip));
    }
}

impl Game for ShopScreen {
    fn base(&self) -> &GameBase {
        &self.b
    }
    fn base_mut(&mut self) -> &mut GameBase {
        &mut self.b
    }
    fn reset(&mut self) {}
    fn screen_name(&self) -> String {
        t("shop.name")
    }
    fn on_surface_changed(&mut self) {
        self.build();
    }

    fn update(&mut self, dt: f64) {
        self.anim += dt;
        if self.toast > 0.0 {
            self.toast = 0.0f64.max(self.toast - dt);
        }
    }

    fn handle_event(&mut self, ev: &InputEvent) {
        let n = self.items.len() as i64;
        let c = COLS as i64;
        match ev.kind {
            Kind::KeyDown => {
                let k = ev.key.as_str();
                if k == "Escape" {
                    self.close();
                } else if k == "Return" || k == "space" {
                    self.activate(self.cursor);
                } else if k == "Left" || self.b.is_action(k, "left", None) {
                    self.mv(-1);
                } else if k == "Right" || self.b.is_action(k, "right", None) {
                    self.mv(1);
                } else if k == "Up" || self.b.is_action(k, "up", None) {
                    self.mv(if n > c { -c } else { -1 });
                } else if k == "Down" || self.b.is_action(k, "down", None) {
                    self.mv(if n > c { c } else { 1 });
                }
            }
            Kind::MouseMove => {
                self.hover = None;
                for (i, rc) in self.grid.iter().enumerate() {
                    if rc.hit(ev.pos) {
                        self.hover = Some(Hover::Card(i));
                    }
                }
                if self.buy_rect.hit(ev.pos) {
                    self.hover = Some(Hover::Buy);
                }
            }
            Kind::MouseDown => {
                if let Some(i) = self.grid.iter().position(|rc| rc.hit(ev.pos)) {
                    self.cursor = i;
                    let sid = self.items[i].id.as_str();
                    if skins::owned(self.key, None).iter().any(|s| s == sid) {
                        self.activate(i);
                    } else {
                        self.b.play_sound("move");
                    }
                    return;
                }
                if self.buy_rect.hit(ev.pos) {
                    self.activate(self.cursor);
                }
            }
            _ => {}
        }
    }

    fn draw(&mut self) {
        let mut s = self.b.sf();
        let (w, h) = (self.b.width, self.b.height);
        let p = ui::pal();
        let accent = self.b.accent;
        ui::draw_background_ex(&mut s, w, h, false, None);
        ui::draw_title_ex(
            &mut s,
            w,
            &self.info.name(),
            Some(&t("shop.subtitle")),
            26,
            Some(&self.title_font),
            None,
            Some(accent),
        );
        let own = skins::owned(self.key, None);
        let sel = skins::selected(self.key, None);
        let coins = skins::balance(self.key, None);
        // Raster
        for (i, &rc) in self.grid.iter().enumerate() {
            let it = &self.items[i];
            let sid = it.id.as_str();
            let mine = own.iter().any(|o| o == sid);
            let chosen = sid == sel;
            let cur = i == self.cursor;
            let hover = self.hover == Some(Hover::Card(i));
            draw::rect_r(&mut s, if cur || hover { p.btn_sel } else { p.btn }, rc, 0, 10);
            let name = self.name_font.render(
                &fit_text(&self.name_font, &t(&format!("skin.{}.{}", self.key, sid)), rc.w - 8),
                true,
                if mine { p.text } else { p.text_dim },
            );
            let ny = rc.bottom() - name.h() - 4;
            let prev = Rect::new(rc.x + 6, rc.y + 6, rc.w - 12, ny - rc.y - 8);
            if prev.w > 4 && prev.h > 4 {
                self.preview(&mut s, prev, Skin(&it.p));
                if !mine {
                    let mut veil = pg::surface_alpha(prev.w, prev.h);
                    veil.fill_c(pg::alpha(p.btn, 120));
                    s.bl(&veil, (prev.x, prev.y));
                }
            }
            s.blr(&name, name.get_rect().midbottom_at((rc.centerx(), rc.bottom() - 4)));
            let border: Color = if cur || chosen { accent } else { p.border };
            draw::rect_r(&mut s, border, rc, if cur || chosen { 2 } else { 1 }, 10);
            if chosen {
                draw::circle(&mut s, accent, (rc.right() - 11, rc.y + 11), 7, 0);
                draw::lines(
                    &mut s,
                    p.bg_top,
                    false,
                    &[(rc.right() - 14, rc.y + 11), (rc.right() - 12, rc.y + 14), (rc.right() - 8, rc.y + 8)],
                    2,
                );
            } else if !mine {
                let pim = self.price_font.render(
                    &it.price.to_string(),
                    true,
                    if coins >= it.price { p.gold } else { p.text_faint },
                );
                let pr = pim.get_rect().topright_at((rc.right() - 6, rc.y + 5));
                let mut plate = pr.inflate(pim.h() + 8, 4);
                plate.set_right(rc.right() - 3);
                draw::rect_r(&mut s, p.panel, plate, 0, py::fdiv32(plate.h, 2));
                s.blr(&pim, pr);
                let rr = 4.max(py::fdiv32(pim.h(), 2) - 1);
                draw_currency(&mut s, pr.x - rr - 3, pr.centery(), rr, self.cur);
            }
        }
        // Detailzeile: Guthaben (Symbol + Zahl) | Skin-Name | Knopf
        let d = self.detail;
        ui::draw_panel_ex(&mut s, d, None, None, Some(10), false, None);
        let it = &self.items[self.cursor];
        let sid = it.id.as_str();
        let cimg = self.bal_font.render(&coins.to_string(), true, p.gold);
        let r = 6.max(py::fdiv32(cimg.h(), 2) - 1);
        draw_currency(&mut s, d.x + 12 + r, d.centery(), r, self.cur);
        s.blr(&cimg, cimg.get_rect().midleft_at((d.x + 2 * r + 18, d.centery())));
        let sep = d.x + 2 * r + 30 + cimg.w();
        draw::line(&mut s, p.border, (sep - 6, d.y + 8), (sep - 6, d.bottom() - 9), 1);
        let nm = self.detail_font.render(
            &fit_text(&self.detail_font, &t(&format!("skin.{}.{}", self.key, sid)), self.buy_rect.x - sep - 10),
            true,
            p.text,
        );
        s.blr(&nm, nm.get_rect().midleft_at((sep + 4, d.centery())));
        let (label, on) = if sid == sel {
            (t("shop.chosen"), false)
        } else if own.iter().any(|o| o == sid) {
            (t("shop.choose"), true)
        } else {
            (tf("shop.buy", &[("n", &it.price.to_string())]), coins >= it.price)
        };
        let bt = self.buy_rect;
        let hover = self.hover == Some(Hover::Buy);
        draw::rect_r(&mut s, if on { ui::mix(accent, p.btn, 0.25) } else { p.btn }, bt, 0, 8);
        draw::rect_r(&mut s, if on || hover { accent } else { p.border }, bt, 1, 8);
        let bimg = self.btn_font.render(
            &fit_text(&self.btn_font, &label, bt.w - 10),
            true,
            if on { p.text } else { p.text_dim },
        );
        s.blr(&bimg, bimg.get_rect().center_at(bt.center()));
        ui::draw_footer(&mut s, w, h, &fit_text(&ui::f(13), &t("shop.hint"), w - 20));
        // "Zu wenig ..." kurz ueber der Detailzeile
        if self.toast > 0.0 {
            let fnt = ui::fb(13);
            let msg = fit_text(&fnt, &tf("shop.too_poor", &[("cur", &t(&format!("cur.{}", self.cur)))]), w - 20);
            let img = fnt.render(&msg, true, (240u8, 110u8, 110u8));
            s.blr(&img, img.get_rect().midbottom_at((py::fdiv32(w, 2), d.top() - 3)));
        }
    }
}
