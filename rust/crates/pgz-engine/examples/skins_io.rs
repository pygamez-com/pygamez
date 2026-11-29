//! Rust-Seite von `tools/skins_check.py`: fuehrt eine Folge von Befehlen auf
//! den Skin-Shops aus (`pgz_core::skins` + `GameBase::earn`/`book_coins`/
//! `skin`/`replay_use_skins`) - eine je Zeile, Ergebnis je Zeile auf die
//! Standardausgabe - im Datenordner aus `PYGAMEZ_DATA_DIR`. Die Python-Seite
//! tut dasselbe mit `skins.py`/`game_base.py`; verglichen werden Ausgabe und
//! die geschriebene `mem.json`.
//!
//!     skins_io <befehle.txt>
//!
//! Befehle (Leerzeichen-getrennt, JSON-Werte ohne Leerzeichen, `-` = None):
//! `load [PID]`, `reset_cache`, `entry G [PID]`, `has_entry G [PID]`,
//! `balance G [PID]`, `owned G [PID]`, `selected G [PID]`, `select G SID`,
//! `buy G SID`, `book G [[PID,N],...]`, `bought`, `complete`,
//! `seat G [P1,P2] SEAT`, `raw JSON`, `switch PID`, `achv`,
//! `game KEY MODE P1 P2`, `menu 0|1`, `earn N SEAT`, `book_coins`,
//! `skin_id SEAT`, `skin SEAT`, `replay_skin_ids`, `use_skins JSON`.

use pgz_core::skins::{self, Data};
use pgz_engine::game::GameBase;
use pgz_engine::pg;
use serde_json::{json, Map, Value};

fn pid_of(w: &[&str], i: usize) -> Option<String> {
    w.get(i).filter(|s| **s != "-").map(|s| s.to_string())
}

fn data_json(d: &Data) -> Value {
    let mut m = Map::new();
    for (g, e) in d {
        m.insert(g.clone(), entry_json(e));
    }
    Value::Object(m)
}

fn entry_json(e: &skins::Entry) -> Value {
    json!({"c": e.c, "e": e.e, "own": e.own, "sel": e.sel})
}

fn j(v: Value) -> String {
    serde_json::to_string(&v).unwrap_or_default()
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let Some(datei) = args.first() else {
        eprintln!("Aufruf: skins_io <befehle.txt>");
        std::process::exit(2);
    };
    let text = std::fs::read_to_string(datei).unwrap_or_default();
    pgz_core::init();
    pgz_core::i18n::set_language("de", false);
    pg::init_font();
    let settings = pgz_core::settings::Settings::default();
    let mut spiel: Option<GameBase> = None;
    for zeile in text.lines() {
        let w: Vec<&str> = zeile.split_whitespace().collect();
        let Some(cmd) = w.first().copied() else { continue };
        let g = w.get(1).copied().unwrap_or("");
        let out = match cmd {
            "load" => j(data_json(&skins::load(pid_of(&w, 1).as_deref()))),
            "reset_cache" => {
                skins::reset_cache();
                "ok".into()
            }
            "entry" => j(entry_json(&skins::entry(g, pid_of(&w, 2).as_deref()))),
            "has_entry" => j(json!(skins::has_entry(g, pid_of(&w, 2).as_deref()))),
            "balance" => j(json!(skins::balance(g, pid_of(&w, 2).as_deref()))),
            "owned" => j(json!(skins::owned(g, pid_of(&w, 2).as_deref()))),
            "selected" => j(json!(skins::selected(g, pid_of(&w, 2).as_deref()))),
            "select" => j(json!(skins::select(g, w.get(2).copied().unwrap_or("")))),
            "buy" => j(json!(skins::buy(g, w.get(2).copied().unwrap_or("")))),
            "book" => {
                // Python: dict(paare) - spaeterer Wert gewinnt, Platz des ersten bleibt.
                let paare: Vec<Value> = w.get(2).and_then(|t| serde_json::from_str(t).ok()).unwrap_or_default();
                let mut amounts: Vec<(Option<String>, i64)> = Vec::new();
                for p in paare {
                    let pid = p.get(0).and_then(|v| v.as_str()).map(String::from);
                    let n = p.get(1).and_then(|v| v.as_i64()).unwrap_or(0);
                    if let Some(slot) = amounts.iter_mut().find(|(k, _)| *k == pid) {
                        slot.1 = n;
                    } else {
                        amounts.push((pid, n));
                    }
                }
                j(json!(skins::book(g, &amounts)))
            }
            "bought" => j(json!(skins::bought_count(None))),
            "complete" => j(json!(skins::complete_count(None))),
            "seat" => {
                let ids: Vec<Value> = w.get(2).and_then(|t| serde_json::from_str(t).ok()).unwrap_or_default();
                let pid = |i: usize| ids.get(i).and_then(|v| v.as_str()).map(String::from);
                let seat = w.get(3).and_then(|s| s.parse().ok()).unwrap_or(0);
                let (sid, p) = skins::seat_skin(g, &[pid(0), pid(1)], seat);
                j(json!([sid, Value::Object(p.0.clone())]))
            }
            "raw" => {
                let v: Value = serde_json::from_str(g).unwrap_or(Value::Null);
                pgz_core::store::save_section(skins::SECTION, v.as_object().cloned().unwrap_or_default());
                "ok".into()
            }
            "switch" => j(json!(pgz_core::profiles::switch(g))),
            "achv" => {
                let u: Vec<String> =
                    pgz_core::achievements::unlocked().into_keys().filter(|k| k.starts_with("skin")).collect();
                j(json!(u))
            }
            "game" => {
                let key: &'static str = Box::leak(g.to_string().into_boxed_str());
                let mode = w.get(2).copied().unwrap_or("single");
                let mut b = GameBase::new(pg::surface(64, 48), 64, 48, mode, settings.clone(), key, "G");
                b.player_ids = [pid_of(&w, 3), pid_of(&w, 4)];
                spiel = Some(b);
                "ok".into()
            }
            "menu" => {
                if let Some(b) = spiel.as_mut() {
                    b.is_menu = g == "1";
                }
                "ok".into()
            }
            "earn" => {
                let b = spiel.as_mut().expect("game");
                let n = g.parse().unwrap_or(0);
                let seat = w.get(2).and_then(|s| s.parse().ok()).unwrap_or(0);
                b.earn(n, seat);
                j(json!([b.coins_pending(0), b.coins_pending(1)]))
            }
            "book_coins" => j(json!(spiel.as_mut().expect("game").book_coins())),
            "skin_id" => j(json!(spiel.as_ref().expect("game").skin_id(g.parse().unwrap_or(0)))),
            "skin" => j(Value::Object(spiel.as_ref().expect("game").skin(g.parse().unwrap_or(0)).0.clone())),
            "replay_skin_ids" => j(json!(spiel.as_ref().expect("game").replay_skin_ids())),
            "use_skins" => {
                let b = spiel.as_mut().expect("game");
                let rep: Value = serde_json::from_str(g).unwrap_or(Value::Null);
                b.replay_use_skins(&rep);
                j(json!([b.skin_id(0), b.skin_id(1)]))
            }
            other => format!("? {other}"),
        };
        println!("{zeile} -> {out}");
    }
}
