//! skinprev.rs
//! ===========
//! Skin-Shops: die Shop-Vorschau je Spiel (`cls.skin_preview(s, rect, p,
//! anim)` in Python) und gemeinsame Zeichen-Helfer.
//!
//! Der Shop-Screen (`pygamez/src/screens/shop.rs`) holt sich hier die
//! Vorschau-Funktion eines Spiels; gezeichnet wird geclippt auf `rect`.

use pgz_core::skins::Skin;
use pgz_engine::pg::{Rect, Surface};

/// `skin_preview(surface, rect, params, anim)`
pub type SkinPreviewFn = fn(&mut Surface, Rect, Skin, f64);

/// Vorschau-Funktion eines Shop-Spiels (`None` ohne Shop).
pub fn skin_preview(key: &str) -> Option<SkinPreviewFn> {
    let f: SkinPreviewFn = match key {
        "2048" => crate::game2048::skin_preview,
        "minesweeper" => crate::minesweeper::skin_preview,
        "dame" => crate::dame::skin_preview,
        "chess" => crate::chess_draw::skin_preview,
        "billiard" => crate::billiard::skin_preview,
        "bowling" => crate::bowling::skin_preview,
        "minigolf" => crate::minigolf::skin_preview,
        "aim" => crate::aimtrainer::skin_preview,
        "trex" => crate::trexrunner::skin_preview,
        "breakout" => crate::breakout::skin_preview,
        "tetris" => crate::tetris::skin_preview,
        "snake" => crate::snake::skin_preview,
        "geodash" => crate::geodash::skin_preview,
        "flappy" => crate::flappy::skin_preview,
        _ => return None,
    };
    Some(f)
}

/// `tuple(sk[key])` als Farbe - `fallback`, wenn der Skin leer ist (Python:
/// `self.skin() or _SKIN_FALLBACK`) bzw. der Wert fehlt.
pub fn col(sk: Skin, key: &str, fallback: pgz_engine::pg::Color) -> pgz_engine::pg::Color {
    match sk.rgb(key) {
        Some((r, g, b)) => pgz_engine::pg::Color::rgb(r, g, b),
        None => fallback,
    }
}
