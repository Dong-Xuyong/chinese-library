/**
 * Flashcard study UI. Depends on window.SRS and App.cards.
 *
 * Expected DOM IDs (created if missing under #view-study when possible):
 *   #view-study, #study-filters, #study-start, #study-session,
 *   #flashcard, #flashcard-front, #flashcard-back, #study-actions,
 *   #btn-mark-known, #fullscreen-btn, #study-progress,
 *   #study-empty, #btn-reveal
 *
 * App.cards items: { id, hanzi, pinyin, pos, gloss, example, exampleEn, keywords, status }
 */
(function (global) {
  'use strict';

  var EXTRA_ROUND = 10;

  var session = {
    active: false,
    starting: false,
    locked: false,
    queue: [],
    index: 0,
    flipped: false,
    filter: {},
    totalDueAtStart: 0,
    revealAfter: 0,
    mode: 'goal',
    extraTarget: EXTRA_ROUND,
    reviewsAtStart: 0,
    widen: false,
    waiting: false,
    topicLeft: 0,
    celebrate: false,
  };

  var els = {};
  var bound = false;
  var blockStartClicksUntil = 0;

  var TONE_MARKS = {
    a: "\u0101\u00e1\u01ce\u00e0",
    e: "\u0113\u00e9\u011b\u00e8",
    i: "\u012b\u00ed\u01d0\u00ec",
    o: "\u014d\u00f3\u01d2\u00f2",
    u: "\u016b\u00fa\u01d4\u00f9",
    "\u00fc": "\u01d6\u01d8\u01da\u01dc",
  };

  function syllableTone(raw) {
    var original = String(raw || "").trim();
    if (!original) return "";
    var lower = original.toLowerCase().replace(/u:/g, "\u00fc").replace(/v/g, "\u00fc");
    if (!/^[a-z\u00fc]+[1-5]$/.test(lower)) return original;
    var tone = Number(lower.slice(-1));
    var syl = lower.slice(0, -1);
    if (!syl) return original;
    var upper = original[0] !== original[0].toLowerCase();
    if (tone === 5) {
      syl = spellUmlaut(syl);
      return upper ? syl.charAt(0).toUpperCase() + syl.slice(1) : syl;
    }
    var idx = -1;
    if (syl.indexOf("a") >= 0) idx = syl.indexOf("a");
    else if (syl.indexOf("e") >= 0) idx = syl.indexOf("e");
    else if (syl.indexOf("ou") >= 0) idx = syl.indexOf("o");
    else {
      for (var i = syl.length - 1; i >= 0; i--) {
        if ("aeiou\u00fc".indexOf(syl.charAt(i)) >= 0) {
          idx = i;
          break;
        }
      }
    }
    var vowel = idx >= 0 ? syl.charAt(idx) : "";
    var marks = TONE_MARKS[vowel];
    if (!marks || tone < 1 || tone > 4) {
      syl = spellUmlaut(syl);
      return upper ? syl.charAt(0).toUpperCase() + syl.slice(1) : syl;
    }
    var marked = syl.slice(0, idx) + marks.charAt(tone - 1) + syl.slice(idx + 1);
    marked = spellUmlaut(marked);
    return upper ? marked.charAt(0).toUpperCase() + marked.slice(1) : marked;
  }

  function spellUmlaut(syl) {
    if (syl.indexOf("\u00fc") < 0 && syl.indexOf("\u01d6") < 0 && syl.indexOf("\u01d8") < 0 && syl.indexOf("\u01da") < 0 && syl.indexOf("\u01dc") < 0) {
      return syl;
    }
    var head = syl.charAt(0);
    if (head === "j" || head === "q" || head === "x" || head === "y" || head === "J" || head === "Q" || head === "X" || head === "Y") {
      return syl
        .replace(/\u00fc/g, "u")
        .replace(/\u01d6/g, "\u016b")
        .replace(/\u01d8/g, "\u00fa")
        .replace(/\u01da/g, "\u01d4")
        .replace(/\u01dc/g, "\u00f9");
    }
    return syl;
  }

  function formatPinyin(value) {
    return String(value == null ? "" : value)
      .split(/(\s+)/)
      .map(function (part) {
        return /\s/.test(part) ? part : syllableTone(part);
      })
      .join("");
  }

  var TONE_MARK = {};
  function addToneMarks(chars, tone) {
    for (var i = 0; i < chars.length; i++) TONE_MARK[chars.charAt(i)] = tone;
  }
  addToneMarks("āēīōūǖĀĒĪŌŪǕ", 1);
  addToneMarks("áéíóúǘÁÉÍÓÚǗ", 2);
  addToneMarks("ǎěǐǒǔǚǍĚǏǑǓǙ", 3);
  addToneMarks("àèìòùǜÀÈÌÒÙǛ", 4);

  function baseLetter(ch) {
    var text = String(ch || "");
    if ("üǖǘǚǜÜǕǗǙǛ".indexOf(text) >= 0) return "ü";
    var folded = text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    return folded || text.toLowerCase();
  }

  function matchInitial(plain) {
    var two = plain.slice(0, 2);
    if (two === "zh" || two === "ch" || two === "sh") return two;
    var one = plain.charAt(0);
    if ("bpmfdtnlgkhjqxrzcsyw".indexOf(one) >= 0) return one;
    return "";
  }

  function hasVowel(plain) {
    return /[aeiouü]/.test(plain);
  }

  function splitSyllables(token) {
    var chars = Array.from(String(token || ""));
    if (!chars.length) return [];
    var plain = chars.map(baseLetter).join("");
    if (!hasVowel(plain)) return [String(token)];
    var parts = [];
    var i = 0;
    while (i < chars.length) {
      var start = i;
      i += matchInitial(plain.slice(i)).length;
      while (i < chars.length) {
        if (hasVowel(plain.slice(start, i))) {
          var atNg = plain.charAt(i) === "g" && plain.charAt(i - 1) === "n";
          var splitAt = atNg ? i + 1 : i;
          var rest = plain.slice(splitAt);
          if (rest && matchInitial(rest) && hasVowel(rest)) {
            i = splitAt;
            break;
          }
        }
        i += 1;
      }
      if (i <= start) i = start + 1;
      parts.push(chars.slice(start, i).join(""));
    }
    return parts;
  }

  function toneOfMarked(syllable) {
    var chars = Array.from(String(syllable || ""));
    var vowel = false;
    for (var i = 0; i < chars.length; i++) {
      if (TONE_MARK[chars[i]]) return TONE_MARK[chars[i]];
      if ("aeiouü".indexOf(baseLetter(chars[i])) >= 0) vowel = true;
    }
    return vowel ? 0 : null;
  }

  function toneOf(value) {
    var text = String(value == null ? "" : value).trim();
    if (!text) return null;
    var lower = text.toLowerCase().replace(/u:/g, "ü").replace(/v/g, "ü");
    if (/^[a-zü]+[1-5]$/.test(lower)) {
      var n = Number(lower.slice(-1));
      return n === 5 ? 0 : n;
    }
    var formatted = formatPinyin(text);
    var token = (formatted.split(/\s+/)[0] || "")
      .replace(/^[^A-Za-z\u00C0-\u024F]+/, "")
      .replace(/[^A-Za-z\u00C0-\u024F]+$/, "");
    var syl = splitSyllables(token)[0] || token;
    return toneOfMarked(syl);
  }

  function toneHtml(value) {
    var formatted = formatPinyin(value);
    return formatted.split(/(\s+)/).map(function (part) {
      if (!part) return "";
      if (/^\s+$/.test(part)) return escapeHtml(part);
      var match = /^([^A-Za-z\u00C0-\u024F]*)([\s\S]*?)([^A-Za-z\u00C0-\u024F]*)$/.exec(part);
      if (!match || !match[2]) return escapeHtml(part);
      var body = splitSyllables(match[2]).map(function (syl) {
        var tone = toneOfMarked(syl);
        if (tone == null) return escapeHtml(syl);
        return '<span class="tone tone-' + tone + '">' + escapeHtml(syl) + "</span>";
      }).join("");
      return escapeHtml(match[1]) + body + escapeHtml(match[3]);
    }).join("");
  }

  function foldPinyin(value) {
    var text = formatPinyin(value).replace(/u:/gi, "\u00fc").replace(/v/gi, "\u00fc");
    return text
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/\u00fc/g, "u");
  }

  function queryTokens(value) {
    return foldPinyin(value).split(/[^a-z0-9]+/).filter(Boolean);
  }

  // Free-text search. "learning"/"known" are status, not vocabulary, so a
  // query like nǐ must not match every card still being learned.
  function matchesQuery(query, card) {
    var q = foldPinyin(query).trim();
    if (!q) return true;
    card = card || {};
    var hanzi = String(card.hanzi || "");
    var raw = String(query || "").trim().toLowerCase();
    if (raw && hanzi.toLowerCase().indexOf(raw) >= 0) return true;

    var pinyin = foldPinyin(card.pinyin);
    var gloss = foldPinyin(card.gloss);
    if (q.indexOf(" ") >= 0) {
      return pinyin.indexOf(q) >= 0 || gloss.indexOf(q) >= 0;
    }

    var syllables = queryTokens(card.pinyin);
    for (var i = 0; i < syllables.length; i++) {
      if (syllables[i].indexOf(q) === 0) return true;
    }

    var parts = [card.gloss, card.pos];
    var kws = Array.isArray(card.keywords) ? card.keywords : [];
    for (var k = 0; k < kws.length; k++) {
      if (kws[k] !== "learning" && kws[k] !== "known") parts.push(kws[k]);
    }
    var letters = /^[a-z0-9]+$/.test(q);
    for (var p = 0; p < parts.length; p++) {
      var bits = queryTokens(parts[p]);
      for (var b = 0; b < bits.length; b++) {
        if (letters) {
          if (bits[b].indexOf(q) === 0) return true;
        } else if (bits[b].indexOf(q) >= 0) {
          return true;
        }
      }
    }
    return false;
  }

  global.Pinyin = {
    format: formatPinyin,
    fold: foldPinyin,
    matches: matchesQuery,
    toneOf: toneOf,
    toneHtml: toneHtml,
  };

  function $(id) {
    return document.getElementById(id);
  }

  function ensureEl(id, tag, parent, className) {
    var node = $(id);
    if (node) return node;
    if (!parent) return null;
    node = document.createElement(tag || 'div');
    node.id = id;
    if (className) node.className = className;
    parent.appendChild(node);
    return node;
  }

  function resolveElements() {
    var view = $('view-study') || document.querySelector('[data-view="study"]');
    els.view = view;
    els.idle = $('study-idle');

    els.filters = $('study-filters') || ensureEl('study-filters', 'div', view, 'study-filters');
    els.start = $('study-start') || ensureEl('study-start', 'button', view, 'study-start');
    if (els.start && !els.start.textContent.trim()) els.start.textContent = 'Start study';

    els.session = $('study-session') || ensureEl('study-session', 'div', view, 'study-session');
    els.progress = $('study-progress') || ensureEl('study-progress', 'div', els.session, 'study-progress');
    els.progressFill = $('study-progress-fill');
    els.empty = $('study-empty') || ensureEl('study-empty', 'div', els.idle || view, 'study-empty');
    if (els.empty && !els.empty.textContent.trim()) {
      els.empty.textContent = 'No due cards in this topic. Widen the filter — the desk will fill again.';
    }

    els.flashcard = $('flashcard') || ensureEl('flashcard', 'div', els.session, 'flashcard');
    if (els.flashcard) {
      els.flashcard.setAttribute('role', 'button');
      els.flashcard.setAttribute('tabindex', '0');
      if (!els.flashcard.getAttribute('aria-label')) {
        els.flashcard.setAttribute('aria-label', 'Flashcard — tap to flip');
      }
    }
    els.front = $('flashcard-front') || ensureEl('flashcard-front', 'div', els.flashcard, 'flashcard-front');
    els.back = $('flashcard-back') || ensureEl('flashcard-back', 'div', els.flashcard, 'flashcard-back');

    els.actions = $('study-actions') || ensureEl('study-actions', 'div', els.session, 'study-actions');
    els.reveal = $('btn-reveal') || ensureEl('btn-reveal', 'button', els.session, 'btn-reveal');
    if (els.reveal && !els.reveal.textContent.trim()) els.reveal.textContent = 'Reveal answer';

    // Good is not a button. A right swipe or an arrow key calls rate('good').
    var leftoverGood = $('btn-good');
    if (leftoverGood) leftoverGood.remove();
    els.markKnown = $('btn-mark-known') || (els.actions && els.actions.querySelector('[data-mark-known]'));

    els.widen = $('study-widen');
    els.widenText = $('study-widen-text');
    els.widenYes = $('study-widen-yes');
    els.widenNo = $('study-widen-no');

    els.exitFocus = $('practice-focus-exit');
    els.fullscreen = $('fullscreen-btn');
    if (!els.fullscreen) {
      var tools = document.querySelector('#view-study .study-tools');
      var view = els.view || $('view-study');
      if (!tools && view) {
        tools = document.createElement('div');
        tools.className = 'study-tools';
        view.insertBefore(tools, view.firstChild);
      }
      if (tools) {
        els.fullscreen = document.createElement('button');
        els.fullscreen.type = 'button';
        els.fullscreen.id = 'fullscreen-btn';
        els.fullscreen.className = 'study-fullscreen-btn';
        els.fullscreen.setAttribute('aria-pressed', 'false');
        els.fullscreen.setAttribute('aria-label', 'Full screen');
        els.fullscreen.textContent = 'Full screen';
        tools.appendChild(els.fullscreen);
      }
    }
  }

  function getAppCards() {
    var app = global.App;
    if (!app || !Array.isArray(app.cards)) return [];
    return app.cards;
  }

  function collectKeywords(cards) {
    var set = {};
    var fromApp = global.App && Array.isArray(global.App.keywords) ? global.App.keywords : null;
    if (fromApp) {
      for (var i = 0; i < fromApp.length; i++) set[fromApp[i]] = true;
    }
    for (var c = 0; c < cards.length; c++) {
      var kws = cards[c].keywords;
      if (!kws) continue;
      if (typeof kws === 'string') kws = kws.split(/[,;|/]/).map(function (s) { return s.trim(); });
      if (!Array.isArray(kws)) continue;
      for (var k = 0; k < kws.length; k++) {
        if (kws[k]) set[kws[k]] = true;
      }
    }
    return Object.keys(set).sort();
  }

  var THEME_KEYWORDS = [
    'common-3500',
    'food', 'emotion', 'work', 'relationship', 'internet', 'travel',
    'body', 'time', 'daily-life', 'idiom',
  ];

  function studyKeywordOptions(cards) {
    var available = {};
    var all = collectKeywords(cards);
    for (var i = 0; i < all.length; i++) available[all[i]] = true;
    var out = [];
    for (var t = 0; t < THEME_KEYWORDS.length; t++) {
      if (available[THEME_KEYWORDS[t]]) out.push(THEME_KEYWORDS[t]);
    }
    return out;
  }

  function populateFilters() {
    if (!els.filters) return;
    var cards = getAppCards();
    var keywords = studyKeywordOptions(cards);

    var kwSelect = $('study-keyword') || $('study-filter-keyword');

    if (!kwSelect) {
      els.filters.innerHTML = '';
      var kwLabel = document.createElement('label');
      kwLabel.className = 'select-field';
      kwLabel.innerHTML = '<span class="field-label">Topic</span>';
      kwSelect = document.createElement('select');
      kwSelect.id = 'study-keyword';
      kwLabel.appendChild(kwSelect);
      els.filters.appendChild(kwLabel);
    }

    var prevKw = kwSelect.value;

    kwSelect.innerHTML = '';
    var kwAll = document.createElement('option');
    kwAll.value = '';
    kwAll.textContent = 'All topics';
    kwSelect.appendChild(kwAll);
    for (var k = 0; k < keywords.length; k++) {
      var ko = document.createElement('option');
      ko.value = keywords[k];
      ko.textContent = keywords[k];
      kwSelect.appendChild(ko);
    }
    if (prevKw) kwSelect.value = prevKw;

    els.keywordSelect = kwSelect;
  }

  function cardMatchesFilter(card, filter) {
    if (!card) return false;
    // Known words stay in the library/progress views, not in study sessions.
    if (card.status === 'known') return false;
    if (filter.keyword) {
      var kws = card.keywords;
      if (!kws) return false;
      if (typeof kws === 'string') {
        kws = kws.split(/[,;|/]/).map(function (s) { return s.trim(); });
      }
      if (!Array.isArray(kws) || kws.indexOf(filter.keyword) === -1) return false;
    }
    return true;
  }

  function shuffle(arr) {
    var a = arr.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i];
      a[i] = a[j];
      a[j] = t;
    }
    return a;
  }

  function goalSize() {
    return global.Daily && global.Daily.GOAL ? global.Daily.GOAL : 20;
  }

  function reviewsNeeded() {
    var reviewed = dailyReviewed();
    if (session.mode === 'extra') {
      var startAt = typeof session.reviewsAtStart === 'number' ? session.reviewsAtStart : 0;
      var done = reviewed - startAt;
      if (done < 0) done = 0;
      var target = session.extraTarget || EXTRA_ROUND;
      return done >= target ? 0 : target - done;
    }
    var room = goalSize() - reviewed;
    return room > 0 ? room : 0;
  }

  function queuedIdSet() {
    var set = {};
    var q = session.queue || [];
    for (var i = 0; i < q.length; i++) {
      if (q[i] && q[i].id) set[q[i].id] = true;
    }
    return set;
  }

  function duePool(filter, skip) {
    var cards = getAppCards().filter(function (c) {
      if (!cardMatchesFilter(c, filter || {})) return false;
      if (skip && c.id && skip[c.id]) return false;
      return true;
    });
    if (!global.SRS || typeof global.SRS.dueCards !== 'function') return cards;
    var ids = [];
    for (var i = 0; i < cards.length; i++) ids.push(cards[i].id);
    var dueIds = global.SRS.dueCards(ids);
    var dueSet = {};
    for (var d = 0; d < dueIds.length; d++) dueSet[dueIds[d]] = true;
    var out = [];
    for (var c = 0; c < cards.length; c++) {
      if (dueSet[cards[c].id]) out.push(cards[c]);
    }
    return out;
  }

  function activeFilter() {
    if (session.widen) return {};
    return session.filter || {};
  }

  function slotsOpen() {
    var have = (session.queue ? session.queue.length : 0) - (session.index || 0);
    if (have < 0) have = 0;
    var need = reviewsNeeded();
    return need > have ? need - have : 0;
  }

  function takeCards(filter, limit) {
    var queue = shuffle(duePool(filter || {}, {}));
    if (limit != null && limit >= 0 && queue.length > limit) queue = queue.slice(0, limit);
    return queue;
  }

  function appendPool(filter, limit) {
    if (!limit || limit < 0) return 0;
    var more = shuffle(duePool(filter || {}, queuedIdSet()));
    if (more.length > limit) more = more.slice(0, limit);
    if (!more.length) return 0;
    session.queue = (session.queue || []).concat(more);
    return more.length;
  }

  function topicLeftCount() {
    var filter = session.filter || {};
    if (!filter.keyword) return 0;
    var ahead = 0;
    var q = session.queue || [];
    var index = session.index || 0;
    for (var i = index; i < q.length; i++) {
      if (q[i] && cardMatchesFilter(q[i], filter)) ahead += 1;
    }
    return ahead + duePool(filter, queuedIdSet()).length;
  }

  // Queue length follows counted reviews. A Good grade (swipe or arrow),
  // Mark as known, and a swipe each add one. A restored queue can still
  // be shorter than today's goal.
  function ensureReviewSupply() {
    var missing = slotsOpen();
    var added = 0;
    if (missing > 0) added = appendPool(activeFilter(), missing);
    missing = slotsOpen();
    var filter = session.filter || {};
    var elsewhere = 0;
    if (missing > 0 && filter.keyword && !session.widen) {
      elsewhere = duePool({}, queuedIdSet()).length;
    }
    return {
      added: added,
      short: missing > 0,
      canWiden: elsewhere > 0,
      leftInTopic: filter.keyword ? topicLeftCount() : 0,
    };
  }

  function widenMessage(keyword, left) {
    var n = typeof left === 'number' && left > 0 ? left : 0;
    return "Only " + n + " cards left in '" + keyword + "', continue with all topics?";
  }

  function topUpSession() {
    if (!session.queue) session.queue = [];
    return ensureReviewSupply().added;
  }

  function continueAfterAdvance() {
    if (!session.queue) session.queue = [];
    if (reviewsNeeded() <= 0) return 'goal';
    if (session.index < session.queue.length) return 'card';
    var result = ensureReviewSupply();
    session.topicLeft = result.leftInTopic;
    if (session.index < session.queue.length) return 'card';
    if (result.canWiden) return 'widen';
    return 'short';
  }

  function currentCard() {
    if (!session.active || session.index >= session.queue.length) return null;
    return session.queue[session.index];
  }

  function setVisible(node, visible) {
    if (!node) return;
    node.hidden = !visible;
    node.style.display = visible ? '' : 'none';
  }

  function showRatingButtons(show) {
    // The grade bar is gone. Mark as known is parked here until it moves into the card.
    setVisible(els.actions, false);
    if (els.markKnown) els.markKnown.disabled = !show;
  }

  function dailyReviewed() {
    if (!global.Daily || typeof global.Daily.reviewedToday !== 'function') return 0;
    return global.Daily.reviewedToday();
  }

  function updateProgress() {
    var reviewed = dailyReviewed();
    var goal = goalSize();
    if (!session.active) {
      if (els.progress) els.progress.textContent = '';
      if (els.progressFill) els.progressFill.style.width = '0%';
      return;
    }
    if (global.Daily && typeof global.Daily.paint === 'function') global.Daily.paint();
    if (session.mode === 'extra') {
      var startAt = typeof session.reviewsAtStart === 'number' ? session.reviewsAtStart : 0;
      var done = reviewed - startAt;
      if (done < 0) done = 0;
      var target = session.extraTarget || EXTRA_ROUND;
      if (done > target) done = target;
      var extraPct = target ? Math.round((done / target) * 100) : 0;
      if (els.progressFill) els.progressFill.style.width = extraPct + '%';
      if (els.progress) els.progress.textContent = 'Extra ' + done + '/' + target;
      var extraBar = typeof document !== 'undefined'
        ? document.querySelector('#study-session .study-progress-bar')
        : null;
      if (extraBar) {
        extraBar.setAttribute('aria-valuemax', String(target));
        extraBar.setAttribute('aria-valuenow', String(done));
        extraBar.setAttribute('aria-valuetext', done + ' of ' + target + ' extra');
      }
      return;
    }
    var shown = reviewed > goal ? goal : reviewed;
    if (shown < 0) shown = 0;
    var pct = goal ? Math.round((shown / goal) * 100) : 0;
    if (els.progressFill) els.progressFill.style.width = pct + '%';
    if (els.progress) els.progress.textContent = shown + '/' + goal;
  }


  function ensureCharactersLoaded(thenFn) {
    if (global.App && typeof global.App.ensureCharacters === 'function') {
      global.App.ensureCharacters().then(function () {
        if (typeof thenFn === 'function') thenFn();
      });
      return;
    }
    if (typeof thenFn === 'function') thenFn();
  }

  function wireOriginToggles(root) {
    if (!root) return;
    root.querySelectorAll('[data-origin-toggle]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        var ch = btn.getAttribute('data-char') || '';
        ensureCharactersLoaded(function () {
          if (global.App && typeof global.App.openCharacterOrigin === 'function') {
            global.App.openCharacterOrigin(ch);
          }
        });
      });
    });
  }


  function renderCard() {
    if (session.active && !session.waiting && !currentCard() && reviewsNeeded() > 0) {
      var step = continueAfterAdvance();
      if (step === 'widen') {
        showWidenPrompt(session.topicLeft);
        return;
      }
      if (step === 'goal') {
        finishGoal();
        return;
      }
      if (step === 'short') {
        finishShort(session.topicLeft);
        return;
      }
    }
    var card = currentCard();
    if (!card) {
      setVisible(els.flashcard, false);
      setVisible(els.reveal, false);
      showRatingButtons(false);
      setVisible(els.empty, true);
      if (els.empty) els.empty.textContent = 'No due cards in this topic. Widen the filter — the desk will fill again.';
      updateProgress();
      return;
    }
    setVisible(els.widen, false);

    setVisible(els.empty, false);
    setVisible(els.flashcard, true);
    setVisible(els.reveal, !session.flipped);

    parkMarkKnown();

    if (els.front) {
      els.front.innerHTML = frontHtml(card, !!session.flipped);
      setVisible(els.front, true);
      wireAudioButtons(els.front, card);
    }

    if (els.back) {
      if (session.flipped) {
        els.back.innerHTML = answerHtml(card);
        setVisible(els.back, true);
        wireAudioButtons(els.back, card);
        wireOriginToggles(els.back);
      } else {
        els.back.innerHTML = '';
        setVisible(els.back, false);
      }
    }

    if (els.flashcard) {
      els.flashcard.classList.toggle('is-flipped', !!session.flipped);
    }

    showRatingButtons(!!session.flipped);
    syncMarkKnown(card);
    updateProgress();
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  var POS_EMOJI = {
    noun: "🏷️",
    "proper noun": "🏷️",
    "noun phrase": "🏷️",
    verb: "🏃",
    "verb phrase": "🏃",
    "modal verb": "🏃",
    "auxiliary verb": "🏃",
    adjective: "🎨",
    superlative: "🎨",
    adverb: "✨",
    "time adverb": "✨",
    "adverbial phrase": "✨",
    pronoun: "🔗",
    "possessive pronoun": "🔗",
    particle: "🔗",
    "possessive particle": "🔗",
    "measure word": "📏",
    classifier: "📏",
    measure: "📏",
    numeral: "🔢",
    conjunction: "🔀",
    preposition: "📍",
    interjection: "💬",
    idiom: "📜",
    phrase: "💬",
    expression: "💬",
    slang: "💬",
    onomatopoeia: "💥",
    prefix: "🧩",
  };

  function posBadge(pos) {
    var text = String(pos || "").trim().toLowerCase();
    if (!text) return null;
    if (POS_EMOJI[text]) return { emoji: POS_EMOJI[text], label: text };
    var parts = text.split(/[\/,+]/);
    for (var i = 0; i < parts.length; i++) {
      var bit = parts[i].trim();
      if (POS_EMOJI[bit]) return { emoji: POS_EMOJI[bit], label: text };
    }
    return null;
  }

  function enrichFor(card, index) {
    var table = index;
    if (!table) {
      var enrich = global.App && global.App.enrich;
      table = enrich && enrich.cards ? enrich.cards : enrich;
    }
    if (!card || !table || typeof table !== "object") return null;
    if (card.id && table[card.id]) return table[card.id];
    return null;
  }

  function plainText(value) {
    var text = String(value || "");
    text = text.replace(/<details\b[^>]*>[\s\S]*?<\/details>/gi, " ");
    text = text.replace(/<details\b[\s\S]*$/i, " ");
    text = text.replace(/<[^>]+>/g, " ");
    text = text.replace(/&lt;/gi, " ").replace(/&gt;/gi, " ").replace(/&amp;/gi, "&");
    text = text.replace(/[<>]/g, " ");
    text = text.replace(/\s+/g, " ").trim();
    text = text.replace(/\ba (adjective|adverb|idiom|interjection)\b/gi, "an $1");
    return text;
  }

  function glossIsBad(value) {
    var raw = String(value || "");
    var text = plainText(raw);
    if (!text) return true;
    if (/[<>]|details/i.test(raw)) return true;
    if (/^(surname|short name for|variant of|old variant|see |used in)\b/i.test(text)) return true;
    if (/;;|dynasty|earlobe|to wade|cheat on/i.test(text)) return true;
    if (/[A-Za-z][\u4e00-\u9fff]|[\u4e00-\u9fff][A-Za-z]/.test(raw)) return true;
    return false;
  }

  function cardExtras(card, entry) {
    var extra = entry === undefined ? enrichFor(card) : entry;
    extra = extra || {};
    var cardGloss = plainText(card && card.gloss);
    var definition = plainText(extra.definition);
    var gloss = cardGloss;
    if (!gloss || (definition && (extra.preferDefinition || glossIsBad(card && card.gloss)))) {
      gloss = definition || cardGloss;
    }
    var example = plainText((card && card.example) || extra.example);
    var examplePinyin = plainText((card && card.examplePinyin) || extra.examplePinyin);
    var exampleEn = shownExampleEn(card, extra.exampleEn);
    if (example.indexOf("我在学") >= 0) {
      example = "";
      examplePinyin = "";
      exampleEn = "";
    }
    var words = [];
    var rawWords = Array.isArray(extra.words) ? extra.words : [];
    for (var i = 0; i < rawWords.length && words.length < 3; i++) {
      var word = rawWords[i] || {};
      if (!word.hanzi) continue;
      words.push({
        hanzi: plainText(word.hanzi),
        pinyin: plainText(word.pinyin),
        gloss: plainText(word.gloss),
      });
    }
    var chars = [];
    var rawChars = Array.isArray(extra.chars) ? extra.chars : [];
    for (var c = 0; c < rawChars.length; c++) {
      var row = rawChars[c] || {};
      if (!row.char) continue;
      chars.push({
        char: plainText(row.char),
        radical: plainText(row.radical),
        components: plainText(row.components),
        source: row.source,
      });
    }
    return {
      pos: String((card && card.pos) || extra.pos || "").trim(),
      gloss: gloss,
      example: example,
      examplePinyin: examplePinyin,
      exampleEn: exampleEn,
      examples: examplesFor(card),
      usage: plainText(extra.usage),
      words: words,
      chars: chars,
    };
  }

  function examplesFor(card) {
    var table = global.App && global.App.examples;
    var rows = table && table.cards && card && card.id ? table.cards[card.id] : null;
    if (!Array.isArray(rows) || !rows.length) return [];
    var out = [];
    for (var i = 0; i < rows.length && out.length < 3; i++) {
      var row = rows[i] || {};
      var zh = plainText(row.zh || row.hanzi);
      var py = plainText(row.pinyin);
      var en = plainText(row.en || row.english);
      if (!zh) continue;
      if (card.hanzi && zh.indexOf(card.hanzi) < 0) continue;
      out.push({ zh: zh, pinyin: py, en: en });
    }
    return out;
  }

  function highlightHanzi(sentence, hanzi) {
    var text = String(sentence || "");
    var target = String(hanzi || "");
    if (!text) return "";
    if (!target) return escapeHtml(text);
    var html = "";
    var i = 0;
    while (i < text.length) {
      if (text.substr(i, target.length) === target) {
        html += '<mark class="flashcard-hit">' + escapeHtml(target) + "</mark>";
        i += target.length;
        continue;
      }
      html += escapeHtml(text.charAt(i));
      i += 1;
    }
    return html;
  }

  function audioButtonHtml(card) {
    var label = "Listen";
    return (
      '<button type="button" class="btn-audio btn-audio-card" data-audio-btn aria-label="' +
      label +
      '" title="' +
      label +
      '">' +
      '<span aria-hidden="true">🔊</span>' +
      '<span>Listen</span></button>'
    );
  }

  function exampleListenHtml(sentence, pinyin) {
    if (!sentence) return "";
    return (
      '<button type="button" class="btn-audio btn-audio-example" data-audio-example data-speak="' +
      escapeHtml(sentence) +
      '" data-pinyin="' +
      escapeHtml(pinyin || "") +
      '" aria-label="Listen to example" title="Listen to example">🔊</button>'
    );
  }

  function wordsHtml(words) {
    if (!words || !words.length) return "";
    var chips = [];
    for (var i = 0; i < words.length && i < 3; i++) {
      var word = words[i] || {};
      if (!word.hanzi) continue;
      chips.push(
        "<li><b>" + escapeHtml(word.hanzi) + "</b> " +
        (word.pinyin ? toneHtml(word.pinyin) + " " : "") +
        '<span class="chip-gloss">' + escapeHtml(word.gloss || "") + "</span></li>"
      );
    }
    if (!chips.length) return "";
    return (
      '<section class="flashcard-block">' +
      '<h3 class="flashcard-label">🔗 Words</h3>' +
      '<ul class="flashcard-chips">' + chips.join("") + "</ul></section>"
    );
  }

  function quotedTranslation(details) {
    var text = String(details || "");
    var match = text.match(/Translation:\s*(["'])([\s\S]*?)\1/i);
    if (!match) return "";
    var en = match[2].replace(/\s+/g, " ").trim();
    var cut = en.indexOf(" This sentence");
    if (cut >= 0) en = en.slice(0, cut).trim().replace(/\.+$/, "");
    return en;
  }

  function shownExampleEn(card, fallback) {
    var example = plainText(card && card.example);
    var stored = plainText(card && card.exampleEn);
    var full = quotedTranslation(card && card.detailsHtml);
    var en = stored;
    if (example && full && stored !== full && (!stored || full.indexOf(stored) === 0)) {
      en = full;
    } else if (!example) {
      en = stored || plainText(fallback);
    }
    if (!en) return "";
    if (example && /[。！？]/.test(example) && en.indexOf(" ") < 0 && en.length <= 8) return "";
    return en;
  }

  function componentsHtml(chars) {
    if (!chars || !chars.length) return "";
    var lines = [];
    for (var i = 0; i < chars.length; i++) {
      var row = chars[i] || {};
      if (!row.char || (!row.radical && !row.components)) continue;
      var piece =
        '<button type="button" class="flashcard-char-link" data-origin-toggle data-char="' +
        escapeHtml(row.char) + '">' + escapeHtml(row.char) + "</button>";
      var meta = [];
      if (row.radical) meta.push("radical " + escapeHtml(row.radical));
      if (row.components) meta.push(escapeHtml(row.components));
      lines.push(
        '<li class="flashcard-components">' + piece +
        '<span class="flashcard-comp-meta">' + meta.join(" · ") + "</span></li>"
      );
    }
    if (!lines.length) return "";
    return (
      '<section class="flashcard-block">' +
      '<h3 class="flashcard-label">🧩 Components</h3>' +
      '<ul class="flashcard-comp-list">' + lines.join("") + "</ul></section>"
    );
  }

  function oneExampleHtml(card, zh, pinyin, en) {
    var line = zh
      ? '<p class="flashcard-example-zh"><span class="flashcard-example-text">' +
        highlightHanzi(zh, card.hanzi) + "</span>" +
        exampleListenHtml(zh, pinyin) + "</p>"
      : "";
    var py = pinyin
      ? '<p class="flashcard-example-py">' + toneHtml(pinyin) + "</p>"
      : "";
    var english = en
      ? '<p class="flashcard-example-en">' + escapeHtml(en) + "</p>"
      : "";
    return '<div class="flashcard-example-item">' + line + py + english + "</div>";
  }

  function exampleHtml(card, extra) {
    var rows = extra.examples || [];
    if (rows.length) {
      var items = [];
      for (var i = 0; i < rows.length; i++) {
        items.push(oneExampleHtml(card, rows[i].zh, rows[i].pinyin, rows[i].en));
      }
      return (
        '<section class="flashcard-block flashcard-example flashcard-examples">' +
        '<h3 class="flashcard-label">📝 Examples</h3>' +
        items.join("") + "</section>"
      );
    }
    if (!extra.example && !extra.exampleEn) return "";
    var body = oneExampleHtml(card, extra.example, extra.examplePinyin, extra.exampleEn);
    if (String(extra.example || "").length > 28) {
      return (
        '<details class="flashcard-block flashcard-fold">' +
        '<summary class="flashcard-label">📝 Example</summary>' +
        body + "</details>"
      );
    }
    return (
      '<section class="flashcard-block flashcard-example">' +
      '<h3 class="flashcard-label">📝 Example</h3>' +
      body + "</section>"
    );
  }

  var TONE_LEGEND_TITLE = "Tone colours: 1 red, 2 orange, 3 green, 4 blue, neutral grey";

  function answerHtml(card, entry) {
    card = card || {};
    var extra = cardExtras(card, entry);
    var badge = posBadge(extra.pos);
    var html = '<div class="flashcard-head">';
    html +=
      '<div class="flashcard-pinyin-row">' +
      '<div class="flashcard-pinyin" title="' + TONE_LEGEND_TITLE + '">' +
      (card.pinyin ? toneHtml(card.pinyin) : "") +
      "</div>" +
      audioButtonHtml(card) +
      '<details class="tone-legend"><summary aria-label="' + TONE_LEGEND_TITLE + '" title="' +
      TONE_LEGEND_TITLE + '">ⓘ</summary>' +
      '<p class="tone-legend-pop"><span class="tone tone-1">ā 1</span> <span class="tone tone-2">á 2</span> <span class="tone tone-3">ǎ 3</span> <span class="tone tone-4">à 4</span> <span class="tone tone-0">a neutral</span></p>' +
      "</details></div>";
    if (badge) {
      html +=
        '<div class="flashcard-pos"><span class="flashcard-pos-badge">' +
        badge.emoji + " " + escapeHtml(badge.label) +
        "</span></div>";
    }
    if (extra.gloss) html += '<div class="flashcard-gloss">' + escapeHtml(extra.gloss) + "</div>";
    html += '<div class="flashcard-known-slot" data-known-slot></div></div>';
    html += '<div class="flashcard-body">';
    if (extra.usage) {
      html +=
        '<section class="flashcard-block flashcard-usage">' +
        '<h3 class="flashcard-label">💡 Usage</h3>' +
        '<p class="flashcard-copy">' + escapeHtml(extra.usage) + "</p></section>";
    }
    html += exampleHtml(card, extra);
    html += wordsHtml(extra.words);
    html += componentsHtml(extra.chars);
    html += '<p class="flashcard-attrib">CC-CEDICT (CC BY-SA) · Make Me a Hanzi (Arphic/LGPL) · Examples: Tatoeba, HSK 3.0 sentences, Zhongdex</p>';
    html += "</div>";
    return html;
  }

  function frontHtml(card, flipped) {
    return (
      '<div class="flashcard-hanzi">' + escapeHtml((card && card.hanzi) || "") + "</div>" +
      (flipped ? "" : audioButtonHtml(card) + '<div class="flashcard-hint">tap to reveal</div>')
    );
  }

  function wireAudioButtons(root, card) {
    if (!root) return;
    var wordButtons = root.querySelectorAll("[data-audio-btn]");
    for (var i = 0; i < wordButtons.length; i++) {
      wordButtons[i].addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        playCardAudio(card);
      });
    }
    var exampleButtons = root.querySelectorAll("[data-audio-example]");
    for (var j = 0; j < exampleButtons.length; j++) {
      exampleButtons[j].addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        var btn = e.currentTarget;
        playCardAudio({
          hanzi: btn.getAttribute("data-speak") || "",
          pinyin: btn.getAttribute("data-pinyin") || "",
          audio: "",
        });
      });
    }
  }

  function parkMarkKnown() {
    if (!els.markKnown || !els.actions) return;
    if (els.markKnown.parentElement !== els.actions) els.actions.appendChild(els.markKnown);
  }

  function playCardAudio(card) {
    try {
      var pending = global.VocabAudio && global.VocabAudio.play(card);
      if (pending && typeof pending.catch === "function") pending.catch(function () {});
    } catch (e) {
      /* playback is optional */
    }
  }

  function finishGoal() {
    var celebrate = !!session.celebrate && session.mode !== 'extra';
    endSession();
    setVisible(els.session, false);
    setVisible(els.idle, true);
    setVisible(els.empty, false);
    if (global.Daily && typeof global.Daily.paint === 'function') global.Daily.paint();
    if (celebrate && global.Daily && typeof global.Daily.showCelebration === 'function') {
      global.Daily.showCelebration();
    }
  }

  function finishShort(topicLeft) {
    var keyword = session.filter && session.filter.keyword;
    var still = reviewsNeeded();
    var widened = !!session.widen;
    var left = typeof topicLeft === 'number' ? topicLeft : (session.topicLeft || 0);
    endSession();
    setVisible(els.session, false);
    setVisible(els.idle, true);
    if (global.Daily && typeof global.Daily.paint === 'function') global.Daily.paint();
    var snap = global.Daily && typeof global.Daily.snapshot === 'function'
      ? global.Daily.snapshot(getAppCards())
      : null;
    if (snap && snap.done) {
      setVisible(els.empty, false);
      return;
    }
    setVisible(els.empty, true);
    if (!els.empty) return;
    if (keyword && !widened) {
      els.empty.textContent =
        "Only " + left + " cards left in '" + keyword + "'. " +
        still + " still to go for today's " + goalSize() + ".";
    } else if (still > 0) {
      els.empty.textContent =
        "Your desk is clear — no cards due. " + still + " still to go for today's " + goalSize() + ".";
    } else {
      els.empty.textContent = 'Your desk is clear — no cards due. Widen filters, or return tomorrow.';
    }
  }

  function showWidenPrompt(left) {
    var keyword = (session.filter && session.filter.keyword) || 'this topic';
    var n = typeof left === 'number' && left > 0 ? left : 0;
    session.topicLeft = n;
    var message = widenMessage(keyword, n);
    session.active = true;
    session.starting = false;
    session.locked = false;
    if (!els.widen) {
      session.waiting = false;
      var ok = typeof global.confirm === 'function' && global.confirm(message);
      if (ok) acceptWiden();
      else finishShort(n);
      return;
    }
    session.waiting = true;
    if (els.widenText) els.widenText.textContent = message;
    setVisible(els.idle, false);
    setVisible(els.empty, false);
    setVisible(els.session, true);
    setVisible(els.flashcard, false);
    setVisible(els.reveal, false);
    showRatingButtons(false);
    setVisible(els.widen, true);
    enterPracticeFocus();
    updateProgress();
  }

  function acceptWiden() {
    session.widen = true;
    session.waiting = false;
    setVisible(els.widen, false);
    ensureReviewSupply();
    if (reviewsNeeded() <= 0) {
      finishGoal();
      return;
    }
    if (session.index < session.queue.length) {
      setVisible(els.idle, false);
      setVisible(els.empty, false);
      setVisible(els.session, true);
      setVisible(els.flashcard, true);
      renderCard();
      playCardAudio(currentCard());
      enterPracticeFocus();
      return;
    }
    finishShort(session.topicLeft);
  }

  function declineWiden() {
    if (!session.waiting) return;
    var left = session.topicLeft || 0;
    session.waiting = false;
    setVisible(els.widen, false);
    finishShort(left);
  }

  function advanceQueue() {
    session.locked = false;
    session.revealAfter = Date.now() + 280;
    session.index += 1;
    session.flipped = false;
    var step = continueAfterAdvance();
    if (step === 'goal') {
      finishGoal();
      return;
    }
    if (step === 'widen') {
      showWidenPrompt(session.topicLeft);
      return;
    }
    if (step === 'short') {
      finishShort(session.topicLeft);
      return;
    }
    renderCard();
  }

  function syncMarkKnown(card) {
    var btn = els.markKnown || $('btn-mark-known');
    if (!btn) return;
    var show = !!(session.flipped && card);
    if (show) {
      var slot = els.back && els.back.querySelector('[data-known-slot]');
      if (slot && btn.parentElement !== slot) slot.appendChild(btn);
      btn.classList.add('is-in-card');
    } else {
      parkMarkKnown();
      btn.classList.remove('is-in-card');
    }
    setVisible(btn, show);
  }

  function countAnswer(rating, t) {
    try {
      if (global.JourneyStore && typeof global.JourneyStore.logStudy === 'function') {
        global.JourneyStore.logStudy(1);
      }
      if (global.Daily && typeof global.Daily.recordReview === 'function') {
        var result = global.Daily.recordReview(rating, t);
        if (result && result.justHit) session.celebrate = true;
      }
    } catch (err) {
      /* still move on so a storage failure cannot grade the same card twice */
    }
  }

  function markCurrentKnown() {
    if (session.locked || !session.flipped || session.waiting) return;
    var card = currentCard();
    if (!card || card.status === 'known') return;
    session.locked = true;
    if (global.App && typeof global.App.setCardStatus === 'function') {
      global.App.setCardStatus(card.id, 'known');
    } else if (global.StatusStore) {
      global.StatusStore.setCardStatus(card, 'known');
    } else {
      card.status = 'known';
    }
    countAnswer('good');
    advanceQueue();
  }

  function readFilterFromDom() {
    var keyword = els.keywordSelect ? els.keywordSelect.value : '';
    return {
      keyword: keyword || undefined,
    };
  }

  function startSession(filter, opts) {
    if (session.active || session.starting || session.waiting) return;
    if (!global.SRS) {
      console.error('Cards: window.SRS is required');
      return;
    }
    opts = opts || {};
    session.starting = true;
    session.mode = opts.extra ? 'extra' : 'goal';
    session.extraTarget = opts.extra ? (opts.extraTarget || EXTRA_ROUND) : EXTRA_ROUND;
    session.reviewsAtStart = typeof opts.reviewsAtStart === 'number' ? opts.reviewsAtStart : dailyReviewed();
    session.widen = !!opts.widen;
    session.waiting = false;
    session.celebrate = false;
    session.revealAfter = 0;
    session.topicLeft = 0;

    filter = filter || readFilterFromDom() || {};
    session.filter = {
      keyword: filter.keyword || undefined,
    };

    var need = reviewsNeeded();
    var queue = need > 0 ? takeCards(session.widen ? {} : session.filter, need) : [];
    session.queue = queue;
    session.index = 0;
    session.flipped = false;
    session.totalDueAtStart = queue.length;
    ensureCharactersLoaded();

    if (need <= 0) {
      session.active = false;
      session.starting = false;
      session.locked = false;
      return;
    }

    if (!queue.length) {
      var supply = ensureReviewSupply();
      session.starting = false;
      if (supply.canWiden) {
        showWidenPrompt(supply.leftInTopic);
        return;
      }
      session.active = false;
      session.locked = false;
      setVisible(els.idle, true);
      setVisible(els.session, false);
      setVisible(els.widen, false);
      var snap = global.Daily && typeof global.Daily.snapshot === 'function'
        ? global.Daily.snapshot(getAppCards())
        : null;
      if (snap && snap.done && global.Daily && typeof global.Daily.paint === 'function') {
        global.Daily.paint();
        setVisible(els.empty, false);
        return;
      }
      setVisible(els.empty, true);
      if (els.empty) {
        els.empty.textContent = session.filter.keyword
          ? 'Your desk is clear — no cards due in this topic. Widen the filter, or return tomorrow.'
          : 'Your desk is clear — no cards due. Widen filters, or return tomorrow.';
      }
      return;
    }

    session.active = true;
    session.starting = false;
    session.locked = false;

    setVisible(els.widen, false);
    setVisible(els.idle, false);
    setVisible(els.empty, false);
    setVisible(els.session, true);
    renderCard();
    playCardAudio(currentCard());
    enterPracticeFocus();
  }

  function startMore() {
    if (session.active || session.starting || session.waiting) return;
    startSession(readFilterFromDom(), { extra: true, extraTarget: EXTRA_ROUND });
  }

  function flip() {
    if (!session.active || session.waiting || !currentCard()) return;
    if (session.flipped) return;
    if (Date.now() < session.revealAfter) return;
    session.flipped = true;
    renderCard();
    playCardAudio(currentCard());
  }

  function rate(rating) {
    if (!session.active || session.waiting || !session.flipped || session.locked) return;
    var card = currentCard();
    if (!card || !global.SRS) return;
    session.locked = true;

    var reviewed;
    try {
      reviewed = global.SRS.review(card.id, rating);
    } catch (err) {
      session.locked = false;
      return;
    }
    countAnswer(rating, reviewed && reviewed.last);
    advanceQueue();
  }

  function endSession() {
    session.active = false;
    session.starting = false;
    session.locked = false;
    session.waiting = false;
    session.widen = false;
    session.mode = 'goal';
    session.celebrate = false;
    session.queue = [];
    session.index = 0;
    session.flipped = false;
    blockStartClicksUntil = Date.now() + 400;
    showRatingButtons(false);
    setVisible(els.reveal, false);
    setVisible(els.widen, false);
    if (els.flashcard) els.flashcard.classList.remove('is-flipped');
    exitPracticeFocus();
  }

  var practiceFocus = false;
  var browserFullscreen = false;

  function fullscreenNode() {
    if (typeof document === 'undefined') return null;
    return document.fullscreenElement || document.webkitFullscreenElement || null;
  }

  function requestPracticeFullscreen() {
    try {
      if (typeof document === 'undefined' || !document.documentElement) return;
      if (fullscreenNode()) return;
      var el = document.documentElement;
      var req = el.requestFullscreen || el.webkitRequestFullscreen;
      if (typeof req !== 'function') return;
      var pending = req.call(el);
      if (pending && typeof pending.catch === 'function') pending.catch(function () {});
    } catch (err) {
      /* iOS and other browsers without the Fullscreen API keep the CSS focus layout */
    }
  }

  function exitPracticeFullscreen() {
    try {
      if (!fullscreenNode()) return;
      var exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (typeof exit !== 'function') return;
      var pending = exit.call(document);
      if (pending && typeof pending.catch === 'function') pending.catch(function () {});
    } catch (err) {
      /* already left fullscreen */
    }
  }

  function overlayOpen() {
    var detail = document.getElementById('card-detail');
    var origin = document.getElementById('char-origin-overlay');
    if (detail && !detail.hidden) return true;
    if (origin && !origin.hidden) return true;
    return false;
  }

  function focusCardIfStudying() {
    if (!session.active || !els.flashcard) return;
    var view = document.getElementById('view-study');
    if (!view || view.hidden) return;
    try {
      els.flashcard.focus({ preventScroll: true });
    } catch (err) {
      try { els.flashcard.focus(); } catch (e) { /* focus is optional */ }
    }
  }

  function resetPracticeScroll() {
    if (typeof document === 'undefined') return;
    var nodes = [
      document.scrollingElement,
      document.documentElement,
      document.body,
      document.getElementById('view-study'),
      document.getElementById('view-root'),
      document.querySelector('.main'),
      document.querySelector('.app'),
    ];
    for (var i = 0; i < nodes.length; i++) {
      if (!nodes[i]) continue;
      nodes[i].scrollTop = 0;
      nodes[i].scrollLeft = 0;
    }
    try { window.scrollTo(0, 0); } catch (err) { /* ignore */ }
  }

  function fullscreenButton() {
    return els.fullscreen || document.getElementById('fullscreen-btn');
  }

  function syncFullscreenButton() {
    var btn = fullscreenButton();
    if (!btn) return;
    var on = !!(practiceFocus || fullscreenNode());
    var label = on ? 'Exit full screen' : 'Full screen';
    btn.textContent = label;
    btn.setAttribute('aria-label', label);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  function placeFullscreenButton(active) {
    var btn = fullscreenButton();
    if (!btn || !document.body) return;
    var tools = document.querySelector('#view-study .study-tools');
    if (active) {
      if (btn.parentElement !== document.body) document.body.appendChild(btn);
      return;
    }
    if (tools && btn.parentElement !== tools) tools.appendChild(btn);
  }

  function togglePracticeFullscreen() {
    if (practiceFocus || fullscreenNode()) exitPracticeFocus();
    else enterPracticeFocus();
  }

  function enterPracticeFocus() {
    if (typeof document === 'undefined' || !document.documentElement) return;
    var already = practiceFocus;
    practiceFocus = true;
    document.documentElement.classList.add('practice-focus');
    placeFullscreenButton(true);
    syncFullscreenButton();
    resetPracticeScroll();
    if (!already) requestPracticeFullscreen();
    // Fullscreen and scroll anchoring can move the view after this turn.
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(function () {
        if (!practiceFocus) return;
        resetPracticeScroll();
        requestAnimationFrame(function () {
          if (practiceFocus) resetPracticeScroll();
        });
      });
    }
  }

  function exitPracticeFocus() {
    if (typeof document === 'undefined' || !document.documentElement) return;
    var was = practiceFocus || document.documentElement.classList.contains('practice-focus');
    practiceFocus = false;
    browserFullscreen = false;
    document.documentElement.classList.remove('practice-focus');
    placeFullscreenButton(false);
    syncFullscreenButton();
    if (!was) return;
    exitPracticeFullscreen();
    focusCardIfStudying();
  }

  function onFullscreenChange() {
    var active = fullscreenNode();
    if (active) {
      browserFullscreen = true;
      if (practiceFocus) resetPracticeScroll();
      syncFullscreenButton();
      return;
    }
    // A rejected requestFullscreen (iOS) must not drop the focus layout.
    if (!browserFullscreen || !practiceFocus) {
      syncFullscreenButton();
      return;
    }
    browserFullscreen = false;
    practiceFocus = false;
    if (document.documentElement) document.documentElement.classList.remove('practice-focus');
    placeFullscreenButton(false);
    syncFullscreenButton();
    focusCardIfStudying();
  }

  function onFocusKey(e) {
    if (!e || e.key !== 'Escape') return;
    if (!practiceFocus) return;
    if (overlayOpen()) return;
    exitPracticeFocus();
  }

  function onKeydown(e) {
    if (!e || e.defaultPrevented) return;
    if (!session.active || session.waiting) return;
    var tag = (e.target && e.target.tagName) || '';
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

    if (e.code === 'Space' || e.key === ' ') {
      e.preventDefault();
      if (!session.flipped) flip();
      return;
    }
    if (!session.flipped) return;
    if (e.key === '1' || e.key === '2' || e.key === '3' || e.key === '4') {
      e.preventDefault();
      rate('good');
    }
  }

  function wireEvents() {
    if (bound) return;
    bound = true;

    if (els.start) {
      els.start.addEventListener('click', function () {
        if (Date.now() < blockStartClicksUntil) return;
        startSession(readFilterFromDom());
      });
    }
    ['study-more', 'study-more-card'].forEach(function (id) {
      var more = $(id);
      if (!more || more.__studyMore) return;
      more.__studyMore = true;
      more.addEventListener('click', function () {
        startMore();
      });
    });
    if (els.widenYes) {
      els.widenYes.addEventListener('click', function () {
        acceptWiden();
      });
    }
    if (els.widenNo) {
      els.widenNo.addEventListener('click', function () {
        declineWiden();
      });
    }
    if (els.reveal) {
      els.reveal.addEventListener('click', function (e) {
        e.stopPropagation();
        flip();
      });
    }
    if (els.flashcard) {
      els.flashcard.addEventListener('click', function (e) {
        if (e.target.closest('[data-audio-btn], [data-audio-example], [data-mark-known], [data-origin-toggle], details, summary, .tone-legend, .flashcard-char-panel, .flashcard-origins')) return;
        if (!session.flipped) flip();
      });
      els.flashcard.addEventListener('keydown', function (e) {
        if (e.target.closest('[data-audio-btn], [data-audio-example], [data-mark-known], details, summary')) return;
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          if (!session.flipped) flip();
        }
      });
    }
    if (els.markKnown) {
      els.markKnown.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        markCurrentKnown();
      });
    }
    if (els.fullscreen) {
      els.fullscreen.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        togglePracticeFullscreen();
      });
    }
    if (els.exitFocus) {
      els.exitFocus.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        exitPracticeFocus();
      });
    }

    document.addEventListener('keydown', onKeydown);
    document.addEventListener('keydown', onFocusKey, true);
    document.addEventListener('fullscreenchange', onFullscreenChange);
    document.addEventListener('webkitfullscreenchange', onFullscreenChange);
  }

  function init() {
    resolveElements();
    populateFilters();
    wireEvents();
    showRatingButtons(false);
    syncMarkKnown(null);
    syncFullscreenButton();
    setVisible(els.empty, false);
    setVisible(els.idle, true);
    setVisible(els.session, false);
  }

  global.Cards = {
    init: init,
    startSession: startSession,
    startMore: startMore,
    flip: flip,
    rate: rate,
    endSession: endSession,
    enterPracticeFocus: enterPracticeFocus,
    exitPracticeFocus: exitPracticeFocus,
    reviewsNeeded: reviewsNeeded,
    takeCards: takeCards,
    topUpSession: topUpSession,
    continueAfterAdvance: continueAfterAdvance,
    widenMessage: widenMessage,
    EXTRA_ROUND: EXTRA_ROUND,
    answerHtml: answerHtml,
    frontHtml: frontHtml,
    enrichFor: enrichFor,
    examplesFor: examplesFor,
    posBadge: posBadge,
    shownExampleEn: shownExampleEn,
  };
  global.Cards.session = session;
  global.Cards.renderCard = renderCard;
})(typeof window !== 'undefined' ? window : globalThis);
