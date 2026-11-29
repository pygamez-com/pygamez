/*
 * skins.js - Skin-Shops (Nachbau von skins.py)
 * =============================================
 *
 * 14 Spiele haben eine EIGENE Währung, die man nur in diesem Spiel verdient
 * und im Shop desselben Spiels gegen Skins tauscht (reine Optik, nie
 * Spiellogik). Der Katalog (Preise, Farben, Sitzplatz-Regeln) kommt aus
 * PG.skinDefs (skindefs.js, erzeugt von devtools/export_skins.py) - die
 * einzige Quelle ist skins.py.
 *
 * Gespeichert wird je Profil über PG.store unter "skins" - dasselbe Objekt wie
 * der mem.json-Abschnitt "skins" der Desktop-Fassung:
 *
 *     {"snake": {"c": 42, "e": 120, "own": ["classic", "coral"], "sel": "coral"}, ...}
 *
 *     c = Guthaben, e = insgesamt verdient, own = eigene Skins (Katalog-
 *     Reihenfolge, Gratis-Skins immer dabei), sel = gewählter Skin.
 *
 * Die Web-Fassung ist Einzelspieler: es gibt nur das aktive Profil. Der
 * Sitzplatz 2 kommt nur in Replays vor (Ausweich-Look "_p2" in Snake).
 */
(function () {
  "use strict";

  const PG = window.PG;
  const D = () => PG.skinDefs;

  function int(v) {
    // wie skins._int: nur echte ganze Zahlen (kein bool), auf 0 .. MAX_COINS geklemmt
    if (typeof v !== "number" || !Number.isInteger(v)) return 0;
    return Math.max(0, Math.min(D().maxCoins, v));
  }

  PG.skins = {
    SECTION: "skins",
    P2_LOOK_ID: "_p2",
    _cache: null,
    _cacheProfile: null,

    // ----- Katalog -------------------------------------------------------
    games() {
      return D().games;
    },
    hasShop(game) {
      return !!(PG.skinDefs && Object.prototype.hasOwnProperty.call(D().catalog, game));
    },
    currency(game) {
      return D().catalog[game].cur;
    },
    items(game) {
      return D().catalog[game].items;
    },
    ids(game) {
      return this.items(game).map((it) => it.id);
    },
    item(game, skinId) {
      for (const it of this.items(game)) if (it.id === skinId) return it;
      return null;
    },
    defaultId(game) {
      return this.items(game)[0].id;
    },
    freeIds(game) {
      return this.items(game).filter((it) => it.price === 0).map((it) => it.id);
    },

    // ----- Speicher --------------------------------------------------------
    cleanEntry(game, raw) {
      raw = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
      const known = this.ids(game);
      const ownRaw = Array.isArray(raw.own) ? raw.own : [];
      const free = this.freeIds(game);
      const own = known.filter((s) => free.indexOf(s) >= 0 || ownRaw.indexOf(s) >= 0);
      let sel = raw.sel;
      if (own.indexOf(sel) < 0) sel = known[0];
      return { c: int(raw.c), e: int(raw.e), own, sel };
    },
    clean(raw) {
      raw = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
      const out = {};
      for (const g of D().games) {
        if (Object.prototype.hasOwnProperty.call(raw, g)) out[g] = this.cleanEntry(g, raw[g]);
      }
      return out;
    },
    /** Ganzer Abschnitt (gereinigt) des aktiven Profils - gecacht je Profil. */
    load() {
      if (this._cache === null || this._cacheProfile !== PG.store.profile) {
        this._cache = this.clean(PG.store.get(this.SECTION, {}));
        this._cacheProfile = PG.store.profile;
      }
      return this._cache;
    },
    _save(data) {
      data = this.clean(data);
      this._cache = data;
      this._cacheProfile = PG.store.profile;
      PG.store.set(this.SECTION, data);
    },
    /** Nach Profilwechsel/Import neu lesen. */
    reset() {
      this._cache = null;
    },
    entry(game) {
      const e = this.load()[game] || this.cleanEntry(game, {});
      return { c: e.c, e: e.e, own: e.own.slice(), sel: e.sel };
    },
    hasEntry(game) {
      return Object.prototype.hasOwnProperty.call(this.load(), game);
    },
    balance(game) {
      return this.entry(game).c;
    },
    owned(game) {
      return this.entry(game).own;
    },
    selected(game) {
      return this.entry(game).sel;
    },
    /** Zeichen-Parameter des gewählten (oder genannten) Skins. */
    params(game, skinId) {
      const sid = skinId != null ? skinId : this.selected(game);
      const it = this.item(game, sid) || this.items(game)[0];
      return it.p;
    },
    /** Wählt einen eigenen Skin. Rückgabe: true = gewählt. */
    select(game, skinId) {
      const data = Object.assign({}, this.load());
      const e = this.entry(game);
      if (e.own.indexOf(skinId) < 0) return false;
      if (Object.prototype.hasOwnProperty.call(data, game) && e.sel === skinId) return true;
      e.sel = skinId;
      data[game] = e;
      this._save(data);
      return true;
    },
    /** Kauft einen Skin und wählt ihn aus. false = zu wenig Guthaben / unbekannt. */
    buy(game, skinId) {
      const it = this.item(game, skinId);
      if (!it) return false;
      const data = Object.assign({}, this.load());
      const e = this.entry(game);
      if (e.own.indexOf(skinId) >= 0) return this.select(game, skinId);
      if (e.c < it.price) return false;
      e.c -= it.price;
      e.own = this.ids(game).filter((s) => e.own.indexOf(s) >= 0 || s === skinId);
      e.sel = skinId;
      data[game] = e;
      this._save(data);
      this._checkAchievements(data);
      return true;
    },
    /** Schreibt n verdiente Einheiten dem aktiven Profil gut. Rückgabe: gebucht. */
    book(game, n) {
      if (!this.hasShop(game)) return 0;
      n = int(Math.trunc(Number(n) || 0));
      if (n <= 0) return 0;
      const data = Object.assign({}, this.load());
      const e = this.entry(game);
      e.c = Math.min(D().maxCoins, e.c + n);
      e.e = Math.min(D().maxCoins, e.e + n);
      data[game] = e;
      this._save(data);
      return n;
    },
    /** Gekaufte (nicht kostenlose) Skins über alle Spiele. */
    boughtCount(data) {
      data = data || this.load();
      let n = 0;
      for (const g of Object.keys(data)) {
        const free = this.freeIds(g);
        n += data[g].own.filter((s) => free.indexOf(s) < 0).length;
      }
      return n;
    },
    /** Spiele, in denen alle Skins gehören. */
    completeCount(data) {
      data = data || this.load();
      return Object.keys(data).filter((g) => data[g].own.length === this.ids(g).length).length;
    },
    _checkAchievements(data) {
      try {
        PG.ach.event("skin_first");
        PG.ach.event("skin_10", this.boughtCount(data));
        const full = this.completeCount(data);
        PG.ach.event("skin_full3", full);
        if (full >= D().games.length) PG.ach.event("skin_all");
      } catch (e) {
        /* Erfolge dürfen den Kauf nie stören */
      }
    },
    /**
     * [skinId, params] eines Sitzplatzes (wie skins.seat_skin). Web: Sitz 0 =
     * aktives Profil; Sitz 2 gibt es nur in Replays (siehe Game.replayUseSkins).
     */
    seatSkin(game, seat) {
      const s1 = this.selected(game);
      if (!seat || D().perSeat.indexOf(game) < 0) return [s1, this.params(game, s1)];
      const look = D().p2Look[game];
      if (!look) {
        const sid = this.defaultId(game);
        return [sid, this.params(game, sid)];
      }
      if (look.clash.indexOf(s1) >= 0) {
        const sid = this.defaultId(game);
        return [sid, this.params(game, sid)];
      }
      return [this.P2_LOOK_ID, look.look];
    },
  };

  if (PG.profiles && PG.profiles.onSwitch) PG.profiles.onSwitch(() => PG.skins.reset());
})();
