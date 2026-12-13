#!/usr/bin/env node
/*
 * skins_check.js - Prüfstand für die Skin-Shops (headless, Node)
 * ===============================================================
 * Lädt die echten Dateien aus web/js/ mit einer kleinen DOM-/Canvas-Attrappe
 * in einen vm-Kontext und prüft - als Gegenstück zu tests/audit_skins.py:
 *
 * Katalog   (1) 14 Shop-Spiele, Preise, Ids, skinPreview je Spielklasse.
 * Daten     (2) PG.skins.clean (streng), buy/select/book, Speicher-Rundlauf, Kappe.
 * Spiel     (3) Game.earn/bookCoins (genau einmal, Menü/Sitz 2 nichts),
 *               replayUseSkins (alte Aufnahmen = Standard), Tetris-KI-Brett,
 *               T-Rex-Übernahme der alten Farbe + Taste C.
 *           (4) Verdienst: Minesweeper je Stufe, Aim (Treffer, Genauigkeit),
 *               Breakout (Steine, Goldstein).
 * Erfolge   (5) skin_first / skin_10 / skin_full3 / skin_all (64 allgemeine Erfolge).
 * Anzeige   (6) skinPreview aller Skins, ShopScreen in 14 Sprachen,
 *               Kaufen/Auswählen/zu wenig per Tastatur, Esc schließt.
 * Texte     (7) alle Shop-Schlüssel in den 14 Web-Sprachdateien.
 *
 *   node web/tools/skins_check.js
 *
 * Exit-Code 1, wenn eine Prüfung fehlschlägt.
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const JS = path.resolve(__dirname, "..", "js");
const FAILS = [];

function check(ok, label, detail) {
  console.log("  " + (ok ? "OK  " : "FAIL") + " " + label + (!ok && detail !== undefined ? "  -> " + JSON.stringify(detail) : ""));
  if (!ok) FAILS.push(label);
  return ok;
}

// ------------------------------------------------------------ DOM-Attrappe
/** Objekt, das jeden Zugriff/Aufruf schluckt (für DOM-Elemente). */
function anything() {
  const fn = function () {};
  const store = {};
  return new Proxy(fn, {
    get(_t, key) {
      if (key in store) return store[key];
      if (key === Symbol.toPrimitive) return () => 0;
      if (key === Symbol.iterator) return function* () {};
      if (key === "then") return undefined;
      if (key === "length") return 0;
      if (key === "getContext") return () => makeCtx();
      return anything();
    },
    set(_t, key, value) {
      store[key] = value;
      return true;
    },
    apply() {
      return anything();
    },
    construct() {
      return anything();
    },
  });
}

/** 2D-Context: misst Text grob (0,55 x Schriftgröße je Zeichen), zeichnet nichts. */
function makeCtx() {
  const state = { font: "10px sans-serif" };
  const noop = () => {};
  const grad = { addColorStop: noop };
  return new Proxy(state, {
    get(t, key) {
      if (key === "measureText") {
        return (s) => {
          const m = /(\d+(?:\.\d+)?)px/.exec(t.font || "");
          const px = m ? Number(m[1]) : 10;
          return { width: Array.from(String(s)).length * px * 0.55 };
        };
      }
      if (key === "createLinearGradient" || key === "createRadialGradient" || key === "createPattern" || key === "createConicGradient") return () => grad;
      if (key === "getImageData" || key === "createImageData") {
        return (a, b, c, d) => {
          const w = Math.max(1, Math.floor(c || a || 1)), h = Math.max(1, Math.floor(d || b || 1));
          return { width: w, height: h, data: new Uint8ClampedArray(w * h * 4) };
        };
      }
      if (key === "getTransform") return () => ({ a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 });
      if (key === "isPointInPath") return () => false;
      if (key === "canvas") return { width: 800, height: 600 };
      if (key in t) return t[key];
      return noop;
    },
    set(t, key, value) {
      t[key] = value;
      return true;
    },
  });
}

const lsData = {};
const localStorage = {
  getItem: (k) => (Object.prototype.hasOwnProperty.call(lsData, k) ? lsData[k] : null),
  setItem: (k, v) => {
    lsData[k] = String(v);
  },
  removeItem: (k) => {
    delete lsData[k];
  },
  key: (i) => Object.keys(lsData)[i] || null,
  get length() {
    return Object.keys(lsData).length;
  },
};

const listeners = {};
const ctx = {
  console, Math, Date, JSON, Map, Set, Array, Object, Number, String, Boolean, RegExp, Error, Symbol, Promise,
  Uint8Array, Uint8ClampedArray, Float32Array, Int32Array, Uint32Array, Proxy, Reflect, Intl, isFinite, isNaN,
  parseInt, parseFloat, performance, setTimeout, clearTimeout, queueMicrotask,
  localStorage,
  navigator: { language: "de", languages: ["de"] },
  location: { search: "", href: "file:///skins_check" },
  document: anything(),
  Image: function () {
    return anything();
  },
  Option: function () {
    return anything();
  },
  ResizeObserver: function () {
    return anything();
  },
  requestAnimationFrame: () => 0,
  addEventListener(name, fn) {
    (listeners[name] = listeners[name] || []).push(fn);
  },
  removeEventListener() {},
  devicePixelRatio: 1,
};
ctx.window = ctx;
ctx.globalThis = ctx;
vm.createContext(ctx);

function run(rel) {
  const file = path.join(JS, rel);
  vm.runInContext(fs.readFileSync(file, "utf8"), ctx, { filename: rel });
}

// Sprachen (alle 14) + Kern + die 14 Shop-Spiele (Manifest-Dateien)
const LANGS = ["de", "en", "fr", "es", "pt", "pl", "tr", "da", "no", "sv", "fi", "cs", "sl", "hr"];
for (const code of LANGS) run("lang/" + code + ".js");
for (const f of ["util.js", "achdefs.js"]) run("core/" + f);
run("games/ugc.js");
for (const f of ["profiles.js", "stats.js", "ach.js", "charts.js", "ui.js", "audio.js", "game.js", "replay.js",
  "matches.js", "dailyarchive.js", "matchview.js", "skindefs.js", "skins.js", "skinshop.js"]) run("core/" + f);
run("manifest.js");
const PG = ctx.PG;
PG.app = { pixelScale: 1, cssScale: 1, canvas: anything(), resetTransform() {}, backToMenu() {} };
PG.lang = "de";
PG.profiles.init();

const SHOP_IDS = {
  snake: "SnakeGame", breakout: "BreakoutGame", tetris: "TetrisGame", flappy: "FlappyGame", 2048: "Game2048",
  minesweeper: "MinesweeperGame", aim: "AimTrainerGame", trex: "TRexRunnerGame", dame: "DameGame",
  chess: "ChessGame", billiard: "BilliardGame", minigolf: "MiniGolfGame", bowling: "BowlingGame",
  geodash: "GeometryDashGame",
};
const WANT = Object.values(SHOP_IDS);
const loaded = new Set();
for (const m of ctx.PG_MANIFEST) {
  if (!WANT.includes(m.id)) continue;
  for (const f of m.files) {
    if (loaded.has(f)) continue;
    loaded.add(f);
    run(f.replace(/^js\//, ""));
  }
}

const S = PG.skins;
const D = PG.skinDefs;
const byId = (id) => PG.gameById[id];
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);

function quiet(g) {
  g.playSound = () => {};
  g.rumble = () => {};
  g.tone = () => {};
  return g;
}

function fresh() {
  PG.store.remove("skins");
  S.reset();
  PG.store.remove("ach");
  if (PG.ach.resetCache) PG.ach.resetCache();
}

function make(key, mode) {
  const e = byId(SHOP_IDS[key]);
  const modes = e.meta.modes && e.meta.modes.length ? e.meta.modes.map((m) => m[0]) : ["single"];
  return quiet(new e.cls(PG.W, PG.H, mode || modes[0]));
}

// ============================================================ (1) Katalog
console.log("\n== (1) Katalog");
const EXPECTED = ["snake", "breakout", "tetris", "flappy", "2048", "minesweeper", "aim", "trex", "dame", "chess",
  "billiard", "minigolf", "bowling", "geodash"];
check(eq(D.games, EXPECTED), "14 Shop-Spiele in Sammlungs-Reihenfolge", D.games);
for (const g of EXPECTED) {
  const its = S.items(g);
  const prices = its.map((it) => it.price);
  const n = its.length;
  const want = (g === "trex" ? [0, 0, 0, 0, 60, 150, 325, 450, 550, 700, 850, 1000] : D.prices).slice(0, n);
  check((n === 8 || n === 12) && eq(prices, want) && new Set(its.map((i) => i.id)).size === n, "Katalog " + g + " (" + n + " Skins)", prices);
  const e = byId(SHOP_IDS[g]);
  check(!!e && e.meta.key === g && typeof e.cls.skinPreview === "function", "Spielklasse " + SHOP_IDS[g] + " hat skinPreview");
}
const shopKeys = PG.games.filter((e) => S.hasShop(e.meta.key)).map((e) => e.meta.key).sort();
check(eq(shopKeys, EXPECTED.slice().sort()), "nur die 14 Spiele haben einen Shop", shopKeys);

// ============================================================ (2) Daten
console.log("\n== (2) Daten");
fresh();
const cl = S.clean({
  snake: { c: true, e: -5, own: ["coral", "nope", 3], sel: "nope" },
  trex: { c: 1e12, e: "x", own: "bad", sel: "gold" },
  nogame: { c: 5 },
  tetris: "kaputt",
});
check(eq(Object.keys(cl).sort(), ["snake", "tetris", "trex"]), "fremde Spiele fliegen raus", Object.keys(cl));
check(eq(cl.snake, { c: 0, e: 0, own: ["classic", "coral"], sel: "classic" }), "bool/negativ -> 0, unbekannte Ids weg, sel -> Standard", cl.snake);
check(cl.trex.c === D.maxCoins && eq(cl.trex.own, ["grey", "green", "orange", "blue"]) && cl.trex.sel === "grey",
  "Kappe MAX_COINS, T-Rex-Gratisfarben gehören immer", cl.trex);
check(eq(cl.tetris.own, ["classic"]) && cl.tetris.c === 0, "kaputter Eintrag -> Standard");
check(S.balance("snake") === 0 && !S.hasEntry("snake"), "leerer Start");
check(!S.buy("snake", "coral") && !S.hasEntry("snake"), "zu wenig -> nichts gespeichert");
check(S.book("snake", 100) === 100 && S.balance("snake") === 100, "book schreibt gut");
check(S.buy("snake", "coral") && S.balance("snake") === 70 && S.selected("snake") === "coral", "buy zieht ab und wählt aus");
check(S.buy("snake", "coral") && S.balance("snake") === 70, "schon im Besitz -> nur auswählen");
check(S.select("snake", "classic") && !S.select("snake", "gold") && S.selected("snake") === "classic", "select nur eigene Skins");
check(!S.buy("snake", "doesnotexist"), "unbekannter Skin -> false");
S.reset();
check(eq(PG.store.get("skins", {}).snake, { c: 70, e: 100, own: ["classic", "coral"], sel: "classic" }), "Rundlauf über den Speicher",
  PG.store.get("skins", {}));
S.book("snake", D.maxCoins);
check(S.balance("snake") === D.maxCoins, "Guthaben-Kappe beim Buchen");

// ============================================================ (3) Spiel
console.log("\n== (3) Spiel: earn / bookCoins / Replays");
fresh();
let g = make("snake");
g.earn(4, 0);
g.earn(0, 0);
g.earn(-2, 0);
g.earn(3, 1);
check(g.coinsPending(0) === 4 && g.coinsPending(1) === 0, "earn puffert; Sitz 2 im Einzelspieler nichts");
check(g.bookCoins() === 4 && S.balance("snake") === 4, "bookCoins schreibt gut");
check(g.bookCoins() === 0 && S.balance("snake") === 4, "bookCoins bucht genau einmal");
g = make("snake");
g.isMenu = true;
g.earn(5);
check(g.coinsPending() === 0, "Menü-Hintergrund verdient nichts");
g = make("snake");
g.replayUseSkins({ meta: {} });
check(g.skinId(0) === "classic", "alte Aufnahme ohne sk -> Standard");
g.replayUseSkins({ meta: { sk: ["gold", "_p2"] } });
check(g.skinId(0) === "gold" && g.skinId(1) === "_p2", "Aufnahme mit sk -> aufgenommene Skins");
g.replayUseSkins({ meta: { sk: ["nonsense", 5] } });
check(g.skinId(0) === "classic", "unbekannte sk-Ids -> Standard");
check(eq(g.replaySkinIds(), ["classic"]), "replaySkinIds Einzelspieler", g.replaySkinIds());
S.book("tetris", 500);
S.buy("tetris", "neon");
g = make("tetris");
check(g.skinId(0) === "neon" && g.skinId(1) === "classic", "Tetris: KI-Brett mit Standard-Skin", [g.skinId(0), g.skinId(1)]);
// T-Rex-Migration der alten Einstellung
fresh();
PG.settings.section("trex", { difficulty: "normal", skin: 1, night: true }).skin = 3;
g = make("trex");
check(S.selected("trex") === "blue" && S.hasEntry("trex"), "T-Rex: alte Farbe 3 -> blue übernommen", S.load());
g.cycleSkin();
check(S.selected("trex") === "grey", "T-Rex: Taste C wechselt zum nächsten eigenen Skin", S.selected("trex"));

// ============================================================ (4) Verdienst
console.log("\n== (4) Verdienst-Hooks");
fresh();
const ms = make("minesweeper");
[["beginner", 3], ["advanced", 8], ["expert", 20]].forEach(([preset, want], i) => {
  const m = make("minesweeper");
  m.presetIndex = i;
  m.startPlay ? m.startPlay() : null;
  m.clickCell ? m.clickCell(m.cols + 1) : null;
  for (let c = 0; c < m.cols * m.rows; c++) if (!m.mines.has(c) && !m.revealed.has(c) && !m.gameOver) m.reveal(c);
  check(m.won && m.coinsPending() === want, "Minesweeper-Sieg " + preset + " -> " + want, m.coinsPending());
});
let a = make("aim");
a.startRun();
for (let i = 0; i < 19; i++) {
  a.shots += 1;
  a.registerHit(a.targets[0], [0, 1.6, 10], 10);
}
check(a.coinsPending() === 1, "Aim: 1 Ring je 10 Treffer", a.coinsPending());
a.shots += 6;
a.finishRun();
check(a.coinsPending() === 1, "Aim: unter 80 % kein Bonus", a.coinsPending());
a = make("aim");
a.startRun();
for (let i = 0; i < 20; i++) {
  a.shots += 1;
  a.registerHit(a.targets[0], [0, 1.6, 10], 10);
}
a.shots += 5;
a.finishRun();
check(a.coinsPending() === 5, "Aim: ab 80 % (>= 20 Schüsse) +3", a.coinsPending());
const bo = make("breakout");
bo.startRun();
const br = bo.bricks.filter((b) => b.breakable).slice(0, 20);
for (const b of br) {
  b.kind = "normal";
  bo.bricks.splice(bo.bricks.indexOf(b), 1);
  bo.popBrick(b, false);
}
check(bo.coinsPending() === 2, "Breakout: 1 Ziegel je 10 Steine", bo.coinsPending());
const gold = bo.bricks.filter((b) => b.breakable)[0];
gold.kind = "gold";
bo.bricks.splice(bo.bricks.indexOf(gold), 1);
bo.popBrick(gold, false);
check(bo.coinsPending() === 5, "Breakout: Goldstein +3", bo.coinsPending());
const fb = make("flappy");
fb.newGame();
for (let i = 0; i < 7; i++) {
  fb.pipes = [{ x: fb.birdX - fb.pipeW, gy: fb.height * 0.5, gap: fb.height * 0.3, passed: false }];
  fb.movePipes(0);
}
check(fb.coinsPending() === 2, "Flappy Bird: 1 Feder je 3 Röhren", fb.coinsPending());
fb.pipes = [];
fb.birdY = fb.height * 0.4;
fb.pickups = [{ x: fb.birdX, y: fb.birdY, kind: "coin", taken: false }];
fb.collisions();
check(fb.coinsPending() === 3, "Flappy Bird: Münze +1", fb.coinsPending());
fb.score = 26;
fb.finish();
check(fb.coinsPending() === 7, "Flappy Bird: Silber-Medaille +4", fb.coinsPending());

// ============================================================ (5) Erfolge
console.log("\n== (5) Erfolge");
fresh();
const gen = PG.ach.defs().filter((d) => d.cat === "general");
check(gen.length === 64 && ["skin_first", "skin_10", "skin_full3", "skin_all"].every((id) => PG.ach.byId(id)),
  "64 allgemeine Erfolge inkl. der 4 Skin-Erfolge (achdefs.js)", gen.length);
S.book("2048", 100);
S.buy("2048", "ocean");
let u = PG.ach.unlocked();
check("skin_first" in u && !("skin_10" in u), "erster Kauf -> skin_first", Object.keys(u));
for (const gg of EXPECTED.slice(0, 3)) {
  S.book(gg, 5000);
  for (const it of S.items(gg)) S.buy(gg, it.id);
}
u = PG.ach.unlocked();
check("skin_10" in u && "skin_full3" in u && !("skin_all" in u), "10 Käufe / 3 volle Shops");
for (const gg of EXPECTED) {
  S.book(gg, 5000);
  for (const it of S.items(gg)) S.buy(gg, it.id);
}
check("skin_all" in PG.ach.unlocked(), "alle Shops komplett -> skin_all");
const ALL_SKINS = EXPECTED.reduce((a, g) => a + S.items(g).length, 0);
check(S.completeCount() === 14 && S.boughtCount() === ALL_SKINS - 14 - 3, "Zähler bought/complete", [S.boughtCount(), S.completeCount()]);

// ============================================================ (6) Anzeige
console.log("\n== (6) Anzeige");
let bad = [];
for (const gg of EXPECTED) {
  const cls = byId(SHOP_IDS[gg]).cls;
  for (const it of S.items(gg)) {
    for (const [w, h] of [[60, 44], [110, 80], [220, 160]]) {
      try {
        cls.skinPreview(makeCtx(), new PG.Rect(10, 10, w, h), it.p, 1.3);
      } catch (e) {
        bad.push(gg + "/" + it.id + " " + w + "x" + h + ": " + e.message);
      }
    }
  }
}
check(!bad.length, "skinPreview: " + ALL_SKINS + " Skins x 3 Größen", bad.slice(0, 5));
bad = [];
for (const code of LANGS) {
  PG.lang = code;
  for (const gg of ["snake", "chess", "minesweeper", "breakout"]) {
    try {
      const scr = new PG.ShopScreen(PG.app, byId(SHOP_IDS[gg]), null);
      scr.update(0.1);
      scr.draw(makeCtx());
    } catch (e) {
      bad.push(code + " " + gg + ": " + e.message);
    }
  }
}
PG.lang = "de";
check(!bad.length, "ShopScreen: 14 Sprachen", bad.slice(0, 5));
fresh();
const closed = [];
const scr = new PG.ShopScreen(PG.app, byId("MinesweeperGame"), () => closed.push(1));
const key = (k) => scr.handleEvent({ kind: "keydown", key: k });
key("Right");
check(scr.cursor === 1, "Pfeil rechts bewegt den Cursor", scr.cursor);
key("Return");
scr.update(0.1);
scr.draw(makeCtx());
check(!S.owned("minesweeper").includes("retro") && scr.toast > 0, "Enter ohne Guthaben kauft nichts (Meldung)");
S.book("minesweeper", 30);
key("Return");
check(S.owned("minesweeper").includes("retro") && S.balance("minesweeper") === 0 && S.selected("minesweeper") === "retro",
  "Enter kauft und wählt aus");
key("Left");
key("Return");
check(S.selected("minesweeper") === "classic", "Enter auf eigenem Skin wählt aus");
key("Escape");
check(closed.length === 1, "Esc schließt den Shop");

// ============================================================ (7) Texte
console.log("\n== (7) Texte");
const keys = ["pregame.shop", "pregame.back_short", "pregame.lamawiki_short", "shop.name", "shop.subtitle", "shop.buy",
  "shop.choose", "shop.chosen", "shop.too_poor", "shop.hint", "shop.earned"];
for (const gg of EXPECTED) {
  keys.push("cur." + S.currency(gg));
  for (const id of S.ids(gg)) keys.push("skin." + gg + "." + id);
}
for (const aid of ["skin_first", "skin_10", "skin_full3", "skin_all"]) keys.push("ach." + aid + ".name", "ach." + aid + ".desc");
const missing = [];
for (const code of LANGS) for (const k of keys) if (typeof ctx.PG_LANG[code][k] !== "string") missing.push(code + ":" + k);
check(!missing.length, "alle " + keys.length + " Shop-Texte in 14 Sprachen", missing.slice(0, 5));

console.log();
if (FAILS.length) {
  console.log("FEHLGESCHLAGEN: " + FAILS.length + " Prüfung(en)");
  for (const f of FAILS) console.log("  - " + f);
  process.exit(1);
}
console.log("Alle Prüfungen bestanden.");
