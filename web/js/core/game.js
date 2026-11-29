/*
 * game.js - Basisklasse aller Spiele + Registrierung (Nachbau von game_base.py)
 * ============================================================================
 *
 *   (function () {
 *     "use strict";
 *     const { ui, draw, t } = PG;
 *
 *     class SnakeGame extends PG.Game {
 *       init()  { ... }            // einmalig VOR dem ersten reset()
 *       reset() { this.score = 0; this.gameOver = false; ... }
 *       update(dt) { ... }
 *       draw(ctx)  { ... }
 *       handleEvent(ev) { ... }
 *     }
 *
 *     PG.register(SnakeGame, {
 *       id: "SnakeGame",                  // = Python-Klassenname
 *       key: "snake",                     // highscore_key
 *       name: "Snake",                    // oder {default:"Chess", de:"Schach", ...}
 *       modes: [["classic", "snake.mode.classic"], ...],   // optional
 *       settingsKey: "snake", defaults: {wrap: false},      // optional
 *       wantsRightClick: false,
 *     });
 *   })();
 *
 * WICHTIG: keine Klassen-Felder ("foo = 1;" im Klassenrumpf) für Spielzustand
 * verwenden - die würden NACH reset() initialisiert und den Zustand
 * überschreiben. Zustand gehört in init()/reset().
 */
(function () {
  "use strict";

  const PG = window.PG;

  class Game {
    constructor(width, height, mode = "single") {
      this.width = width;
      this.height = height;
      this.mode = mode;
      this.multiplayer = false; // Web-Version: immer Einzelspieler
      this.settings = PG.settings.data;
      this.controls = PG.CONTROLS;
      this.score = 0;
      this.gameOver = false;
      this.paused = false;
      this.ctx = null;
      const meta = this.constructor.meta || {};
      this.meta = meta;
      this.highscoreKey = meta.key || "base";
      // Spiel-eigene Einstellungen (mit Standardwerten aufgefüllt)
      this.opts = meta.settingsKey ? PG.settings.section(meta.settingsKey, meta.defaults) : {};
      this.font = PG.ui.font(22);
      this.bigFont = PG.ui.font(48, true);
      this.accent = PG.ui.gameColor(meta.id);
      this.init();
      this.reset();
    }

    // ----- von Unterklassen zu überschreiben ------------------------------
    /** Einmalige Initialisierung (vor dem ersten reset). */
    init() {}
    /** Setzt das Spiel in den Startzustand zurück. */
    reset() {
      this.score = 0;
      this.gameOver = false;
    }
    /** Spiellogik; dt = vergangene Sekunden (max. 0.1). */
    update(dt) {}
    /** Zeichnet auf ctx (logische Koordinaten width x height). */
    draw(ctx) {}
    /** Eingabe-Ereignis (siehe ENGINE.md). */
    handleEvent(ev) {}
    /** Beim Verlassen des Spiels (Aufräumen, z.B. DOM-Elemente). */
    destroy() {}

    // Optionale Flags (dürfen auch Getter sein)
    get wantsRightClick() { return !!this.meta.wantsRightClick; }
    get wantsEscape() { return false; }
    get captureMouse() { return false; }
    /** Highscore-Banner bei Game Over? Modi ohne Highscore-Wertung liefern false. */
    get showHighscoreBanner() { return true; }
    /**
     * Match-Historie (matches.js): Spiele, deren Runden ohne Game Over enden
     * (Chip-Spiele, Geometry Dash, Labyrinth), melden jedes Match selbst über
     * logMatch() und liefern hier true - app.js schreibt dann beim Game
     * Over/Verlassen keinen eigenen Eintrag.
     */
    get matchManual() { return false; }

    // ----- Hilfsfunktionen -------------------------------------------------
    drawCenterText(ctx, text, font, color, yOffset = 0) {
      PG.ui.text(ctx, text, this.width / 2, this.height / 2 + yOffset, font, color, "center");
    }
    keyFor(player, action) {
      return (this.controls[player] || {})[action];
    }
    /** true, wenn key die Taste für action ist (WASD/Leertaste ODER Pfeile/Enter). */
    isAction(key, action, player) {
      const players = player ? [player] : ["p1", "p2"];
      return players.some((p) => (this.controls[p] || {})[action] === key);
    }
    /** true, wenn key keiner Aktion von Spieler 1/2 zugeordnet ist (feste Zusatztasten). */
    keyIsFree(key) {
      return !["p1", "p2"].some((p) => Object.values(this.controls[p] || {}).includes(key));
    }
    playSound(name) {
      PG.audio.play(name);
    }
    tone(freq, dur, wave, vol) {
      PG.audio.tone(freq, dur, wave, vol);
    }
    rumble(ms = 120) {
      PG.audio.rumble(ms);
    }
    /** Speichert this.opts / this.settings dauerhaft. */
    saveSettings() {
      PG.settings.save();
    }
    /** Sieg/Niederlage an die Statistik melden (pro Partie nur einmal). */
    reportResult(won) {
      if (this._resultReported) return;
      this._resultReported = true;
      // Für die Match-Historie (app.js liest es beim Game Over).
      this._matchResult = won ? 1 : 0;
      PG.stats.recordResult(this.highscoreKey, !!won);
    }
    /**
     * Neue Runde innerhalb derselben Partie (z.B. Revanche im Brettspiel):
     * gibt reportResult() wieder frei, ohne dass gameOver umschalten muss.
     */
    resumeFromGameOver() {
      // Game Over aufheben, ohne dass app.js eine neue Partie zählt
      // (z.B. Rückgängig nach dem letzten Zug bei 2048).
      this.gameOver = false;
      this._resumeSameGame = true;
      // Match-Historie: das schon gespeicherte Match wird beim nächsten
      // Eintrag ersetzt (es ist ja dieselbe Partie).
      if (this._matchLogged) {
        this._matchLogged = false;
        this._matchReplace = true;
      }
    }
    newRoundResult() {
      this._resultReported = false;
      this._matchResult = null;
    }

    // ----- Match-Historie (matches.js) ---------------------------------------
    /**
     * Läuft gerade ein Match? Nur dann zählt die Match-Dauer mit.
     * Standard: alles außer dem spiel-eigenen Setup-Screen (die meisten Spiele
     * haben this.state === "setup"). Spiele mit anderen Menü-Zuständen dürfen
     * das überschreiben.
     */
    get matchActive() {
      return this.state !== "setup";
    }
    /**
     * Punktwert des Matches (Standard: this.score). Modi, die nicht in den
     * Highscore zählen, lassen this.score auf 0 - sie liefern hier ihren
     * eigentlichen Rundenwert.
     */
    matchScore() {
      const score = this.score;
      return Number.isInteger(score) ? score : Math.trunc(Number(score) || 0);
    }
    /** Details des Matches für die Historie (kleines Objekt) oder null (Schlüssel: PG.matches.INFO_KEYS). */
    matchInfo() {
      return null;
    }
    /** Zusätzliche Flags (z.B. PG.matches.F_DAILY im Tagesmodus). */
    matchFlags() {
      return 0;
    }
    /**
     * Ein Match ist zu Ende - für Spiele mit matchManual = true.
     * Dauer = gesammelte aktive Spielzeit seit dem letzten Eintrag.
     * result: 1 Sieg, 0 Niederlage, 2 Remis, null unbekannt.
     */
    logMatch(score, result = null, info = null, mode = null, flags = 0) {
      if (this.isMenu) return;
      try {
        const dur = Math.trunc(this._matchTime || 0);
        this._matchTime = 0;
        PG.matches.record(this.highscoreKey, mode == null ? this.mode : mode,
          score, result, dur, flags | this.matchFlags(), info);
      } catch (e) {
        // Die Historie darf ein Spiel nie stören.
      }
    }
    // ----- Skin-Shops (skins.js) ---------------------------------------------
    _seatSkin(seat) {
      const cache = this._skinCache || (this._skinCache = {});
      let hit = cache[seat];
      if (hit === undefined) {
        hit = [null, {}];
        try {
          if (PG.skins && PG.skins.hasShop(this.highscoreKey)) hit = PG.skins.seatSkin(this.highscoreKey, seat);
        } catch (e) {
          /* ohne Shop: leere Parameter */
        }
        cache[seat] = hit;
      }
      return hit;
    }
    /**
     * Zeichen-Parameter des gewählten Skins eines Sitzplatzes ({} ohne Shop).
     * Wird erst beim ersten Zugriff geladen und danach gecacht.
     */
    skin(seat = 0) {
      return this._seatSkin(seat)[1];
    }
    /** Id des Skins eines Sitzplatzes (für Cache-Schlüssel und Replays). */
    skinId(seat = 0) {
      return this._seatSkin(seat)[0];
    }
    /** Skin-Ids für die Replay-Kopfdaten ("sk"): Spieler 1 [, Spieler 2]. */
    replaySkinIds() {
      const out = [this.skinId(0)];
      if (this.multiplayer) out.push(this.skinId(1));
      return out.filter((s) => typeof s === "string");
    }
    /** Wiedergabe: die aufgenommenen Skins zeigen (alte Replays: Standard). */
    replayUseSkins(rep) {
      try {
        const S = PG.skins;
        const key = this.highscoreKey;
        if (!S || !S.hasShop(key)) return;
        const meta = rep && typeof rep === "object" ? rep.meta : null;
        let sk = meta && typeof meta === "object" ? meta.sk : null;
        sk = Array.isArray(sk) ? sk : [];
        const look = PG.skinDefs.p2Look[key];
        const cache = (this._skinCache = {});
        for (const seat of [0, 1]) {
          const sid = seat < sk.length ? sk[seat] : null;
          let hit;
          if (seat === 1 && sid === S.P2_LOOK_ID && look) hit = [sid, look.look];
          else if (typeof sid === "string" && S.item(key, sid)) hit = [sid, S.params(key, sid)];
          else if (seat === 1 && look) hit = [S.P2_LOOK_ID, look.look];
          else {
            const did = S.defaultId(key);
            hit = [did, S.params(key, did)];
          }
          cache[seat] = hit;
        }
      } catch (e) {
        /* Replays laufen notfalls mit dem gewählten Skin */
      }
    }
    /**
     * Verdient n Einheiten der Spielwährung (Skin-Shop) für einen Sitzplatz.
     * Nur gesammelt - gutgeschrieben wird einmal bei Game Over bzw. beim
     * Verlassen (app.saveHighscore -> bookCoins).
     */
    earn(n, seat = 0) {
      if (this.isMenu || !(n > 0) || (seat !== 0 && seat !== 1)) return;
      if (seat === 1 && !this.multiplayer) return;
      const buf = this._coinsRun || (this._coinsRun = [0, 0]);
      buf[seat] += Math.trunc(n);
    }
    /**
     * Schreibt den Puffer gut (genau einmal) und gibt die Summe zurück. app.js
     * ruft das bei Game Over / Verlassen; Spiele ohne Game Over (Geometry
     * Dash) können es selbst aufrufen.
     */
    bookCoins() {
      const buf = this._coinsRun;
      if (!buf || !(buf[0] || buf[1])) return 0;
      this._coinsRun = [0, 0];
      try {
        return PG.skins.book(this.highscoreKey, buf[0]);
      } catch (e) {
        return 0; // Die Gutschrift darf das Spiel nie stören.
      }
    }
    /** Schon verdient, aber noch nicht gutgeschrieben (für eigene HUDs). */
    coinsPending(seat = 0) {
      return this._coinsRun ? this._coinsRun[seat] : 0;
    }

    /** Erfolgs-Ereignis (z.B. "tile_2048") - wird in der Statistik vermerkt. */
    achEvent(id, value) {
      PG.stats.event(id, value);
    }
    /** Aktueller Highscore dieses Spiels. */
    get highscore() {
      return PG.highscore.get(this.highscoreKey);
    }
  }
  PG.Game = Game;

  // ------------------------------------------------------------- Registrierung
  PG.games = [];
  PG.gameById = {};

  /** Meldet ein Spiel an (Aufruf am Ende jeder Spieldatei). */
  PG.register = function (cls, meta) {
    if (!meta || !meta.id) throw new Error("PG.register: meta.id fehlt");
    cls.meta = meta;
    const entry = { id: meta.id, cls, meta };
    if (PG.gameById[meta.id]) {
      const i = PG.games.findIndex((g) => g.id === meta.id);
      PG.games[i] = entry;
    } else {
      PG.games.push(entry);
    }
    PG.gameById[meta.id] = entry;
    return cls;
  };

  /** Anzeigename eines Spiels in der aktiven Sprache. */
  PG.gameName = function (entryOrId) {
    const e = typeof entryOrId === "string" ? PG.gameById[entryOrId] : entryOrId;
    if (!e) return String(entryOrId);
    return PG.pick(e.meta.name) || e.id;
  };
})();
