//! skins.rs
//! ========
//! Skin-Shops - Zeile fuer Zeile aus `skins.py`.
//!
//! Jedes der 14 Shop-Spiele hat eine EIGENE Waehrung, die man nur in diesem
//! Spiel verdient und im Shop desselben Spiels gegen Skins tauscht (reine
//! Optik, nie Spiellogik).
//!
//! Gespeichert wird je Profil als eigener mem.json-Abschnitt:
//!
//! ```json
//! "skins": {"snake": {"c": 42, "e": 120, "own": ["classic", "coral"], "sel": "coral"}}
//! ```
//!
//! `c` = Guthaben, `e` = insgesamt verdient (nur Statistik), `own` = gekaufte
//! bzw. kostenlose Skins (Katalog-Reihenfolge), `sel` = gewaehlter Skin. Nur
//! Spiele mit Eintrag stehen in der Datei (Reihenfolge = Katalog). Python,
//! Web und Rust schreiben dieselben Bytes.
//!
//! Der Katalog (Preise, Farben) kommt aus `defs::SKINS_JSON` (erzeugt von
//! `rust/tools/export_defs.py` aus `skins.py`). Verdient wird ueber
//! `GameBase::earn`, gutgeschrieben gesammelt ueber [`book`].

use std::sync::{Mutex, OnceLock};

use serde_json::{Map, Value};

use crate::{profiles, store};

/// Abschnitt in der `mem.json`.
pub const SECTION: &str = "skins";
/// Obergrenze fuer Guthaben und Verdienst.
pub const MAX_COINS: i64 = 1_000_000_000;
/// Id des Ausweich-Looks von Spieler 2 (`P2_LOOK_ID`).
pub const P2_LOOK_ID: &str = "_p2";

/// Eine Farbe als `(rot, gruen, blau)`.
pub type Rgb = (u8, u8, u8);

// ---------------------------------------------------------------------------
//  Katalog
// ---------------------------------------------------------------------------

/// Ein Skin: `{id, price, p}`.
#[derive(Debug)]
pub struct Item {
    /// Kennung (`"classic"`, `"coral"` ...).
    pub id: String,
    /// Preis in der Spielwaehrung (0 = gratis).
    pub price: i64,
    /// Zeichen-Parameter, die das Spiel liest.
    pub p: Map<String, Value>,
}

/// Ein Shop-Spiel: Waehrung + Skins.
#[derive(Debug)]
pub struct GameCat {
    /// Highscore-Schluessel des Spiels.
    pub key: String,
    /// Waehrung (`"apple"`, `"bone"` ...).
    pub cur: String,
    /// Die Skins (erster = bisheriger Look, gratis).
    pub items: Vec<Item>,
}

/// Der ganze Katalog (`CATALOG`, `GAMES`, `PRICES`, `PER_SEAT`, `P2_LOOK`).
#[derive(Debug)]
pub struct Catalog {
    /// Shop-Spiele in Sammlungs-Reihenfolge.
    pub games: Vec<GameCat>,
    /// Preisstufen.
    pub prices: Vec<i64>,
    /// Spiele mit Skin je Sitzplatz im lokalen Mehrspieler.
    pub per_seat: Vec<String>,
    /// Ausweich-Look von Spieler 2: `(Spiel, Look, verwechselbare Skins)`.
    pub p2_look: Vec<(String, Map<String, Value>, Vec<String>)>,
}

fn rgb_of(v: &Value) -> Option<Rgb> {
    let a = v.as_array()?;
    if a.len() < 3 {
        return None;
    }
    let k = |i: usize| a[i].as_i64().map(|x| x.clamp(0, 255) as u8);
    Some((k(0)?, k(1)?, k(2)?))
}

/// Der Katalog (einmal aus `defs::SKINS_JSON` gelesen).
pub fn catalog() -> &'static Catalog {
    static CAT: OnceLock<Catalog> = OnceLock::new();
    CAT.get_or_init(|| {
        let raw: Value = serde_json::from_str(crate::defs::SKINS_JSON).unwrap_or(Value::Null);
        let strs = |v: Option<&Value>| -> Vec<String> {
            v.and_then(|v| v.as_array())
                .map(|a| a.iter().filter_map(|x| x.as_str().map(String::from)).collect())
                .unwrap_or_default()
        };
        let cat = raw.get("catalog").and_then(|v| v.as_object());
        let mut games = Vec::new();
        for g in strs(raw.get("games")) {
            let Some(e) = cat.and_then(|c| c.get(&g)) else { continue };
            let items = e
                .get("items")
                .and_then(|v| v.as_array())
                .map(|a| {
                    a.iter()
                        .map(|it| Item {
                            id: it.get("id").and_then(|v| v.as_str()).unwrap_or("").to_string(),
                            price: it.get("price").and_then(|v| v.as_i64()).unwrap_or(0),
                            p: it.get("p").and_then(|v| v.as_object()).cloned().unwrap_or_default(),
                        })
                        .collect()
                })
                .unwrap_or_default();
            games.push(GameCat {
                key: g.clone(),
                cur: e.get("cur").and_then(|v| v.as_str()).unwrap_or("").to_string(),
                items,
            });
        }
        let prices = raw
            .get("prices")
            .and_then(|v| v.as_array())
            .map(|a| a.iter().filter_map(|x| x.as_i64()).collect())
            .unwrap_or_default();
        let mut p2_look = Vec::new();
        if let Some(m) = raw.get("p2_look").and_then(|v| v.as_object()) {
            for (g, e) in m {
                let look = e.get("look").and_then(|v| v.as_object()).cloned().unwrap_or_default();
                p2_look.push((g.clone(), look, strs(e.get("clash"))));
            }
        }
        Catalog { games, prices, per_seat: strs(raw.get("per_seat")), p2_look }
    })
}

fn cat_of(game: &str) -> Option<&'static GameCat> {
    catalog().games.iter().find(|g| g.key == game)
}

/// `GAMES` - Shop-Spiele in Sammlungs-Reihenfolge.
pub fn games() -> Vec<&'static str> {
    catalog().games.iter().map(|g| g.key.as_str()).collect()
}

/// `has_shop(game)`
pub fn has_shop(game: &str) -> bool {
    cat_of(game).is_some()
}

/// `currency(game)` (leer ohne Shop).
pub fn currency(game: &str) -> &'static str {
    cat_of(game).map(|g| g.cur.as_str()).unwrap_or("")
}

/// `items(game)`
pub fn items(game: &str) -> &'static [Item] {
    cat_of(game).map(|g| g.items.as_slice()).unwrap_or(&[])
}

/// `ids(game)`
pub fn ids(game: &str) -> Vec<&'static str> {
    items(game).iter().map(|it| it.id.as_str()).collect()
}

/// `item(game, skin_id)`
pub fn item(game: &str, skin_id: &str) -> Option<&'static Item> {
    items(game).iter().find(|it| it.id == skin_id)
}

/// `default_id(game)` - erster Skin (bisheriger Look).
pub fn default_id(game: &str) -> &'static str {
    items(game).first().map(|it| it.id.as_str()).unwrap_or("")
}

/// `free_ids(game)`
pub fn free_ids(game: &str) -> Vec<&'static str> {
    items(game).iter().filter(|it| it.price == 0).map(|it| it.id.as_str()).collect()
}

/// `game in PER_SEAT`
pub fn per_seat(game: &str) -> bool {
    catalog().per_seat.iter().any(|g| g == game)
}

/// `P2_LOOK.get(game)` - `(Look, verwechselbare Skins)`.
pub fn p2_look(game: &str) -> Option<(&'static Map<String, Value>, &'static [String])> {
    catalog().p2_look.iter().find(|(g, _, _)| g == game).map(|(_, l, c)| (l, c.as_slice()))
}

// ---------------------------------------------------------------------------
//  Zeichen-Parameter (Python: das Dict "p")
// ---------------------------------------------------------------------------

/// Zeichen-Parameter eines Skins (`sk` in Python) - geteilt aus dem Katalog.
///
/// Ein Spiel ohne Shop bekommt das leere Dict (`{}`).
#[derive(Debug, Clone, Copy)]
pub struct Skin(pub &'static Map<String, Value>);

fn empty_map() -> &'static Map<String, Value> {
    static EMPTY: OnceLock<Map<String, Value>> = OnceLock::new();
    EMPTY.get_or_init(Map::new)
}

impl Default for Skin {
    fn default() -> Skin {
        Skin(empty_map())
    }
}

impl PartialEq for Skin {
    fn eq(&self, other: &Skin) -> bool {
        std::ptr::eq(self.0, other.0) || self.0 == other.0
    }
}

impl Skin {
    /// `{}` - kein Skin.
    pub fn empty() -> Skin {
        Skin::default()
    }

    /// `not sk` - leeres Dict?
    pub fn is_empty(&self) -> bool {
        self.0.is_empty()
    }

    /// `sk.get(key)` (`None` auch fuer JSON-`null`).
    pub fn get(&self, key: &str) -> Option<&'static Value> {
        self.0.get(key).filter(|v| !v.is_null())
    }

    /// `key in sk`
    pub fn has(&self, key: &str) -> bool {
        self.0.contains_key(key)
    }

    /// Farbe `tuple(sk[key])` (`None` fehlt/`null`).
    pub fn rgb(&self, key: &str) -> Option<Rgb> {
        self.get(key).and_then(rgb_of)
    }

    /// `tuple(sk.get(key, default))` - `default`, wenn der Schluessel fehlt
    /// (ein `null` bleibt `None` wie in Python - hier ebenfalls `default`).
    pub fn rgb_or(&self, key: &str, default: Rgb) -> Rgb {
        self.rgb(key).unwrap_or(default)
    }

    /// Text `sk.get(key, default)`.
    pub fn text(&self, key: &str, default: &'static str) -> &'static str {
        match self.0.get(key) {
            Some(Value::String(s)) => s.as_str(),
            _ => default,
        }
    }

    /// Farbliste `[tuple(c) for c in sk[key]]`.
    pub fn rgbs(&self, key: &str) -> Vec<Rgb> {
        self.get(key)
            .and_then(|v| v.as_array())
            .map(|a| a.iter().filter_map(rgb_of).collect())
            .unwrap_or_default()
    }
}

// ---------------------------------------------------------------------------
//  Speicher
// ---------------------------------------------------------------------------

/// Eintrag eines Spiels: `{"c", "e", "own", "sel"}`.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Entry {
    /// Guthaben.
    pub c: i64,
    /// Insgesamt verdient.
    pub e: i64,
    /// Eigene Skins (Katalog-Reihenfolge).
    pub own: Vec<String>,
    /// Gewaehlter Skin.
    pub sel: String,
}

impl Entry {
    fn to_json(&self) -> Value {
        let mut m = Map::new();
        m.insert("c".into(), Value::from(self.c));
        m.insert("e".into(), Value::from(self.e));
        m.insert("own".into(), Value::Array(self.own.iter().map(|s| Value::String(s.clone())).collect()));
        m.insert("sel".into(), Value::String(self.sel.clone()));
        Value::Object(m)
    }
}

/// Ganzer Abschnitt: `[(Spiel, Eintrag)]` in Katalog-Reihenfolge.
pub type Data = Vec<(String, Entry)>;

/// `_int(v)` - bool/keine Ganzzahl -> 0, sonst auf 0..MAX_COINS begrenzt.
///
/// Grenzfall: eine Ganzzahl jenseits von u64 liest serde_json als Kommazahl
/// (Python: int -> MAX_COINS, hier 0) - nur bei kaputten Daten moeglich.
fn int_of(v: Option<&Value>) -> i64 {
    match v {
        Some(Value::Number(n)) => {
            if let Some(i) = n.as_i64() {
                i.clamp(0, MAX_COINS)
            } else if n.is_u64() {
                MAX_COINS
            } else {
                0
            }
        }
        _ => 0,
    }
}

/// `_clean_entry(game, raw)`
fn clean_entry(game: &str, raw: Option<&Value>) -> Entry {
    let raw = raw.and_then(|v| v.as_object());
    let known = ids(game);
    let own_raw: Vec<&Value> = raw
        .and_then(|r| r.get("own"))
        .and_then(|v| v.as_array())
        .map(|a| a.iter().collect())
        .unwrap_or_default();
    let free = free_ids(game);
    let own: Vec<String> = known
        .iter()
        .filter(|s| free.contains(s) || own_raw.iter().any(|v| v.as_str() == Some(**s)))
        .map(|s| s.to_string())
        .collect();
    let sel = match raw.and_then(|r| r.get("sel")) {
        Some(Value::String(s)) if own.contains(s) => s.clone(),
        _ => known.first().map(|s| s.to_string()).unwrap_or_default(),
    };
    Entry { c: int_of(raw.and_then(|r| r.get("c"))), e: int_of(raw.and_then(|r| r.get("e"))), own, sel }
}

/// `_clean(raw)` - nur Shop-Spiele, Reihenfolge = Katalog.
fn clean(raw: &Map<String, Value>) -> Data {
    let mut out = Data::new();
    for g in games() {
        if let Some(v) = raw.get(g) {
            out.push((g.to_string(), clean_entry(g, Some(v))));
        }
    }
    out
}

/// Neu ordnen (Katalog-Reihenfolge) - wie `_clean` auf schon saubere Eintraege.
fn reorder(data: Data) -> Data {
    let mut out = Data::new();
    for g in games() {
        if let Some((_, e)) = data.iter().find(|(k, _)| k == g) {
            out.push((g.to_string(), e.clone()));
        }
    }
    out
}

fn get<'a>(data: &'a Data, game: &str) -> Option<&'a Entry> {
    data.iter().find(|(k, _)| k == game).map(|(_, e)| e)
}

fn put(data: &mut Data, game: &str, e: Entry) {
    if let Some(slot) = data.iter_mut().find(|(k, _)| k == game) {
        slot.1 = e;
    } else {
        data.push((game.to_string(), e));
    }
}

/// Abschnitt des AKTIVEN Profils (gereinigt).
static CACHE: Mutex<Option<Data>> = Mutex::new(None);

fn cache() -> std::sync::MutexGuard<'static, Option<Data>> {
    CACHE.lock().unwrap_or_else(|e| e.into_inner())
}

/// `reset_cache()` - vergisst den geladenen Stand (nach einem Profilwechsel).
pub fn reset_cache() {
    *cache() = None;
}

/// `store.on_switch(reset_cache)`
pub fn register_switch_hook() {
    store::on_switch(reset_cache);
}

fn is_guest(pid: &str) -> bool {
    pid == profiles::GUEST
}

/// `load(pid)` - ganzer Abschnitt (gereinigt) des aktiven (`None`) bzw.
/// genannten Profils.
pub fn load(pid: Option<&str>) -> Data {
    match pid {
        None => {
            let mut c = cache();
            if c.is_none() {
                *c = Some(clean(&store::load_section(SECTION)));
            }
            c.clone().unwrap_or_default()
        }
        Some(p) if is_guest(p) => Data::new(),
        Some(p) => clean(&store::load_section_of(SECTION, Some(p))),
    }
}

/// `_save(data, pid)`
fn save(data: Data, pid: Option<&str>) {
    let data = reorder(data);
    if pid.is_none() {
        *cache() = Some(data.clone());
    }
    let mut sect = Map::new();
    for (g, e) in &data {
        sect.insert(g.clone(), e.to_json());
    }
    store::save_section_of(SECTION, sect, pid);
}

/// `entry(game, pid)` - Eintrag eines Spiels (Standardwerte ohne Eintrag).
pub fn entry(game: &str, pid: Option<&str>) -> Entry {
    get(&load(pid), game).cloned().unwrap_or_else(|| clean_entry(game, None))
}

/// `has_entry(game, pid)`
pub fn has_entry(game: &str, pid: Option<&str>) -> bool {
    get(&load(pid), game).is_some()
}

/// `balance(game, pid)`
pub fn balance(game: &str, pid: Option<&str>) -> i64 {
    entry(game, pid).c
}

/// `owned(game, pid)`
pub fn owned(game: &str, pid: Option<&str>) -> Vec<String> {
    entry(game, pid).own
}

/// `selected(game, pid)`
pub fn selected(game: &str, pid: Option<&str>) -> String {
    entry(game, pid).sel
}

/// `params(game, skin_id=...)` - Zeichen-Parameter eines Skins (unbekannt ->
/// erster Skin).
pub fn params(game: &str, skin_id: &str) -> Skin {
    match item(game, skin_id).or_else(|| items(game).first()) {
        Some(it) => Skin(&it.p),
        None => Skin::empty(),
    }
}

/// `params(game, pid)` - Zeichen-Parameter des gewaehlten Skins.
pub fn params_of(game: &str, pid: Option<&str>) -> Skin {
    params(game, &selected(game, pid))
}

/// `select(game, skin_id)` - waehlt einen eigenen Skin (aktives Profil).
pub fn select(game: &str, skin_id: &str) -> bool {
    let mut data = load(None);
    let has = get(&data, game).is_some();
    let mut e = get(&data, game).cloned().unwrap_or_else(|| clean_entry(game, None));
    if !e.own.iter().any(|s| s == skin_id) {
        return false;
    }
    if has && e.sel == skin_id {
        return true;
    }
    e.sel = skin_id.to_string();
    put(&mut data, game, e);
    save(data, None);
    true
}

/// `buy(game, skin_id)` - kauft mit der Spielwaehrung und waehlt gleich aus.
///
/// `true` = gekauft (oder schon im Besitz und jetzt gewaehlt), `false` = zu
/// wenig Guthaben / unbekannter Skin.
pub fn buy(game: &str, skin_id: &str) -> bool {
    let Some(it) = item(game, skin_id) else { return false };
    let mut data = load(None);
    let mut e = get(&data, game).cloned().unwrap_or_else(|| clean_entry(game, None));
    if e.own.iter().any(|s| s == skin_id) {
        return select(game, skin_id);
    }
    if e.c < it.price {
        return false;
    }
    e.c -= it.price;
    e.own = ids(game)
        .into_iter()
        .filter(|s| e.own.iter().any(|o| o == s) || *s == skin_id)
        .map(String::from)
        .collect();
    e.sel = skin_id.to_string();
    put(&mut data, game, e);
    save(data.clone(), None);
    check_achievements(&data);
    true
}

/// `book(game, {profil_id: n})` - verdiente Einheiten gutschreiben.
///
/// Gast/`None`/0 werden uebersprungen; je Profil genau ein Speichern.
/// Rueckgabe: gebuchte Summe des aktiven Profils (Game-Over-Einblendung).
pub fn book(game: &str, amounts: &[(Option<String>, i64)]) -> i64 {
    if !has_shop(game) {
        return 0;
    }
    let active = profiles::active_id();
    let mut shown = 0;
    for (pid, n) in amounts {
        let n = (*n).clamp(0, MAX_COINS);
        let Some(pid) = pid else { continue };
        if n <= 0 || is_guest(pid) {
            continue;
        }
        let own_cache = *pid == active;
        let who = if own_cache { None } else { Some(pid.as_str()) };
        let mut data = load(who);
        let mut e = get(&data, game).cloned().unwrap_or_else(|| clean_entry(game, None));
        e.c = MAX_COINS.min(e.c + n);
        e.e = MAX_COINS.min(e.e + n);
        put(&mut data, game, e);
        save(data, who);
        if own_cache {
            shown += n;
        }
    }
    shown
}

/// `bought_count(data)` - gekaufte (nicht kostenlose) Skins ueber alle Spiele.
pub fn bought_count(data: Option<&Data>) -> i64 {
    let owned_data;
    let data = match data {
        Some(d) => d,
        None => {
            owned_data = load(None);
            &owned_data
        }
    };
    let mut n = 0;
    for (g, e) in data {
        let free = free_ids(g);
        n += e.own.iter().filter(|s| !free.contains(&s.as_str())).count() as i64;
    }
    n
}

/// `complete_count(data)` - Spiele, in denen alle Skins gehoeren.
pub fn complete_count(data: Option<&Data>) -> i64 {
    let owned_data;
    let data = match data {
        Some(d) => d,
        None => {
            owned_data = load(None);
            &owned_data
        }
    };
    data.iter().filter(|(g, e)| e.own.len() == ids(g).len()).count() as i64
}

/// `_check_achievements(data)`
fn check_achievements(data: &Data) {
    crate::achievements::event("skin_first", None);
    crate::achievements::event("skin_10", Some(bought_count(Some(data))));
    let full = complete_count(Some(data));
    crate::achievements::event("skin_full3", Some(full));
    if full >= catalog().games.len() as i64 {
        crate::achievements::event("skin_all", None);
    }
}

/// `seat_skin(game, player_ids, seat)` - `(skin_id, params)` eines Sitzplatzes.
///
/// Sitz 0 = aktives Profil (bzw. `player_ids[0]`); Sitz 1 = Profil von
/// Spieler 2 (Gast -> Standard). In Spielen ohne Skin je Sitz (Brett, Tuch)
/// gilt immer der Skin von Spieler 1. Traegt Spieler 2 den gleichen Skin wie
/// Spieler 1 (oder ist er Gast), bekommt er den Ausweich-Look aus `P2_LOOK`
/// (id `_p2`), sofern das Spiel einen hat.
pub fn seat_skin(game: &str, player_ids: &[Option<String>; 2], seat: usize) -> (String, Skin) {
    let active = profiles::active_id();
    let p1 = player_ids[0].clone().filter(|p| !p.is_empty()).unwrap_or_else(|| active.clone());
    let s1 = selected(game, if p1 == active { None } else { Some(p1.as_str()) });
    if seat == 0 || !per_seat(game) {
        let p = params(game, &s1);
        return (s1, p);
    }
    let s2 = match &player_ids[1] {
        None => None,
        Some(p2) if p2.is_empty() || is_guest(p2) => None,
        Some(p2) => Some(selected(game, if *p2 == active { None } else { Some(p2.as_str()) })),
    };
    let Some((look, clash)) = p2_look(game) else {
        // Kein Ausweich-Look: Gast spielt mit dem Standard-Skin.
        let sid = s2.unwrap_or_else(|| default_id(game).to_string());
        let p = params(game, &sid);
        return (sid, p);
    };
    if let Some(s2) = s2 {
        if s2 != s1 {
            let p = params(game, &s2);
            return (s2, p);
        }
    }
    if clash.contains(&s1) {
        let sid = default_id(game).to_string();
        let p = params(game, &sid);
        return (sid, p);
    }
    (P2_LOOK_ID.to_string(), Skin(look))
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn katalog_wie_python() {
        let g = games();
        assert_eq!(
            g,
            vec![
                "snake", "breakout", "tetris", "flappy", "2048", "minesweeper", "aim", "trex", "dame", "chess",
                "billiard", "minigolf", "bowling", "geodash"
            ]
        );
        for k in &g {
            assert_eq!(items(k).len(), 8, "{k}");
            assert_eq!(items(k)[0].price, 0, "{k}");
        }
        assert_eq!(free_ids("trex"), vec!["grey", "green", "orange", "blue"]);
        assert!(per_seat("snake") && per_seat("bowling") && !per_seat("chess"));
        assert!(p2_look("snake").is_some() && p2_look("tetris").is_none());
        assert_eq!(params("snake", "nope").rgb("body"), Some((80, 220, 120)));
        assert_eq!(params("breakout", "classic").rgb("fill"), None);
        assert_eq!(params("tetris", "neon").rgbs("cols").len(), 7);
    }

    #[test]
    fn bereinigt_streng() {
        let raw = json!({
            "snake": {"c": true, "e": -5, "own": ["coral", "nope", 3], "sel": "nope"},
            "trex": {"c": 1_000_000_000_000_i64, "e": "x", "own": "bad", "sel": "gold"},
            "nogame": {"c": 5},
            "tetris": "kaputt",
        });
        let cl = clean(raw.as_object().unwrap());
        let keys: Vec<&str> = cl.iter().map(|(k, _)| k.as_str()).collect();
        assert_eq!(keys, vec!["snake", "tetris", "trex"]);
        assert_eq!(
            cl[0].1,
            Entry { c: 0, e: 0, own: vec!["classic".into(), "coral".into()], sel: "classic".into() }
        );
        assert_eq!(cl[1].1.own, vec!["classic".to_string()]);
        assert_eq!(cl[2].1.c, MAX_COINS);
        assert_eq!(cl[2].1.own, vec!["grey", "green", "orange", "blue"]);
        assert_eq!(cl[2].1.sel, "grey");
        assert_eq!(cl[0].1.to_json().to_string(), r#"{"c":0,"e":0,"own":["classic","coral"],"sel":"classic"}"#);
    }
}
