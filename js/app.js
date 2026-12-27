/**
 * More Life Chinese — library shell
 * Loads ./data/vocab.json, filters/renders list + detail, tab + hash routing.
 * Exposes window.App = { cards, filtered, filters, keywords, posList, counts }
 * Study UI is owned by js/cards.js (Cards.init / startSession).
 */
(function () {
  "use strict";

  const VOCAB_URL = "./data/vocab.json";
  const ENRICH_URL = "./data/enrich.json";
  const CHARACTERS_URL = "./data/characters.json?v=2";
  const CHARACTER_MEMORY_URL = "./data/character-memory.json?v=4";
  const COMPONENT_LEXICON_URL = "./data/component-lexicon.json?v=2";

  /** @type {{ cards: any[], filtered: any[], filters: object, keywords: string[], posList: string[], counts: object }} */
  const App = {
    cards: [],
    filtered: [],
    filters: {
      search: "",
      status: "all",
      pos: "",
      keyword: "",
    },
    keywords: [],
    posList: [],
    counts: { total: 0, learning: 0, known: 0 },
    characters: null,
    charactersPromise: null,
    characterMemory: null,
    componentLexicon: null,
    characterMemoryPromise: null,
  };

  window.App = App;

  const THEME_KEYWORDS = [
    "common-3500",
    "food",
    "emotion",
    "work",
    "relationship",
    "internet",
    "travel",
    "body",
    "time",
    "daily-life",
    "idiom",
  ];

  const els = {
    search: document.getElementById("search-input"),
    statusFilters: document.getElementById("status-filters"),
    posFilter: document.getElementById("pos-filter"),
    keywordChips: document.getElementById("keyword-chips"),
    filtersToggle: document.getElementById("filters-toggle"),
    filtersPanel: document.getElementById("filters-panel"),
    stats: document.getElementById("stats-line"),
    list: document.getElementById("card-list"),
    detail: document.getElementById("card-detail"),
    detailBody: document.getElementById("detail-body"),
    viewLibrary: document.getElementById("view-library"),
    viewStudy: document.getElementById("view-study"),
    viewProgress: document.getElementById("view-progress"),
    tabs: document.querySelectorAll(".tab-bar .tab"),
    loading: document.getElementById("loading-banner"),
    error: document.getElementById("error-banner"),
  };

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function normalize(s) {
    if (window.Pinyin && typeof window.Pinyin.fold === "function") {
      return window.Pinyin.fold(s);
    }
    return String(s ?? "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }

  function showPinyin(value) {
    if (window.Pinyin && typeof window.Pinyin.format === "function") {
      return window.Pinyin.format(value || "");
    }
    return value || "";
  }

  function libraryShown() {
    const view = els.viewLibrary || document.getElementById("view-library");
    return !!(view && !view.hidden);
  }

  function setLoading(on) {
    if (!els.loading) return;
    els.loading.hidden = !on;
  }

  function setError(msg) {
    if (!els.error) return;
    if (msg) {
      els.error.hidden = false;
      els.error.textContent = msg;
    } else {
      els.error.hidden = true;
      els.error.textContent = "";
    }
  }

  function applyFilters() {
    App.filtered = App.cards.filter(matchesFilters);
    if (els.list && libraryShown()) els.list.scrollTop = 0;
    renderStats();
    renderList();
  }

  function renderStats() {
    if (!els.stats) return;
    const shown = App.filtered.length;
    const { total, learning, known } = App.counts;
    const parts = [`${shown} shown`];
    if (total) parts.push(`${total} total`);
    if (learning || known) parts.push(`${learning} learning · ${known} known`);
    els.stats.textContent = parts.join(" · ");
  }

  const cardById = new Map();
  const cardOrder = new Map();
  const rowById = new Map();
  let persistQueue = [];
  let persistDelay = 0;
  let persistIdle = 0;
  let studyRefreshTimer = 0;
  let renderGen = 0;
  const statusTapAt = new Map();

  function indexCards() {
    cardById.clear();
    cardOrder.clear();
    App.cards.forEach((card, index) => {
      cardById.set(card.id, card);
      cardOrder.set(card.id, index);
    });
  }

  function matchesFilters(card) {
    const q = normalize(App.filters.search.trim());
    const { status, pos, keyword } = App.filters;
    if (status !== "all" && card.status !== status) return false;
    if (pos && card.pos !== pos) return false;
    if (keyword) {
      const kws = Array.isArray(card.keywords) ? card.keywords : [];
      if (!kws.includes(keyword)) return false;
    }
    if (!q) return true;
    if (window.Pinyin && typeof window.Pinyin.matches === "function") {
      return window.Pinyin.matches(q, card);
    }
    const hay = [card.hanzi, card.pinyin, card.gloss, card.pos]
      .map(normalize)
      .join(" ");
    return hay.includes(q);
  }

  function statusLabel(card, next) {
    return next === "known"
      ? `Mark ${card.hanzi} as known`
      : `Mark ${card.hanzi} as learning`;
  }

  function buildRow(card) {
    const row = document.createElement("div");
    row.className = "list-row ui-card";
    row.setAttribute("role", "listitem");
    row.dataset.id = card.id;
    rowById.set(card.id, row);

    const open = document.createElement("button");
    open.type = "button";
    open.className = "list-open";
    const openLabel = [card.hanzi, showPinyin(card.pinyin), card.gloss].filter(Boolean).join(", ");
    open.setAttribute("aria-label", `Open ${openLabel}`);
    open.addEventListener("click", () => openDetail(card.id));

    const hanzi = document.createElement("span");
    hanzi.className = "list-hanzi";
    hanzi.setAttribute("aria-hidden", "true");
    hanzi.innerHTML =
      escapeHtml(card.hanzi) +
      (card.audio
        ? '<span class="list-audio-dot" title="Has audio" aria-hidden="true"></span>'
        : "");

    const pinyin = document.createElement("span");
    pinyin.className = "list-pinyin";
    pinyin.setAttribute("aria-hidden", "true");
    pinyin.textContent = showPinyin(card.pinyin);

    const gloss = document.createElement("span");
    gloss.className = "list-gloss";
    gloss.setAttribute("aria-hidden", "true");
    gloss.textContent = card.gloss || "";

    const pill = document.createElement("button");
    pill.type = "button";
    pill.className = `badge badge-${card.status} list-status`;
    pill.textContent = card.status;
    const next = card.status === "known" ? "learning" : "known";
    pill.setAttribute("aria-label", statusLabel(card, next));
    pill.addEventListener("pointerdown", (e) => {
      e.stopPropagation();
    });
    pill.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      const upcoming = card.status === "known" ? "learning" : "known";
      setCardStatus(card.id, upcoming);
    });

    row.append(open, hanzi, pinyin, gloss, pill);
    return row;
  }

  function clearEmptyState() {
    if (!els.list) return;
    els.list.querySelectorAll(":scope > .list-empty, :scope > .list-error").forEach((node) => {
      node.remove();
    });
  }

  function ensureRow(card) {
    const existing = rowById.get(card.id);
    if (existing) return existing;
    return buildRow(card);
  }

  function listInSync() {
    if (!els.list) return false;
    const rows = els.list.querySelectorAll(":scope > .list-row");
    if (rows.length !== App.filtered.length) return false;
    for (let i = 0; i < rows.length; i++) {
      if (rows[i].dataset.id !== App.filtered[i].id) return false;
    }
    return true;
  }

  function renderList() {
    const job = ++renderGen;
    if (!els.list) return;
    if (!libraryShown()) {
      App.listDirty = true;
      return;
    }
    App.listDirty = false;
    if (!App.filtered.length) {
      els.list.querySelectorAll(":scope > .list-row").forEach((row) => row.remove());
      els.list.innerHTML =
        `<p class="list-empty">` +
        `<span class="list-empty-title">此架暂空</span>` +
        `<span class="list-empty-hint">Nothing on this shelf. Clear a filter or try a broader search.</span>` +
        `</p>`;
      return;
    }
    if (listInSync()) return;

    clearEmptyState();
    const want = new Set(App.filtered.map((card) => card.id));
    els.list.querySelectorAll(":scope > .list-row").forEach((row) => {
      if (!want.has(row.dataset.id)) row.remove();
    });

    const missing = [];
    for (const card of App.filtered) {
      const row = rowById.get(card.id);
      if (!row || row.parentElement !== els.list) missing.push(card);
    }
    const placeBatch = (batch) => {
      for (const card of batch) {
        if (job !== renderGen) return;
        const row = rowById.get(card.id);
        if (row && row.parentElement === els.list) continue;
        placeRow(card);
      }
    };
    placeBatch(missing.splice(0, 24));
    const pump = () => {
      if (job !== renderGen || !libraryShown() || !missing.length) return;
      placeBatch(missing.splice(0, 80));
      if (missing.length && job === renderGen) requestAnimationFrame(pump);
    };
    if (missing.length) requestAnimationFrame(pump);
  }

  function paintRowStatus(row, card) {
    const pill = row.querySelector(".list-status");
    if (!pill) return;
    const next = card.status === "known" ? "learning" : "known";
    pill.className = `badge badge-${card.status} list-status`;
    pill.textContent = card.status;
    pill.setAttribute("aria-label", statusLabel(card, next));
    row.classList.remove("is-status-changed");
    requestAnimationFrame(() => {
      if (!row.isConnected) return;
      row.classList.add("is-status-changed");
      pill.classList.add("is-flash");
    });
  }

  function rowElement(id) {
    const row = rowById.get(id);
    return row && row.isConnected ? row : null;
  }

  function removeFiltered(card) {
    const index = App.filtered.indexOf(card);
    if (index >= 0) App.filtered.splice(index, 1);
  }

  function insertFiltered(card) {
    const order = cardOrder.get(card.id);
    const at = App.filtered.findIndex((other) => cardOrder.get(other.id) > order);
    if (at < 0) App.filtered.push(card);
    else App.filtered.splice(at, 0, card);
  }

  function syncRow(card) {
    const visible = matchesFilters(card);
    const row = rowElement(card.id);
    if (!visible) {
      removeFiltered(card);
      if (row) row.remove();
      if (libraryShown() && els.list && !els.list.querySelector(":scope > .list-row")) renderList();
      return;
    }
    if (!App.filtered.includes(card)) insertFiltered(card);
    if (row) {
      paintRowStatus(row, card);
      return;
    }
    if (!libraryShown()) {
      App.listDirty = true;
      return;
    }
    placeRow(card);
    const placed = rowById.get(card.id);
    if (placed) {
      placed.classList.add("is-status-changed");
      const pill = placed.querySelector(".list-status");
      if (pill) pill.classList.add("is-flash");
    }
  }

  function placeRow(card) {
    if (!els.list) return null;
    clearEmptyState();
    const row = ensureRow(card);
    if (row.parentElement === els.list) return row;
    const order = cardOrder.get(card.id);
    const rows = els.list.querySelectorAll(":scope > .list-row");
    const last = rows[rows.length - 1];
    if (!last || (cardOrder.get(last.dataset.id) ?? -1) <= order) {
      els.list.appendChild(row);
      return row;
    }
    for (const existing of rows) {
      if ((cardOrder.get(existing.dataset.id) ?? Infinity) > order) {
        els.list.insertBefore(row, existing);
        return row;
      }
    }
    els.list.appendChild(row);
    return row;
  }

  function renderPosOptions() {
    if (!els.posFilter) return;
    const current = App.filters.pos;
    els.posFilter.innerHTML = `<option value="">All POS</option>`;
    for (const p of App.posList) {
      const opt = document.createElement("option");
      opt.value = p;
      opt.textContent = p;
      els.posFilter.appendChild(opt);
    }
    els.posFilter.value = current || "";
  }

  function renderKeywordChips() {
    if (!els.keywordChips) return;
    els.keywordChips.replaceChildren();

    const available = new Set(App.keywords);
    const chips = THEME_KEYWORDS.filter((k) => available.has(k));
    if (App.filters.keyword && !chips.includes(App.filters.keyword)) {
      chips.unshift(App.filters.keyword);
    }

    const clear = document.createElement("button");
    clear.type = "button";
    clear.className = "chip chip-keyword ui-chip" + (App.filters.keyword ? "" : " is-active");
    clear.textContent = "All topics";
    clear.addEventListener("click", () => setKeywordFilter(""));
    els.keywordChips.appendChild(clear);

    for (const kw of chips) {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className =
        "chip chip-keyword ui-chip" + (App.filters.keyword === kw ? " is-active" : "");
      chip.textContent = kw;
      chip.addEventListener("click", () =>
        setKeywordFilter(App.filters.keyword === kw ? "" : kw)
      );
      els.keywordChips.appendChild(chip);
    }
  }

  function isWideLayout() {
    return window.matchMedia("(min-width: 900px)").matches;
  }

  function setFiltersOpen(open) {
    if (!els.filtersPanel || !els.filtersToggle) return;
    const forceOpen = isWideLayout();
    const next = forceOpen ? true : open;
    els.filtersPanel.hidden = !next;
    els.filtersToggle.setAttribute("aria-expanded", next ? "true" : "false");
    els.filtersToggle.classList.toggle("is-open", next);
  }

  function syncLayoutMode() {
    document.documentElement.classList.toggle("layout-wide", isWideLayout());
    if (isWideLayout()) setFiltersOpen(true);
  }

  function setKeywordFilter(keyword) {
    App.filters.keyword = keyword || "";
    renderKeywordChips();
    applyFilters();
    if (keyword) setFiltersOpen(true);
  }

  function setPosFilter(pos) {
    App.filters.pos = pos || "";
    if (els.posFilter) els.posFilter.value = App.filters.pos;
    applyFilters();
    if (pos) setFiltersOpen(true);
  }

  function filterByTopic(topic) {
    App.filters.status = "all";
    App.filters.pos = "";
    if (els.posFilter) els.posFilter.value = "";
    els.statusFilters?.querySelectorAll(".chip-status").forEach((c) => {
      c.classList.toggle("is-active", c.dataset.status === "all");
    });
    setKeywordFilter(topic || "");
    closeDetail();
    showTab("library");
    history.replaceState(null, "", "#library");
  }

  function filterByPos(pos) {
    App.filters.status = "all";
    App.filters.keyword = "";
    renderKeywordChips();
    els.statusFilters?.querySelectorAll(".chip-status").forEach((c) => {
      c.classList.toggle("is-active", c.dataset.status === "all");
    });
    setPosFilter(pos || "");
    closeDetail();
    showTab("library");
    history.replaceState(null, "", "#library");
  }

  function canonicalTab(name) {
    if (name === "library" || name === "progress") return name;
    return "practice";
  }

  function enhanceStudyDashboard() {
    const idle = document.getElementById("study-idle");
    const start = document.getElementById("study-start");
    const hero = idle && idle.querySelector(".study-hero");
    const bar = document.querySelector("#study-session .study-progress-bar");
    const fill = document.getElementById("study-progress-fill");

    if (hero) hero.classList.add("learning-hero");
    if (start) start.classList.add("primary-action");
    if (bar) {
      bar.classList.add("progress-track");
      bar.setAttribute("role", "progressbar");
      bar.setAttribute("aria-valuemin", "0");
      bar.setAttribute("aria-valuemax", "20");
    }
    if (fill) fill.classList.add("progress-fill");
    if (window.Daily && typeof window.Daily.paint === "function") window.Daily.paint();
  }

  function recomputeCounts() {
    if (window.StatusStore) {
      App.counts = window.StatusStore.counts(App.cards);
    } else {
      App.counts = {
        total: App.cards.length,
        learning: App.cards.filter((c) => c.status === "learning").length,
        known: App.cards.filter((c) => c.status === "known").length,
      };
    }
    enhanceStudyDashboard();
  }

  function bumpCounts(from, to) {
    if (!App.counts || from === to) return;
    if (from === "known") App.counts.known -= 1;
    else App.counts.learning -= 1;
    if (to === "known") App.counts.known += 1;
    else App.counts.learning += 1;
  }

  function syncStatusKeyword(card) {
    const kws = (Array.isArray(card.keywords) ? card.keywords : []).filter(
      (k) => k !== "learning" && k !== "known"
    );
    if (card.status) kws.push(card.status);
    kws.sort();
    card.keywords = kws;
  }

  function scheduleStudyRefresh() {
    if (studyRefreshTimer) clearTimeout(studyRefreshTimer);
    studyRefreshTimer = setTimeout(() => {
      studyRefreshTimer = 0;
      enhanceStudyDashboard();
      const progressView = document.getElementById("view-progress");
      if (
        progressView &&
        !progressView.hidden &&
        window.Progress &&
        typeof window.Progress.render === "function"
      ) {
        window.Progress.render();
      }
    }, 1000);
  }

  function flushPersist() {
    if (persistDelay) {
      clearTimeout(persistDelay);
      persistDelay = 0;
    }
    if (persistIdle && typeof cancelIdleCallback === "function") {
      cancelIdleCallback(persistIdle);
      persistIdle = 0;
    }
    const batch = persistQueue.splice(0);
    if (!batch.length || !window.StatusStore) return;
    for (const item of batch) {
      const card = cardById.get(item.id);
      if (card) window.StatusStore.setCardStatus(card, item.status);
    }
    scheduleStudyRefresh();
  }

  function applyRemoteProgress() {
    if (!window.StatusStore || !Array.isArray(App.cards)) return 0;
    const previous = new Map();
    for (const card of App.cards) previous.set(card.id, card.status);
    window.StatusStore.applyToCards(App.cards);
    const changed = [];
    for (const card of App.cards) {
      if (previous.get(card.id) !== card.status) changed.push(card);
    }
    if (!changed.length) {
      enhanceStudyDashboard();
      return 0;
    }
    for (const card of changed) syncRow(card);
    recomputeCounts();
    renderStats();
    if (els.detail && !els.detail.hidden && location.hash.startsWith("#word/")) {
      const openId = decodeURIComponent(location.hash.slice("#word/".length));
      if (changed.some((card) => card.id === openId)) openDetail(openId);
    }
    return changed.length;
  }

  function schedulePersist(id, status) {
    persistQueue.push({ id, status });
    if (persistDelay) clearTimeout(persistDelay);
    persistDelay = setTimeout(() => {
      persistDelay = 0;
      if (typeof requestIdleCallback === "function") {
        persistIdle = requestIdleCallback(() => {
          persistIdle = 0;
          flushPersist();
        }, { timeout: 400 });
      } else {
        flushPersist();
      }
    }, 50);
  }

  function installStatusFlush() {
    const store = window.StatusStore;
    if (!store || store.__fastFlush || typeof store.applyToCards !== "function") return;
    const orig = store.applyToCards;
    store.applyToCards = function (cards) {
      flushPersist();
      return orig.call(store, cards);
    };
    store.__fastFlush = true;
  }

  function setCardStatus(id, status) {
    const card = cardById.get(id) || App.cards.find((c) => c.id === id);
    if (!card || !window.StatusStore) return;
    if (status !== "known" && status !== "learning") return;
    const now = Date.now();
    if (now - (statusTapAt.get(id) || 0) < 350) return;
    const previous = card.status === "known" ? "known" : "learning";
    if (previous === status) return;
    statusTapAt.set(id, now);

    card.status = status;
    syncStatusKeyword(card);
    bumpCounts(previous, status);
    syncRow(card);
    renderStats();
    schedulePersist(id, status);

    if (els.detail && !els.detail.hidden) openDetail(id);
  }


  function isCjkChar(ch) {
    if (!ch) return false;
    const code = ch.codePointAt(0);
    return (
      (code >= 0x4e00 && code <= 0x9fff) ||
      (code >= 0x3400 && code <= 0x4dbf) ||
      (code >= 0xf900 && code <= 0xfaff)
    );
  }

  function getCharacter(ch) {
    if (!ch || !App.characters) return null;
    return App.characters[ch] || null;
  }

    function ensureCharacters() {
    if (App.characters) return Promise.resolve(App.characters);
    if (App.charactersPromise) return App.charactersPromise;
    App.charactersPromise = fetch(CHARACTERS_URL)
      .then((res) => {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      })
      .then((data) => {
        App.characters =
          data && data.characters && typeof data.characters === "object"
            ? data.characters
            : {};
        return App.characters;
      })
      .catch((err) => {
        console.warn("character data failed to load:", err);
        App.characters = App.characters || {};
        return App.characters;
      });
    return App.charactersPromise;
  }

  function ensureCharacterMemory() {
    if (App.characterMemory && App.componentLexicon) {
      return Promise.resolve(App.characterMemory);
    }
    if (App.characterMemoryPromise) return App.characterMemoryPromise;
    App.characterMemoryPromise = Promise.all([
      fetch(CHARACTER_MEMORY_URL).then((res) => {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      }),
      fetch(COMPONENT_LEXICON_URL).then((res) => {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      }),
    ])
      .then(([memory, lexicon]) => {
        App.characterMemory =
          memory && memory.characters && typeof memory.characters === "object"
            ? memory.characters
            : memory && typeof memory === "object"
              ? memory
              : {};
        App.componentLexicon = lexicon && typeof lexicon === "object" ? lexicon : {};
        return App.characterMemory;
      })
      .catch((err) => {
        console.warn("character memory failed to load:", err);
        App.characterMemory = App.characterMemory || {};
        App.componentLexicon = App.componentLexicon || {};
        return App.characterMemory;
      });
    return App.characterMemoryPromise;
  }

  function ensureCharacterSheetData() {
    return Promise.all([ensureCharacters(), ensureCharacterMemory()])
      .then(() => App.characters)
      .catch((err) => {
        console.warn("character sheet data failed to load:", err);
        App.characters = App.characters || {};
        App.characterMemory = App.characterMemory || {};
        App.componentLexicon = App.componentLexicon || {};
        return App.characters;
      });
  }

  function lowerPinyin(value) {
    const text = String(value || "").trim();
    if (!text) return "";
    return text.replace(/(^|[\s/])([A-Za-z])/g, (all, lead, letter) => lead + letter.toLowerCase());
  }

  function cleanGlossText(value) {
    let text = String(value || "").trim();
    if (!text) return "";
    text = text.replace(/\(\s*;/g, "; ").replace(/\(;/g, "; ");
    text = text.replace(/\s+/g, " ").replace(/\s+,/g, ",").trim();
    text = text.replace(/[;,\s]+$/g, "").replace(/,\s*a$/i, "").trim();
    const parts = text
      .split(";")
      .map((part) => part.replace(/^\(+|\)+$/g, "").trim())
      .filter(Boolean);
    if (!parts.length) return text;
    const surname = [];
    const ordinary = [];
    parts.forEach((part) => {
      if (/^surname\b/i.test(part)) surname.push(part);
      else ordinary.push(part);
    });
    if (ordinary.length) return ordinary.concat(surname).join("; ");
    return parts.join("; ");
  }

  function displayMeaning(ch, entry, memory) {
    const stored = cleanGlossText(entry && entry.meaning);
    const authored = memory && memory.displayMeaning ? cleanGlossText(memory.displayMeaning) : "";
    if (authored) {
      if (/^surname\b/i.test(authored) && stored && !/^surname\b/i.test(stored)) {
        return stored;
      }
      return authored;
    }
    return stored;
  }

  function lexiconEntry(glyph) {
    const lex = App.componentLexicon || {};
    return lex[glyph] || null;
  }

  function splitFactPoints(text) {
    const clean = String(text || "").replace(/\s+/g, " ").trim();
    if (!clean) return [];
    return clean
      .split(/(?<=[.!?])\s+/)
      .map((part) => part.trim())
      .filter(Boolean)
      .slice(0, 4);
  }

  function getCharacterMemory(ch) {
    if (!ch || !App.characterMemory) return null;
    return App.characterMemory[ch] || null;
  }

  function withoutIds(value) {
    return String(value ?? "").replace(/[\u2FF0-\u2FFF]/g, "");
  }

  function formulaGlyphsFromParts(ch, parts) {
    const glyphs = [];
    (Array.isArray(parts) ? parts : []).forEach((part) => {
      const glyph = withoutIds(part && part.char).trim();
      if (!glyph || glyph === ch) return;
      glyphs.push(glyph);
    });
    return glyphs;
  }

  function formulaGlyphsFromIds(ch, formula) {
    const glyphs = [];
    for (const piece of Array.from(withoutIds(formula).replace(/[？?]/g, ""))) {
      if (!piece.trim() || piece === "+" || piece === "＋") continue;
      glyphs.push(piece);
    }
    const others = glyphs.filter((glyph) => glyph !== ch);
    return others.length ? others : glyphs;
  }

  function readableFormula(ch, comp) {
    const parts = formulaGlyphsFromParts(ch, comp && comp.parts);
    if (parts.length >= 2) return parts.join(" + ");
    const raw = String((comp && comp.formula) || "").trim();
    if (!raw) return parts.length === 1 ? parts[0] : "";
    if (!/[\u2FF0-\u2FFF]/.test(raw)) {
      return withoutIds(raw).replace(/\s+/g, " ").trim();
    }
    const parsed = formulaGlyphsFromIds(ch, raw);
    if (parsed.length >= 2) return parsed.join(" + ");
    if (parsed.length === 1) return parsed[0];
    if (parts.length === 1) return parts[0];
    return "";
  }

  function highlightHtml(text, highlights) {
    let html = escapeHtml(withoutIds(text || ""));
    const terms = Array.isArray(highlights) ? highlights.slice() : [];
    terms.sort((a, b) => String(b).length - String(a).length);
    const used = [];
    terms.forEach((term) => {
      const raw = String(term || "").trim();
      if (!raw || raw.length < 2) return;
      const needle = escapeHtml(raw);
      if (!needle || used.indexOf(needle.toLowerCase()) !== -1) return;
      const escapedNeedle = needle.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      const latin = /^[A-Za-z]+(?:[ '-][A-Za-z]+)*$/.test(raw);
      const re = new RegExp(latin ? `\\b${escapedNeedle}\\b` : escapedNeedle, "gi");
      if (!re.test(html)) return;
      re.lastIndex = 0;
      used.push(needle.toLowerCase());
      html = html.replace(re, (match) => `<mark class="memory-hl">${match}</mark>`);
    });
    return html;
  }

  function pointsHtml(points, highlights) {
    const list = Array.isArray(points) ? points.filter(Boolean) : [];
    if (!list.length) return "";
    return (
      `<ul class="memory-points">` +
      list.map((point) => `<li>${highlightHtml(point, highlights)}</li>`).join("") +
      `</ul>`
    );
  }

  function memoryPartsHtml(entry) {
    const comp = (entry && entry.composition) || {};
    const parts = Array.isArray(comp.parts) ? comp.parts : [];
    if (!parts.length) return "";
    return (
      `<ul class="memory-parts">` +
      parts
        .map((part) => {
          const glyph = withoutIds(part.char || "");
          const lex = lexiconEntry(glyph) || {};
          const emoji = withoutIds(lex.emoji || "✳️");
          const gloss = withoutIds(lex.gloss || "");
          const sound = lex.pinyin ? lowerPinyin(withoutIds(lex.pinyin)) : "";
          const phonetic = /phonetic/i.test(part.role || "");
          const note = phonetic && sound ? `${gloss} · ${sound}` : gloss;
          return (
            `<li class="memory-part">` +
            `<span class="memory-part-emoji" aria-hidden="true">${escapeHtml(emoji)}</span>` +
            `<span class="memory-part-char">${escapeHtml(glyph)}</span>` +
            `<span class="memory-part-meta">` +
            `<span class="origin-part-role">${escapeHtml(withoutIds(part.role || ""))}</span>` +
            (note ? `<span class="origin-part-note">${escapeHtml(note)}</span>` : "") +
            `</span></li>`
          );
        })
        .join("") +
      `</ul>`
    );
  }

  function hanziGlyphButtons(hanzi, selected) {
    return Array.from(String(hanzi || ""))
      .map((ch) => {
        if (!isCjkChar(ch)) {
          return `<span class="char-glyph-sep">${escapeHtml(ch)}</span>`;
        }
        const active = ch === selected ? " is-active" : "";
        return (
          `<button type="button" class="char-glyph${active}" data-char="${escapeHtml(ch)}" ` +
          `aria-pressed="${ch === selected ? "true" : "false"}" ` +
          `aria-label="Character ${escapeHtml(ch)}">${escapeHtml(ch)}</button>`
        );
      })
      .join("");
  }

  function firstCjkChar(hanzi) {
    for (const ch of Array.from(String(hanzi || ""))) {
      if (isCjkChar(ch)) return ch;
    }
    return "";
  }


  function characterOriginBodyHtml(ch) {
    const entry = App.characters && App.characters[ch];
    if (!entry) {
      return (
        `<div class="char-origin-empty-wrap">` +
        `<div class="origin-char origin-char-lg">${escapeHtml(ch || "?")}</div>` +
        `<p class="detail-origin-empty">Origin not available yet for ${escapeHtml(ch || "?")}.</p>` +
        `</div>`
      );
    }
    const memory = getCharacterMemory(ch) || {};
    const highlights = memory.highlights || [];
    const comp = entry.composition || {};
    const type = comp.type
      ? `<span class="origin-type">${escapeHtml(withoutIds(comp.type))}</span>`
      : "";
    const meaningEmoji = memory.meaningEmoji
      ? `<span class="memory-meaning-emoji" aria-hidden="true">${escapeHtml(withoutIds(memory.meaningEmoji))}</span>`
      : "";
    const meaning = displayMeaning(ch, entry, memory);
    const mnemonic = memory.mnemonic
      ? `<section class="char-origin-section memory-aid ui-card">` +
        `<p class="memory-aid-kicker"><span>Memory aid</span><span class="memory-aid-label">not etymology</span></p>` +
        `<p class="memory-aid-text">${highlightHtml(memory.mnemonic, highlights)}</p>` +
        `</section>`
      : "";
    const formulaText = readableFormula(ch, comp);
    const formula = formulaText
      ? `<p class="origin-formula">${escapeHtml(formulaText)}</p>`
      : "";
    const originPoints = splitFactPoints(entry.origin);
    const historyPoints = splitFactPoints(entry.history);
    return (
      `<div class="origin-head origin-head-lg">` +
      `<div class="origin-char origin-char-lg" aria-hidden="true">${escapeHtml(withoutIds(entry.char || ch))}</div>` +
      `<div class="origin-head-text">` +
      `<p class="origin-pinyin">${escapeHtml(withoutIds(lowerPinyin(showPinyin(entry.pinyin))))}</p>` +
      `<p class="origin-meaning">${meaningEmoji}${highlightHtml(meaning, highlights)}</p>` +
      (type ? `<p class="origin-type-wrap">${type}</p>` : "") +
      `</div></div>` +
      mnemonic +
      `<section class="char-origin-section">` +
      `<h3>Structure</h3>` +
      formula +
      (memoryPartsHtml(entry) || `<p class="detail-origin-empty">No structure notes for this character.</p>`) +
      `</section>` +
      (originPoints.length
        ? `<section class="char-origin-section"><h3>Origin</h3>${pointsHtml(originPoints, highlights)}</section>`
        : "") +
      (historyPoints.length
        ? `<section class="char-origin-section"><h3>History</h3>${pointsHtml(historyPoints, highlights)}</section>`
        : "")
    );
  }

  function ensureCharOriginOverlay() {
    let overlay = document.getElementById("char-origin-overlay");
    if (overlay) return overlay;
    overlay = document.createElement("div");
    overlay.id = "char-origin-overlay";
    overlay.className = "char-origin-overlay";
    overlay.hidden = true;
    overlay.setAttribute("aria-hidden", "true");
    overlay.innerHTML =
      `<div class="char-origin-sheet ui-card" role="dialog" aria-modal="true" aria-labelledby="char-origin-title">` +
      `<header class="char-origin-header">` +
      `<button type="button" class="char-origin-close" data-close-char-origin aria-label="Close">×</button>` +
      `<h2 id="char-origin-title" class="char-origin-title">Character origin</h2>` +
      `</header>` +
      `<div id="char-origin-body" class="char-origin-body"></div>` +
      `<footer class="char-origin-footer">` +
      `<button type="button" class="btn btn-secondary btn-block ui-btn ui-btn-ghost" data-close-char-origin>Close</button>` +
      `</footer>` +
      `</div>`;
    document.body.appendChild(overlay);
    return overlay;
  }

  function closeCharacterOrigin() {
    const overlay = document.getElementById("char-origin-overlay");
    if (!overlay) return;
    overlay.hidden = true;
    overlay.classList.remove("is-open");
    overlay.setAttribute("aria-hidden", "true");
    document.body.classList.remove("char-origin-open");
  }

  function openCharacterOrigin(ch) {
    const overlay = ensureCharOriginOverlay();
    wireCharOriginOverlay();
    const body = document.getElementById("char-origin-body");
    const title = document.getElementById("char-origin-title");
    if (body) body.innerHTML = characterOriginBodyHtml(ch || "");
    if (title) title.textContent = ch ? `Character ${ch}` : "Character origin";
    ensureCharacterSheetData()
      .then(() => {
        if (!overlay.classList.contains("is-open")) return;
        const current = document.getElementById("char-origin-title");
        if (!current || current.textContent !== `Character ${ch}`) return;
        const liveBody = document.getElementById("char-origin-body");
        if (liveBody) liveBody.innerHTML = characterOriginBodyHtml(ch || "");
      })
      .catch((err) => {
        console.warn("character sheet stayed open after a load failure:", err);
      });
    if (overlay.parentElement !== document.body) {
      document.body.appendChild(overlay);
    }
    overlay.hidden = false;
    overlay.classList.add("is-open");
    overlay.setAttribute("aria-hidden", "false");
    document.body.classList.add("char-origin-open");
    const closeBtn = overlay.querySelector("[data-close-char-origin]");
    if (closeBtn) closeBtn.focus();
  }

  function wireCharOriginOverlay() {
    const overlay = ensureCharOriginOverlay();
    if (overlay.dataset.wired === "1") return;
    overlay.dataset.wired = "1";

    const onClose = (e) => {
      if (e) {
        e.preventDefault();
        e.stopPropagation();
      }
      closeCharacterOrigin();
    };

    // Capture phase so study/detail handlers cannot swallow the close click
    overlay.addEventListener(
      "click",
      (e) => {
        if (e.target === overlay || e.target.closest("[data-close-char-origin]")) {
          onClose(e);
        }
      },
      true
    );

    overlay.querySelectorAll("[data-close-char-origin]").forEach((btn) => {
      btn.addEventListener("click", onClose);
    });

    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      if (!overlay.classList.contains("is-open") && overlay.hidden) return;
      onClose(e);
    });
  }


  function originPanelHtml(ch) {
    const entry = App.characters && App.characters[ch];
    if (!entry) {
      return (
        `<div class="detail-section detail-origin" id="detail-origin">` +
        `<h3>Character origin</h3>` +
        `<p class="detail-origin-empty">Origin not available yet for ${escapeHtml(ch || "?")}.</p>` +
        `</div>`
      );
    }
    const memory = getCharacterMemory(ch) || {};
    const highlights = memory.highlights || [];
    const type = entry.composition && entry.composition.type
      ? `<span class="origin-type">${escapeHtml(withoutIds(entry.composition.type))}</span>`
      : "";
    const meaningEmoji = memory.meaningEmoji
      ? `<span class="memory-meaning-emoji" aria-hidden="true">${escapeHtml(withoutIds(memory.meaningEmoji))}</span>`
      : "";
    const meaning = displayMeaning(ch, entry, memory);
    const originPoints = splitFactPoints(entry.origin);
    const historyPoints = splitFactPoints(entry.history);
    return (
      `<div class="detail-section detail-origin" id="detail-origin">` +
      `<h3>Character origin</h3>` +
      `<div class="origin-head">` +
      `<div class="origin-char" aria-hidden="true">${escapeHtml(withoutIds(entry.char || ch))}</div>` +
      `<div class="origin-head-text">` +
      `<p class="origin-pinyin">${escapeHtml(withoutIds(lowerPinyin(showPinyin(entry.pinyin))))}</p>` +
      `<p class="origin-meaning">${meaningEmoji}${highlightHtml(meaning, highlights)}</p>` +
      (type ? `<p class="origin-type-wrap">${type}</p>` : "") +
      `</div></div>` +
      (memory.mnemonic
        ? `<div class="origin-block memory-aid-inline">` +
          `<p class="memory-aid-kicker"><span>Memory aid</span><span class="memory-aid-label">not etymology</span></p>` +
          `<p>${highlightHtml(memory.mnemonic, highlights)}</p></div>`
        : "") +
      `<div class="origin-block"><h4>Structure</h4>` +
      memoryPartsHtml(entry) +
      `</div>` +
      (originPoints.length
        ? `<div class="origin-block"><h4>Origin</h4>${pointsHtml(originPoints, highlights)}</div>`
        : "") +
      (historyPoints.length
        ? `<div class="origin-block"><h4>History</h4>${pointsHtml(historyPoints, highlights)}</div>`
        : "") +
      `</div>`
    );
  }

  function wireOriginSelection() {
    const root = els.detailBody;
    if (!root) return;
    root.querySelectorAll(".char-glyph").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const ch = btn.getAttribute("data-char") || "";
        const panel = document.getElementById("detail-origin");
        if (panel) panel.outerHTML = originPanelHtml(ch);
        root.querySelectorAll(".char-glyph").forEach((b) => {
          const active = b.getAttribute("data-char") === ch;
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-pressed", active ? "true" : "false");
        });
        wireOriginExpandButtons();
        openCharacterOrigin(ch);
      });
    });
    wireOriginExpandButtons();
  }

  function wireOriginExpandButtons() {
    const root = els.detailBody;
    if (!root) return;
    root.querySelectorAll("[data-open-char-origin]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        openCharacterOrigin(btn.getAttribute("data-char") || "");
      });
    });
  }


  function shownDetailEnglish(card) {
    if (window.Cards && typeof window.Cards.shownExampleEn === "function") {
      return window.Cards.shownExampleEn(card);
    }
    return (card && card.exampleEn) || "";
  }

  function openDetail(id) {
    const card = App.cards.find((c) => c.id === id);
    if (!card || !els.detail || !els.detailBody) return;

    const selected = firstCjkChar(card.hanzi);
    const kws = Array.isArray(card.keywords) ? card.keywords : [];
    const kwHtml = kws
      .map(
        (k) =>
          `<button type="button" class="chip chip-keyword ui-chip" data-kw="${escapeHtml(k)}">${escapeHtml(k)}</button>`
      )
      .join("");

    const detailEnglish = shownDetailEnglish(card);
    const exampleBlock =
      card.example || detailEnglish || card.examplePinyin
        ? `<div class="detail-section">
            <h3>Example</h3>
            ${card.example ? `<p class="detail-example">${escapeHtml(card.example)}</p>` : ""}
            ${card.examplePinyin ? `<p class="detail-example-pinyin">${escapeHtml(showPinyin(card.examplePinyin))}</p>` : ""}
            ${detailEnglish ? `<p class="detail-example-en">${escapeHtml(detailEnglish)}</p>` : ""}
          </div>`
        : "";

    const detailsBlock = card.detailsHtml
      ? `<div class="detail-section">
          <h3>Notes</h3>
          <div class="detail-details">${card.detailsHtml}</div>
        </div>`
      : "";

    const isKnown = card.status === "known";
    const statusAction = isKnown
      ? `<button type="button" class="btn btn-secondary btn-block ui-btn ui-btn-ghost" id="detail-status-btn" data-next="learning">Mark as learning</button>`
      : `<button type="button" class="btn btn-primary btn-block ui-btn" id="detail-status-btn" data-next="known">Mark as known</button>`;

    const audioLabel = card.audio ? "Play audio" : "Play pronunciation";
    const glyphHtml = hanziGlyphButtons(card.hanzi, selected);

    const paint = () => {
      els.detailBody.innerHTML = `
      <h2 id="detail-hanzi" class="detail-hanzi detail-hanzi-glyphs" aria-label="${escapeHtml(card.hanzi)}">${glyphHtml}</h2>
      <p class="detail-pinyin">${escapeHtml(showPinyin(card.pinyin))}</p>
      <div class="detail-meta">
        <span class="badge badge-${escapeHtml(card.status)}">${escapeHtml(card.status)}</span>
        <span class="detail-pos">${escapeHtml(card.pos || "")}</span>
        <button type="button" class="btn-audio" id="detail-audio" aria-label="${audioLabel}" title="${audioLabel}">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M11 5L6 9H3v6h3l5 4V5z"/><path d="M15.5 8.5a5 5 0 010 7"/><path d="M18 6a8 8 0 010 12"/></svg>
          <span>Listen</span>
        </button>
      </div>
      <p class="detail-gloss">${escapeHtml(card.gloss)}</p>
      <div class="detail-status-actions">${statusAction}</div>
      ${originPanelHtml(selected)}
      ${exampleBlock}
      <div class="detail-section">
        <h3>Keywords</h3>
        <div class="detail-keywords">${kwHtml || "<span class='detail-pos'>None</span>"}</div>
      </div>
      ${detailsBlock}
    `;

      els.detailBody.querySelectorAll("[data-kw]").forEach((btn) => {
        btn.addEventListener("click", () => {
          closeDetail();
          setKeywordFilter(btn.getAttribute("data-kw") || "");
          showTab("library");
        });
      });

      const audioBtn = document.getElementById("detail-audio");
      audioBtn?.addEventListener("click", (e) => {
        e.stopPropagation();
        if (window.VocabAudio) window.VocabAudio.play(card);
      });

      const statusBtn = document.getElementById("detail-status-btn");
      statusBtn?.addEventListener("click", (e) => {
        e.stopPropagation();
        const next = statusBtn.getAttribute("data-next") || "known";
        setCardStatus(card.id, next);
      });

      wireOriginSelection();
    };

    paint();
    ensureCharacterSheetData()
      .then(() => {
        // Refresh origin panel once data arrives (detail may still be open)
        if (!els.detail || els.detail.hidden) return;
        const still = App.cards.find((c) => c.id === id);
        if (!still) return;
        const activeBtn = els.detailBody.querySelector(".char-glyph.is-active");
        const ch = (activeBtn && activeBtn.getAttribute("data-char")) || firstCjkChar(still.hanzi);
        const panel = document.getElementById("detail-origin");
        if (panel) panel.outerHTML = originPanelHtml(ch);
        wireOriginSelection();
      })
      .catch((err) => {
        console.warn("character detail stayed open after a load failure:", err);
      });

    els.detail.hidden = false;
    els.detail.setAttribute("aria-hidden", "false");
    document.body.classList.add("detail-open");
    document.body.style.overflow = isWideLayout() ? "" : "hidden";

    if (location.hash !== `#word/${id}`) {
      history.replaceState(null, "", `#word/${id}`);
    }
  }

  function closeDetail() {
    closeCharacterOrigin();
    if (!els.detail) return;
    els.detail.hidden = true;
    els.detail.setAttribute("aria-hidden", "true");
    document.body.classList.remove("detail-open");
    document.body.style.overflow = "";
    if (location.hash.startsWith("#word/")) {
      history.replaceState(null, "", "#library");
    }
  }

  function showTab(name) {
    const tab = canonicalTab(name);
    if (tab !== "practice" && window.Cards && typeof window.Cards.exitPracticeFocus === "function") {
      window.Cards.exitPracticeFocus();
    }
    // Re-query in case els were stale
    const viewLibrary = els.viewLibrary || document.getElementById("view-library");
    const viewStudy = els.viewStudy || document.getElementById("view-study");
    const viewProgress = els.viewProgress || document.getElementById("view-progress");
    els.viewLibrary = viewLibrary;
    els.viewStudy = viewStudy;
    els.viewProgress = viewProgress;

    if (viewLibrary) {
      viewLibrary.hidden = tab !== "library";
      viewLibrary.style.display = tab === "library" ? "" : "none";
    }
    if (viewStudy) {
      viewStudy.hidden = tab !== "practice";
      viewStudy.style.display = tab === "practice" ? "" : "none";
    }
    if (viewProgress) {
      viewProgress.hidden = tab !== "progress";
      viewProgress.style.display = tab === "progress" ? "" : "none";
      if (tab === "progress") {
        viewProgress.removeAttribute("hidden");
        viewProgress.style.display = "block";
      }
    }

    document.querySelectorAll(".tab-bar .tab").forEach((t) => {
      const on = canonicalTab(t.dataset.tab) === tab;
      t.classList.toggle("is-active", on);
      if (on) t.setAttribute("aria-current", "page");
      else t.removeAttribute("aria-current");
    });

    if (tab === "library") renderList();

    if (tab === "practice") enhanceStudyDashboard();

    if (tab === "progress") {
      requestAnimationFrame(() => {
        if (window.Progress && typeof window.Progress.render === "function") {
          window.Progress.render();
        }
      });
    }

    const desired = "#" + tab;
    if (!location.hash.startsWith("#word/") && location.hash !== desired) {
      history.replaceState(null, "", desired);
    }
  }

  function parseHash() {
    const hash = (location.hash || "#practice").replace(/^#/, "");
    if (hash.startsWith("word/")) {
      showTab("library");
      const id = decodeURIComponent(hash.slice(5));
      if (App.cards.length) openDetail(id);
      return;
    }
    if (hash === "library") {
      closeDetail();
      showTab("library");
      return;
    }
    if (hash === "progress") {
      closeDetail();
      showTab("progress");
      return;
    }
    closeDetail();
    showTab("practice");
  }

  function wireEvents() {
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "hidden") flushPersist();
    });
    window.addEventListener("pagehide", flushPersist);

    let searchTimer = null;
    els.search?.addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        App.filters.search = els.search.value;
        applyFilters();
      }, 120);
    });

    els.statusFilters?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-status]");
      if (!btn) return;
      App.filters.status = btn.dataset.status || "all";
      els.statusFilters.querySelectorAll(".chip-status").forEach((c) => {
        c.classList.toggle("is-active", c === btn);
      });
      applyFilters();
    });

    els.posFilter?.addEventListener("change", () => {
      App.filters.pos = els.posFilter.value;
      applyFilters();
    });

    els.filtersToggle?.addEventListener("click", () => {
      if (isWideLayout()) return;
      const open = els.filtersToggle.getAttribute("aria-expanded") !== "true";
      setFiltersOpen(open);
    });

    els.detail?.addEventListener("click", (e) => {
      if (e.target.closest("[data-close-detail]")) closeDetail();
    });

    let resizeTimer = null;
    window.addEventListener("resize", () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(syncLayoutMode, 100);
    });
    window.addEventListener("orientationchange", () => setTimeout(syncLayoutMode, 150));

    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      const originOverlay = document.getElementById("char-origin-overlay");
      if (
        originOverlay &&
        (!originOverlay.hidden || originOverlay.classList.contains("is-open"))
      ) {
        closeCharacterOrigin();
        e.preventDefault();
        return;
      }
      if (els.detail && !els.detail.hidden) {
        closeDetail();
      }
    });

    els.tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const name = tab.dataset.tab || "practice";
        closeDetail();
        showTab(name);
        history.replaceState(null, "", "#" + canonicalTab(name));
      });
    });

    window.addEventListener("hashchange", parseHash);
  }

  function initStudyModules() {
    try {
      if (window.Cards && typeof window.Cards.init === "function") {
        window.Cards.init();
      }
    } catch (err) {
      console.warn("Cards.init failed (study module may load later):", err);
    }
    try {
      if (window.Progress && typeof window.Progress.init === "function") {
        window.Progress.init();
      }
      const progressView = document.getElementById("view-progress");
      if (
        progressView &&
        !progressView.hidden &&
        window.Progress &&
        typeof window.Progress.render === "function"
      ) {
        window.Progress.render();
      }
    } catch (err) {
      console.warn("Progress.init failed:", err);
    }
  }

  async function loadVocab() {
    setLoading(true);
    setError("");
    const startBtn = document.getElementById("study-start");
    if (startBtn) startBtn.disabled = true;
    try {
      const [res, enrichRes] = await Promise.all([
        fetch(VOCAB_URL, { cache: "no-cache" }),
        fetch(ENRICH_URL, { cache: "no-cache" }).catch(() => null),
      ]);
      if (!res.ok) throw new Error(`Failed to load vocab (${res.status})`);
      const data = await res.json();
      App.enrich = { cards: {} };
      if (enrichRes && enrichRes.ok) {
        try {
          const enrichData = await enrichRes.json();
          if (enrichData && typeof enrichData === "object") App.enrich = enrichData;
        } catch (enrichErr) {
          console.warn("enrich.json failed to parse:", enrichErr);
        }
      }
      App.cards = Array.isArray(data.cards) ? data.cards : [];
      indexCards();
      installStatusFlush();
      if (window.StatusStore) {
        window.StatusStore.applyToCards(App.cards);
      }
      App.keywords = Array.isArray(data.keywords)
        ? data.keywords
        : [...new Set(App.cards.flatMap((c) => c.keywords || []))].sort();
      App.posList = Array.isArray(data.posList)
        ? data.posList
        : [...new Set(App.cards.map((c) => c.pos).filter(Boolean))].sort();
      if (window.StatusStore) {
        App.counts = window.StatusStore.counts(App.cards);
      } else {
        App.counts = {
          total: App.cards.length,
          learning: App.cards.filter((c) => c.status === "learning").length,
          known: App.cards.filter((c) => c.status === "known").length,
        };
      }

      renderPosOptions();
      renderKeywordChips();
      applyFilters();
      parseHash();
    } catch (err) {
      console.error(err);
      setError(
        err.message ||
          "Could not load vocabulary. Run the rebuild script to generate data/vocab.json."
      );
      if (els.list) {
        els.list.innerHTML = `<p class="list-error">Vocabulary data missing or unreadable.</p>`;
      }
      if (els.stats) els.stats.textContent = "0 words";
    } finally {
      setLoading(false);
    }
    afterLibraryPaint();
  }

  function afterLibraryPaint() {
    let started = false;
    const start = () => {
      if (started) return;
      started = true;
      try {
        enhanceStudyDashboard();
      } catch (err) {
        console.warn(err);
      }
      initStudyModules();
      const startBtn = document.getElementById("study-start");
      if (startBtn) startBtn.disabled = false;
      document.dispatchEvent(new CustomEvent("ml-library-ready"));
    };
    if (typeof requestAnimationFrame === "function" && document.visibilityState !== "hidden") {
      requestAnimationFrame(() => requestAnimationFrame(start));
    }
    setTimeout(start, document.visibilityState === "hidden" ? 0 : 1000);
  }

  // Public helpers for other modules
  App.setKeywordFilter = setKeywordFilter;
  App.setPosFilter = setPosFilter;
  App.filterByTopic = filterByTopic;
  App.filterByPos = filterByPos;
  App.setCardStatus = setCardStatus;
  App.flushPersist = flushPersist;
  App.applyRemoteProgress = applyRemoteProgress;
  App.recomputeCounts = recomputeCounts;
  App.openDetail = openDetail;
  App.showTab = showTab;
  App.applyFilters = applyFilters;
  App.ensureCharacters = ensureCharacters;
  App.ensureCharacterMemory = ensureCharacterMemory;
  App.ensureCharacterSheetData = ensureCharacterSheetData;
  App.getCharacter = getCharacter;
  App.openCharacterOrigin = openCharacterOrigin;
  App.closeCharacterOrigin = closeCharacterOrigin;

  wireEvents();
  syncLayoutMode();
  parseHash();
  loadVocab();
})();
