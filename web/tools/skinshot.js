#!/usr/bin/env node
/*
 * skinshot.js - Skin-Shop-Prüfstand: rendert Shop-Screens bzw. Spiele mit
 * einem gewählten Skin in headless Chrome (tools/skinshot.html) und speichert
 * Screenshots nach web/tools/shots/skin-<GameId>-<view>[-<tag>].png.
 *
 *   node web/tools/skinshot.js shop all               # Shop aller 14 Spiele (Skin Nr. 3 gewählt)
 *   node web/tools/skinshot.js shop SnakeGame
 *   node web/tools/skinshot.js game SnakeGame rainbow "Return@5" [frames] [tag]
 *
 * Exit-Code 1, wenn eine Seite Fehler gemeldet hat.
 */
"use strict";

const { execFileSync } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

const WEB = path.resolve(__dirname, "..");
const CHROME = [
  process.env.CHROME,
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
  path.join(process.env.LOCALAPPDATA || "", "Google\\Chrome\\Application\\chrome.exe"),
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
].filter(Boolean).find((p) => fs.existsSync(p));
if (!CHROME) {
  console.error("Kein Chrome/Edge gefunden.");
  process.exit(2);
}

// Shop-Spiele (Web-Klassen-Ids) und je ein bunter Skin für die Prüfbilder.
const SHOP = {
  SnakeGame: "tiger", BreakoutGame: "lava", TetrisGame: "neon", FlappyGame: "bee", Game2048: "sunset",
  MinesweeperGame: "ice", AimTrainerGame: "neon", TRexRunnerGame: "purple", DameGame: "amber",
  ChessGame: "rose", BilliardGame: "oak", MiniGolfGame: "soccer", BowlingGame: "lava",
  GeometryDashGame: "toxic",
};

function chrome(extra, url) {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "pgz-skinshot-"));
  try {
    return execFileSync(CHROME, ["--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
      "--allow-file-access-from-files", "--mute-audio", "--hide-scrollbars", `--user-data-dir=${profile}`,
      "--virtual-time-budget=20000", ...extra, url], { encoding: "utf8", timeout: 120000, maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "pipe"] });
  } finally {
    try {
      fs.rmSync(profile, { recursive: true, force: true });
    } catch (e) {}
  }
}

function job(id, params, tag) {
  const file = path.join(WEB, "tools", "skinshot.html").replace(/\\/g, "/");
  const url = "file:///" + file.replace(/^\/+/, "") + "?" + new URLSearchParams(Object.assign({ game: id }, params)).toString();
  const html = chrome(["--dump-dom"], url);
  const m = /<pre id="result">([\s\S]*?)<\/pre>/.exec(html);
  let res = null;
  try {
    res = JSON.parse(m[1].replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&"));
  } catch (e) {
    console.log(`✗ ${id} ${tag}: kein Ergebnis`);
    return false;
  }
  const dir = path.join(WEB, "tools", "shots");
  fs.mkdirSync(dir, { recursive: true });
  const out = path.join(dir, `skin-${id}-${tag}.png`);
  chrome([`--screenshot=${out}`, "--window-size=800,600"], url);
  const ok = !res.errors.length;
  console.log(`${ok ? "✓" : "✗"} ${id} ${tag} skin=${res.skinId || params.skin || "-"} pending=${res.pending} state=${res.state} -> ${out}`);
  for (const e of res.errors) console.log(`    [${e.where}] ${e.message}\n      ${(e.stack || "").split("\n").slice(0, 4).join("\n      ")}`);
  return ok;
}

const [view, which, skin, keys, frames, tag] = process.argv.slice(2);
let ok = true;
if (view === "shop") {
  const ids = !which || which === "all" ? Object.keys(SHOP) : [which];
  for (const id of ids) ok = job(id, { view: "shop", skin: SHOP[id], cursor: "5", coins: "120" }, "shop") && ok;
} else if (view === "game") {
  ok = job(which, { view: "game", skin: skin || SHOP[which], keys: keys || "", frames: frames || "90" }, tag || "game");
} else {
  console.log("Aufruf: skinshot.js shop <id|all> | game <id> [skin] [keys] [frames] [tag]");
  process.exit(2);
}
process.exit(ok ? 0 : 1);
