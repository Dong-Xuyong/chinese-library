const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const root = path.join(__dirname, "..");

function storage(seed) {
  const map = new Map(Object.entries(seed || {}));
  return {
    getItem(key) {
      return map.has(key) ? map.get(key) : null;
    },
    setItem(key, value) {
      map.set(key, String(value));
    },
    removeItem(key) {
      map.delete(key);
    },
    clear() {
      map.clear();
    },
  };
}

function loadScripts(files, extra) {
  const ctx = {
    console,
    setTimeout,
    clearTimeout,
    setInterval,
    clearInterval,
    queueMicrotask,
    URL,
    URLSearchParams,
    btoa,
    atob,
    TextEncoder,
    TextDecoder,
    Intl,
    Date,
    Math,
    JSON,
    Object,
    Array,
    String,
    Number,
    Error,
    TypeError,
    Promise,
    Map,
    Set,
    RegExp,
    parseInt,
    parseFloat,
    isNaN,
    isFinite,
    encodeURIComponent,
    decodeURIComponent,
    escape,
    unescape,
    AbortController,
    localStorage: storage(),
    addEventListener() {},
    removeEventListener() {},
    fetch() {
      return Promise.reject(new TypeError("Failed to fetch"));
    },
    confirm() {
      return true;
    },
    prompt() {
      return "";
    },
  };
  Object.assign(ctx, extra || {});
  ctx.window = ctx;
  ctx.globalThis = ctx;
  ctx.self = ctx;
  vm.createContext(ctx);
  for (const file of files) {
    const code = fs.readFileSync(path.join(root, file), "utf8");
    vm.runInContext(code, ctx, { filename: file });
  }
  return ctx;
}

function jsonResponse(status, body) {
  return {
    status,
    ok: status >= 200 && status < 300,
    json() {
      return Promise.resolve(body);
    },
  };
}

function decodePut(body) {
  const parsed = JSON.parse(body);
  const json = Buffer.from(parsed.content, "base64").toString("utf8");
  return { sha: parsed.sha, message: parsed.message, data: JSON.parse(json) };
}

test("pinyin tone marks, umlauts, and neutral digits", () => {
  const ctx = loadScripts(["js/cards.js"]);
  const format = ctx.Pinyin.format;
  const fold = ctx.Pinyin.fold;
  assert.equal(format("ni3"), "nǐ");
  assert.equal(format("hao3"), "hǎo");
  assert.equal(format("Ni3 hao3"), "Nǐ hǎo");
  assert.equal(format("hui4"), "huì");
  assert.equal(format("liu2"), "liú");
  assert.equal(format("shui3"), "shuǐ");
  assert.equal(format("lv4"), "lǜ");
  assert.equal(format("lve4"), "lüè");
  assert.equal(format("nu:3"), "nǚ");
  assert.equal(format("xve2"), "xué");
  assert.equal(format("yv3"), "yǔ");
  assert.equal(format("Er2"), "Ér");
  assert.equal(format("ma5"), "ma");
  assert.equal(format("nǐ"), "nǐ");
  assert.equal(format("12 yuè 13"), "12 yuè 13");
  assert.equal(fold("ni3"), fold("nǐ"));
  assert.equal(fold("nv"), fold("nǚ"));
  assert.equal(fold("nve4"), fold("nüè"));
  assert.equal(fold("envy").includes(fold("envy")), true);

  const card = {
    hanzi: "頂尖",
    pinyin: "Dǐng jiān",
    gloss: "top-notch; pinnacle",
    pos: "adjective",
    keywords: ["adjective", "learning", "notch", "pinnacle", "top"],
  };
  const ni = {
    hanzi: "年",
    pinyin: "nián",
    gloss: "year",
    pos: "noun",
    keywords: ["learning", "year"],
  };
  const nine = { hanzi: "九", pinyin: "jiǔ", gloss: "nine", pos: "numeral", keywords: ["known"] };
  assert.equal(ctx.Pinyin.matches("nǐ", card), false);
  assert.equal(ctx.Pinyin.matches("ni3", card), false);
  assert.equal(ctx.Pinyin.matches("learning", card), false);
  assert.equal(ctx.Pinyin.matches("nǐ", ni), true);
  assert.equal(ctx.Pinyin.matches("ni3", ni), true);
  assert.equal(ctx.Pinyin.matches("nian", ni), true);
  assert.equal(ctx.Pinyin.matches("nine", nine), true);
  assert.equal(ctx.Pinyin.matches("你", { hanzi: "你好", pinyin: "nǐ hǎo", gloss: "hello" }), true);
  assert.equal(ctx.Pinyin.matches("ni hao", { hanzi: "你好", pinyin: "nǐ hǎo", gloss: "hello" }), true);
  assert.equal(ctx.Pinyin.matches("time", { hanzi: "时", pinyin: "shí", gloss: "time", keywords: ["time"] }), true);
});

test("corrupt SRS storage is repaired and later reviews are kept", () => {
  const ctx = loadScripts(["js/srs.js"]);
  ctx.localStorage.setItem("ml-chinese-srs-v1", "{not json");
  const due = ctx.SRS.dueCards(["a", "b"]);
  assert.equal(Array.from(due).join(","), "a,b");
  ctx.SRS.review("a", "good");
  ctx.SRS.review("b", "again");
  const saved = JSON.parse(ctx.localStorage.getItem("ml-chinese-srs-v1"));
  assert.equal(typeof saved.a.due, "number");
  assert.equal(saved.b.lapses, 1);
  ctx.localStorage.setItem("ml-chinese-srs-v1", "[1,2,3]");
  ctx.SRS.review("c", "easy");
  const again = JSON.parse(ctx.localStorage.getItem("ml-chinese-srs-v1"));
  assert.equal(Array.isArray(again), false);
  assert.equal(typeof again.c.interval, "number");
});

test("corrupt status and journey storage do not throw or stay arrays", () => {
  const ctx = loadScripts(["js/status.js", "js/journey.js", "js/daily.js"]);
  ctx.localStorage.setItem("ml-chinese-status-v1", "[1,2,3]");
  ctx.StatusStore.setStatus("card-1", "known");
  const status = JSON.parse(ctx.localStorage.getItem("ml-chinese-status-v1"));
  assert.equal(Array.isArray(status), false);
  assert.equal(status["card-1"], "known");

  ctx.localStorage.setItem("ml-chinese-journey-v1", "null");
  assert.doesNotThrow(() => ctx.JourneyStore.logStudy(1));
  const journey = JSON.parse(ctx.localStorage.getItem("ml-chinese-journey-v1"));
  assert.equal(Array.isArray(journey.events), true);
  assert.equal(journey.events[0].type, "study");

  ctx.localStorage.setItem("ml-chinese-journey-v1", JSON.stringify([1, 2]));
  assert.doesNotThrow(() => ctx.JourneyStore.logStudy(2));
  const healed = ctx.JourneyStore.load();
  assert.equal(Array.isArray(healed.firstKnown), false);

  ctx.localStorage.setItem("ml-chinese-game-v1", "\"bad\"");
  const reviewed = ctx.Daily.recordReview("good", Date.now());
  assert.equal(reviewed.gained, 10);
  assert.equal(typeof JSON.parse(ctx.localStorage.getItem("ml-chinese-game-v1")).xp, "number");
});

test("merge keeps a real SRS card when the other copy is corrupt", () => {
  const ctx = loadScripts(["js/daily.js", "js/backup.js"]);
  const good = { ease: 2.5, interval: 3, repetitions: 2, due: 10, lapses: 0, last: 5 };
  const merged = ctx.ChineseBackup.merge(
    { status: ["nope"], srs: { a: good }, journey: null },
    { status: { b: "known" }, srs: { a: 4, c: { ease: 2, interval: 1, repetitions: 1, due: 9, lapses: 0, last: 9 } }, journey: { snapshots: [], events: [], firstKnown: {} } }
  );
  assert.equal(merged.status.b, "known");
  assert.equal(merged.srs.a, good);
  assert.equal(merged.srs.c.last, 9);
  assert.equal(Array.isArray(merged.status), false);
});

test("gh-sync load and save treat an empty file as nothing saved", async () => {
  const puts = [];
  const ctx = loadScripts(["dong-ui/gh-sync.js"], {
    confirm() {
      return true;
    },
    fetch(url, opts) {
      const method = (opts && opts.method) || "GET";
      if (method === "GET") {
        return Promise.resolve(jsonResponse(200, { sha: "empty-sha", content: "\n", encoding: "base64" }));
      }
      puts.push(decodePut(opts.body));
      return Promise.resolve(jsonResponse(200, { content: { sha: "after" } }));
    },
  });
  ctx.localStorage.setItem("dong-gh-sync", JSON.stringify({ token: "t", repo: "Dong-Xuyong/progress-sync" }));
  let applied = false;
  const loaded = await ctx.GhSync.load("chinese-library", () => {
    applied = true;
  });
  assert.equal(loaded, "Nothing saved on GitHub yet");
  assert.equal(applied, false);

  const saved = await ctx.GhSync.save(
    "chinese-library",
    () => ({ app: "chinese-library", version: 1, status: { a: "known" } }),
    () => {}
  );
  assert.equal(saved, "Saved to GitHub");
  assert.equal(puts.length, 1);
  assert.equal(puts[0].sha, "empty-sha");
  assert.equal(puts[0].data.status.a, "known");
});

test("gh-sync save retries a 409 once and a second click does not double-submit", async () => {
  let puts = 0;
  let gets = 0;
  let confirms = 0;
  let release;
  const gate = new Promise((resolve) => {
    release = resolve;
  });
  const ctx = loadScripts(["dong-ui/gh-sync.js"], {
    confirm() {
      confirms += 1;
      return true;
    },
    fetch(url, opts) {
      const method = (opts && opts.method) || "GET";
      if (method === "GET") {
        gets += 1;
        const sha = gets === 1 ? "sha-old" : "sha-new";
        const content = Buffer.from(JSON.stringify({ app: "chinese-library", status: { remote: "learning" } }), "utf8").toString("base64");
        return Promise.resolve(jsonResponse(200, { sha, content, encoding: "base64" }));
      }
      puts += 1;
      if (puts === 1) return Promise.resolve(jsonResponse(409, { message: "conflict" }));
      const decoded = decodePut(opts.body);
      assert.equal(decoded.sha, "sha-new");
      return gate.then(() => jsonResponse(200, { content: { sha: "sha-written" } }));
    },
  });
  ctx.localStorage.setItem("dong-gh-sync", JSON.stringify({ token: "t", repo: "Dong-Xuyong/progress-sync" }));
  const payload = () => ({ app: "chinese-library", version: 1, status: { local: "known" } });
  const first = ctx.GhSync.save("chinese-library", payload, () => {});
  const second = ctx.GhSync.save("chinese-library", payload, () => {});
  assert.equal(first, second);
  assert.equal(confirms, 2);
  release();
  assert.equal(await first, "Saved to GitHub");
  assert.equal(puts, 2);
  assert.ok(gets >= 2);
});

test("gh-sync offline save and load reject without an unhandled failure", async () => {
  const ctx = loadScripts(["dong-ui/gh-sync.js"], {
    confirm() {
      return true;
    },
    fetch() {
      return Promise.reject(new TypeError("Failed to fetch"));
    },
  });
  ctx.localStorage.setItem("dong-gh-sync", JSON.stringify({ token: "t", repo: "Dong-Xuyong/progress-sync" }));
  await assert.rejects(
    () => ctx.GhSync.load("chinese-library", () => {}),
    (err) => /could not reach github/i.test(err.message)
  );
  await assert.rejects(
    () => ctx.GhSync.save("chinese-library", () => ({ app: "chinese-library" }), () => {}),
    (err) => /could not reach github/i.test(err.message)
  );
});

test("audio survives a missing zh-CN voice and rapid taps", async () => {
  const speaks = [];
  const ctx = loadScripts(["js/audio.js"], {
    speechSynthesis: {
      cancel() {},
      getVoices() {
        return [{ lang: "en-US", name: "English" }];
      },
      speak(utterance) {
        speaks.push({ lang: utterance.lang, text: utterance.text, voice: utterance.voice });
        if (utterance.onerror) utterance.onerror({ error: "language-unavailable" });
      },
    },
    SpeechSynthesisUtterance: function SpeechSynthesisUtterance(text) {
      this.text = text;
      this.lang = "";
      this.rate = 1;
      this.voice = null;
      this.onend = null;
      this.onerror = null;
    },
    Audio: function Audio() {
      this.preload = "";
      this.currentTime = 0;
      this.pause = () => {};
      this.play = () => Promise.reject(Object.assign(new Error("interrupted"), { name: "AbortError" }));
    },
  });

  const card = { hanzi: "你", pinyin: "nǐ", audio: "" };
  const results = await Promise.all([
    ctx.VocabAudio.play(card),
    ctx.VocabAudio.play(card),
    ctx.VocabAudio.play(card),
  ]);
  await new Promise((resolve) => setTimeout(resolve, 70));
  assert.deepEqual(results, [true, true, true]);
  assert.equal(speaks.length, 1);
  assert.equal(speaks[0].lang, "zh-CN");
  assert.equal(speaks[0].voice, null);

  speaks.length = 0;
  const fileCard = { hanzi: "你", pinyin: "nǐ", audio: "./audio/missing.mp3" };
  const fileResults = await Promise.all([
    ctx.VocabAudio.play(fileCard),
    ctx.VocabAudio.play(fileCard),
  ]);
  await new Promise((resolve) => setTimeout(resolve, 70));
  assert.equal(fileResults.every((value) => value === true || value === false), true);
  assert.equal(speaks.length, 1);

  ctx.speechSynthesis.speak = () => {
    throw new Error("speech failed");
  };
  await assert.doesNotReject(() => ctx.VocabAudio.play(card));
  await new Promise((resolve) => setTimeout(resolve, 70));
});

test("backup sync: gh-sync.js is the only 409 retry path; a second 409 shows the conflict status", async () => {
  function run(conflicts) {
    let puts = 0;
    const els = {};
    const document = {
      readyState: "loading",
      visibilityState: "visible",
      addEventListener() {},
      getElementById(id) {
        return els[id] || (els[id] = { textContent: "", title: "", hidden: false, removeAttribute() {}, addEventListener() {} });
      },
    };
    const ctx = loadScripts(["dong-ui/gh-sync.js", "js/daily.js", "js/backup.js"], {
      document,
      Storage: class { setItem() {} },
      fetch(url, opts) {
        const method = (opts && opts.method) || "GET";
        if (method === "GET") {
          return Promise.resolve(jsonResponse(200, { sha: "sha-" + puts, content: Buffer.from(JSON.stringify({ app: "chinese-library", version: 1, status: { r: "known" } })).toString("base64"), encoding: "base64" }));
        }
        puts += 1;
        if (puts <= conflicts) return Promise.resolve(jsonResponse(409, { message: "conflict" }));
        return Promise.resolve(jsonResponse(200, { content: { sha: "done" } }));
      },
    });
    ctx.localStorage.setItem("dong-gh-sync", JSON.stringify({ token: "t", repo: "Dong-Xuyong/progress-sync" }));
    ctx.localStorage.setItem("ml-chinese-status-v1", JSON.stringify({ a: "known" }));
    return ctx.ChineseBackup.pushNow().then(() => ({ puts: () => puts, label: els["sync-label"].textContent }));
  }
  const once = await run(1);
  assert.match(once.label, /^Synced /);
  assert.equal(once.puts(), 2, "one 409 is retried once by gh-sync.js");
  const twice = await run(5);
  assert.equal(twice.puts(), 2, "a second 409 stops: no extra retry from backup.js");
  assert.equal(twice.label, "Sync conflict");
});

function learningCards(count, keyword, prefix) {
  return Array.from({ length: count }, (_, i) => ({
    id: prefix + i,
    hanzi: keyword + i,
    status: "learning",
    keywords: [keyword],
  }));
}

function practiceContext(cards) {
  const ctx = loadScripts(["js/srs.js", "js/status.js", "js/journey.js", "js/daily.js", "js/cards.js"]);
  ctx.App = { cards };
  return ctx;
}

function gradeQueued(ctx) {
  const live = ctx.Cards.session;
  const card = live.queue[live.index];
  ctx.SRS.review(card.id, "good");
  ctx.JourneyStore.logStudy(1);
  ctx.Daily.recordReview("good", Date.now());
  live.index += 1;
  return ctx.Cards.continueAfterAdvance();
}

function markKnownQueued(ctx) {
  const live = ctx.Cards.session;
  live.queue[live.index].status = "known";
  ctx.JourneyStore.logStudy(1);
  ctx.Daily.recordReview("good", Date.now());
  live.index += 1;
  return ctx.Cards.continueAfterAdvance();
}

test("mark as known counts once toward the daily goal", () => {
  const cards = learningCards(40, "internet", "net-");
  const ctx = practiceContext(cards);
  const live = ctx.Cards.session;
  live.active = true;
  live.mode = "goal";
  live.filter = { keyword: "internet" };
  live.index = 0;
  live.queue = ctx.Cards.takeCards({ keyword: "internet" }, 20);
  assert.equal(live.queue.length, 20);

  for (let i = 0; i < 13; i++) assert.equal(gradeQueued(ctx), "card");
  assert.equal(ctx.Daily.reviewedToday(), 13);
  for (let i = 0; i < 3; i++) assert.equal(markKnownQueued(ctx), "card");
  assert.equal(ctx.Daily.reviewedToday(), 16);
  assert.equal(live.index, 16);
  assert.equal(live.queue.length, 20);

  let guard = 0;
  while (ctx.Daily.reviewedToday() < 20) {
    const step = gradeQueued(ctx);
    guard += 1;
    assert.ok(guard < 30);
    if (ctx.Daily.reviewedToday() < 20) assert.equal(step, "card");
    else assert.equal(step, "goal");
  }
  assert.equal(ctx.Daily.reviewedToday(), 20);
  assert.equal(live.queue.length, 20);
});

test("a restored queue clamped short of the goal is topped up", () => {
  const cards = learningCards(40, "internet", "net-");
  const ctx = practiceContext(cards);
  for (let i = 0; i < 13; i++) {
    ctx.JourneyStore.logStudy(1);
    ctx.Daily.recordReview("good", Date.now());
  }
  const live = ctx.Cards.session;
  live.active = true;
  live.mode = "goal";
  live.filter = { keyword: "internet" };
  live.queue = cards.slice(0, 16);
  live.index = 13;
  const room = ctx.Cards.reviewsNeeded();
  assert.equal(room, 7);
  if (live.queue.length - live.index > room) {
    live.queue = live.queue.slice(0, live.index + room);
  }
  assert.equal(live.queue.length - live.index, 3);
  const added = ctx.Cards.topUpSession();
  assert.ok(added >= 4);
  assert.ok(live.queue.length - live.index >= room);

  live.index = live.queue.length;
  assert.equal(ctx.Cards.continueAfterAdvance(), "card");
  assert.ok(live.index < live.queue.length);
});

test("an exhausted topic asks before other topics are used", () => {
  const cards = learningCards(2, "internet", "net-").concat(learningCards(25, "food", "food-"));
  const ctx = practiceContext(cards);
  const live = ctx.Cards.session;
  live.active = true;
  live.mode = "goal";
  live.filter = { keyword: "internet" };
  live.index = 0;
  live.queue = ctx.Cards.takeCards({ keyword: "internet" }, 20);
  assert.equal(live.queue.length, 2);
  assert.equal(gradeQueued(ctx), "card");
  assert.equal(gradeQueued(ctx), "widen");
  assert.equal(ctx.Daily.reviewedToday(), 2);
  assert.equal(
    ctx.Cards.widenMessage("internet", live.topicLeft),
    "Only 0 cards left in 'internet', continue with all topics?"
  );
  assert.equal(
    ctx.Cards.widenMessage("internet", 4),
    "Only 4 cards left in 'internet', continue with all topics?"
  );
  live.widen = true;
  const added = ctx.Cards.topUpSession();
  assert.ok(added >= 18);
  assert.ok(live.queue.length - live.index >= ctx.Cards.reviewsNeeded());

  const alone = practiceContext(learningCards(1, "internet", "solo-"));
  const solo = alone.Cards.session;
  solo.active = true;
  solo.mode = "goal";
  solo.filter = { keyword: "internet" };
  solo.index = 0;
  solo.queue = alone.Cards.takeCards({ keyword: "internet" }, 20);
  assert.equal(gradeQueued(alone), "short");
  assert.equal(alone.Daily.reviewedToday(), 1);
});

test("study more grades add xp and leave the daily ring and streak complete", () => {
  const cards = learningCards(40, "internet", "net-");
  const ctx = practiceContext(cards);
  for (let i = 0; i < 20; i++) {
    ctx.JourneyStore.logStudy(1);
    ctx.Daily.recordReview("good", Date.now());
  }
  const before = ctx.Daily.loadGame();
  assert.ok(before.streak >= 1);
  assert.equal(ctx.Daily.reviewedToday(), 20);
  const idleRing = ctx.Daily.ringDisplay(20);
  assert.equal(idleRing.shown, 20);
  assert.equal(idleRing.goal, 20);
  assert.equal(idleRing.extra, 0);
  assert.equal(idleRing.complete, true);
  assert.equal(idleRing.label, "20/20");

  const live = ctx.Cards.session;
  live.active = true;
  live.mode = "extra";
  live.extraTarget = ctx.Cards.EXTRA_ROUND;
  live.reviewsAtStart = 20;
  live.filter = { keyword: "internet" };
  live.index = 0;
  assert.equal(ctx.Cards.reviewsNeeded(), 10);
  live.queue = ctx.Cards.takeCards({ keyword: "internet" }, ctx.Cards.reviewsNeeded());
  assert.equal(live.queue.length, 10);

  assert.equal(gradeQueued(ctx), "card");
  assert.equal(ctx.Daily.reviewedToday(), 21);
  const after = ctx.Daily.loadGame();
  assert.equal(after.xp, before.xp + 10);
  assert.equal(after.streak, before.streak);
  assert.equal(after.lastGoalDate, before.lastGoalDate);
  const ring = ctx.Daily.ringDisplay(ctx.Daily.reviewedToday());
  assert.equal(ring.shown, 20);
  assert.equal(ring.extra, 1);
  assert.equal(ring.complete, true);
  const snap = ctx.Daily.snapshot(cards);
  assert.equal(snap.done, true);
  assert.equal(snap.doneReason, "goal");
  assert.equal(snap.remaining, 0);

  let guard = 0;
  while (ctx.Cards.reviewsNeeded() > 0) {
    const step = gradeQueued(ctx);
    guard += 1;
    assert.ok(guard < 20);
    if (ctx.Cards.reviewsNeeded() > 0) assert.equal(step, "card");
    else assert.equal(step, "goal");
  }
  assert.equal(ctx.Daily.reviewedToday(), 30);
  assert.equal(ctx.Daily.loadGame().streak, before.streak);
  assert.equal(ctx.Daily.ringDisplay(30).shown, 20);
  assert.equal(ctx.Daily.ringDisplay(30).extra, 10);
  assert.equal(ctx.Daily.loadGame().xp, before.xp + 100);
});

test("pinyin tone colours come from marks or digits", () => {
  const ctx = loadScripts(["js/cards.js"]);
  const tone = ctx.Pinyin.toneOf;
  assert.equal(tone("mā"), 1);
  assert.equal(tone("ma1"), 1);
  assert.equal(tone("qí"), 2);
  assert.equal(tone("qi2"), 2);
  assert.equal(tone("nǐ"), 3);
  assert.equal(tone("ni3"), 3);
  assert.equal(tone("mà"), 4);
  assert.equal(tone("ma4"), 4);
  assert.equal(tone("ma"), 0);
  assert.equal(tone("ma5"), 0);
  assert.equal(tone("lǜ"), 4);
  assert.equal(tone("lv4"), 4);

  const qi = ctx.Pinyin.toneHtml("qí");
  assert.match(qi, /class="tone tone-2"/);
  assert.match(qi, />qí</);
  const hello = ctx.Pinyin.toneHtml("nǐ hǎo");
  assert.match(hello, /tone-3/);
  assert.equal((hello.match(/tone-3/g) || []).length, 2);
  const neutral = ctx.Pinyin.toneHtml("Háizi");
  assert.match(neutral, /tone-2/);
  assert.match(neutral, /tone-0/);
  const numbered = ctx.Pinyin.toneHtml("ma5");
  assert.match(numbered, /class="tone tone-0"/);
  assert.match(numbered, />ma</);
  const both = ctx.Pinyin.toneHtml("zhōngguó");
  assert.match(both, /tone-1/);
  assert.match(both, /tone-2/);
});

test("enrichment lookup prefers the card, then the dictionary subset", () => {
  const ctx = loadScripts(["js/cards.js"]);
  const index = {
    qi: {
      pos: "noun",
      usage: "其 is formal/written, like 他的/它的 in speech.",
      source: "generated",
      words: [{ hanzi: "其实", pinyin: "qí shí", gloss: "actually" }],
      chars: [{ char: "其", radical: "八", components: "甘 + 一" }],
      example: "应该被忽略。",
      exampleEn: "ignored",
    },
  };
  const card = {
    id: "qi",
    hanzi: "其",
    pinyin: "qí",
    pos: "pronoun",
    gloss: "its; their; his; her",
    example: "每个人都有其优点。",
    examplePinyin: "Měi gè rén dōu yǒu qí yōudiǎn.",
    exampleEn: "Everyone has their strengths.",
    status: "learning",
  };
  assert.equal(ctx.Cards.enrichFor(card, index).usage, index.qi.usage);
  assert.equal(ctx.Cards.enrichFor({ id: "missing" }, index), null);
  assert.equal(ctx.Cards.posBadge("pronoun").emoji, "🔗");
  assert.equal(ctx.Cards.posBadge("verb").emoji, "🏃");
  assert.equal(ctx.Cards.posBadge("adjective").emoji, "🎨");
  assert.equal(ctx.Cards.posBadge("noun").emoji, "🏷️");
  assert.equal(ctx.Cards.posBadge(""), null);
  assert.equal(ctx.Cards.posBadge("not-a-pos"), null);

  const html = ctx.Cards.answerHtml(card, index.qi);
  assert.equal((html.match(/data-audio-btn/g) || []).length, 1);
  assert.match(html, />Listen</);
  assert.match(html, /tone-2/);
  assert.match(html, /🔗 pronoun/);
  assert.match(html, /data-known-slot/);
  assert.ok(html.indexOf("data-known-slot") < html.indexOf("flashcard-usage"));
  assert.match(html, /<h3 class="flashcard-label">💡 Usage<\/h3><p class="flashcard-copy">/);
  assert.doesNotMatch(html, /flashcard-label">💡 Usage<\/span>/);
  assert.match(html, /formal\/written/);
  assert.match(html, /<mark class="flashcard-hit">其<\/mark>/);
  assert.match(html, /data-audio-example/);
  assert.match(html, /其实/);
  assert.match(html, /radical 八/);
  assert.match(html, /甘 \+ 一/);
  assert.doesNotMatch(html, /应该被忽略/);
  const front = ctx.Cards.frontHtml(card, true);
  assert.equal((front.match(/data-audio-btn/g) || []).length, 0);
  const hidden = ctx.Cards.answerHtml(
    { id: "x", hanzi: "测", pinyin: "cè", gloss: "to test" },
    { usage: "测 means to test.", source: "generated" }
  );
  assert.doesNotMatch(hidden, /flashcard-pos-badge/);

  const enrich = JSON.parse(fs.readFileSync(path.join(root, "data/enrich.json"), "utf8"));
  const qi = enrich.cards.qi;
  assert.equal(qi.source, "generated");
  assert.match(qi.usage, /formal\/written/);
  assert.ok(qi.words.length >= 2 && qi.words.length <= 3);
  assert.ok(qi.words.some((word) => word.hanzi.includes("其") && word.pinyin && word.gloss));
  assert.equal(qi.chars[0].radical, "八");
  assert.match(enrich.attribution.cedict, /CC-CEDICT/);
  assert.match(enrich.attribution.hanzi, /Make Me a Hanzi/);
});

test("enrichment has no template sentences or leaked markup", () => {
  const enrich = JSON.parse(fs.readFileSync(path.join(root, "data/enrich.json"), "utf8"));
  const blobs = [];
  function walk(value) {
    if (typeof value === "string") blobs.push(value);
    else if (Array.isArray(value)) value.forEach(walk);
    else if (value && typeof value === "object") Object.values(value).forEach(walk);
  }
  walk(enrich);
  const all = blobs.join("\n");
  assert.equal(all.includes("<"), false);
  assert.equal(all.includes("我在学"), false);
  assert.equal(all.includes(" a adjective"), false);

  const ids = Object.keys(enrich.cards);
  let seed = 20261215;
  function rnd() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const sample = [];
  const used = new Set();
  while (sample.length < 20 && used.size < ids.length) {
    const id = ids[Math.floor(rnd() * ids.length)];
    if (used.has(id)) continue;
    used.add(id);
    sample.push(id);
  }
  assert.equal(sample.length, 20);
  for (const id of sample) {
    const card = enrich.cards[id];
    const words = card.words || [];
    assert.ok(words.length <= 3, id);
    for (const word of words) {
      assert.ok(word.hanzi && word.pinyin && word.gloss, id);
      assert.ok(word.gloss.split(/\s+/).length <= 4, word.hanzi + " " + word.gloss);
      assert.equal(word.gloss.includes("<"), false);
    }
    if (card.usage) {
      assert.equal(card.source, "generated");
      assert.doesNotMatch(card.usage, /is an? \w+ meaning/);
      assert.equal(card.usage.includes("我在学"), false);
    }
    if (card.example) {
      assert.equal(card.exampleSource, "generated");
      assert.ok(card.examplePinyin, id);
      assert.ok(card.exampleEn, id);
      assert.equal(card.example.includes("我在学"), false);
    }
  }

  const ctx = loadScripts(["js/cards.js"]);
  const bare = ctx.Cards.answerHtml(
    { id: "bare", hanzi: "测", pinyin: "cè", gloss: "to test", pos: "verb" },
    {}
  );
  assert.doesNotMatch(bare, /💡/);
  assert.doesNotMatch(bare, /📝 Example/);
  assert.doesNotMatch(bare, /🔗 Words/);
  const dirty = ctx.Cards.answerHtml(
    { id: "qian-ru-shi", hanzi: "嵌入式", pinyin: "qiàn rù shì", gloss: "embedded <details> The Chinese phrase" },
    { usage: "嵌入式 is a adjective meaning embedded <details> The Chinese phrase" }
  );
  assert.match(dirty, /flashcard-gloss">embedded</);
  assert.doesNotMatch(dirty, /The Chinese phrase/);
  assert.doesNotMatch(dirty, /a adjective/);
  assert.match(dirty, /an adjective/);
});

function miniDocument() {
  const ids = {};
  function make(tag) {
    const node = {
      tagName: tag,
      className: "",
      textContent: "",
      hidden: false,
      value: "",
      style: { display: "" },
      children: [],
      parentElement: null,
      attributes: {},
      scrollTop: 0,
      scrollLeft: 0,
    };
    let id = "";
    Object.defineProperty(node, "id", {
      get() { return id; },
      set(value) {
        if (id && ids[id] === node) delete ids[id];
        id = String(value || "");
        if (id) ids[id] = node;
      },
    });
    node.classList = {
      toggle(name, on) {
        const parts = node.className.split(/\s+/).filter(Boolean).filter((part) => part !== name);
        const has = node.className.split(/\s+/).includes(name);
        if (on === undefined ? !has : on) parts.push(name);
        node.className = parts.join(" ");
      },
      add(name) { node.classList.toggle(name, true); },
      remove(name) { node.classList.toggle(name, false); },
      contains(name) { return node.className.split(/\s+/).includes(name); },
    };
    node.setAttribute = (key, value) => { node.attributes[key] = String(value); };
    node.getAttribute = (key) => (Object.prototype.hasOwnProperty.call(node.attributes, key) ? node.attributes[key] : null);
    node.removeAttribute = (key) => { delete node.attributes[key]; };
    node.appendChild = (child) => {
      if (child.parentElement) {
        child.parentElement.children = child.parentElement.children.filter((item) => item !== child);
      }
      child.parentElement = node;
      node.children.push(child);
      return child;
    };
    node.insertBefore = (child, ref) => {
      if (child.parentElement) {
        child.parentElement.children = child.parentElement.children.filter((item) => item !== child);
      }
      child.parentElement = node;
      const at = node.children.indexOf(ref);
      if (at < 0) node.children.unshift(child);
      else node.children.splice(at, 0, child);
      return child;
    };
    function walk(sel, found) {
      node.children.forEach((child) => {
        if (matches(child, sel)) found.push(child);
        child.querySelectorAll(sel).forEach((item) => found.push(item));
      });
    }
    node.querySelectorAll = (sel) => {
      const found = [];
      walk(sel, found);
      return found;
    };
    node.querySelector = (sel) => node.querySelectorAll(sel)[0] || null;
    node.addEventListener = () => {};
    node.focus = () => {};
    node.closest = () => null;
    Object.defineProperty(node, "innerHTML", {
      get() { return node._html || ""; },
      set(value) {
        node._html = String(value);
        node.children = [];
        if (String(value).includes("data-known-slot")) {
          const slot = make("div");
          slot.className = "flashcard-known-slot";
          slot.setAttribute("data-known-slot", "");
          node.appendChild(slot);
        }
      },
    });
    return node;
  }
  function matches(node, sel) {
    if (sel === "[data-known-slot]") return node.getAttribute("data-known-slot") !== null;
    if (sel === "[data-mark-known]") return node.getAttribute("data-mark-known") !== null;
    if (sel === "[data-audio-btn]") return node.getAttribute("data-audio-btn") !== null;
    if (sel === "[data-audio-example]") return node.getAttribute("data-audio-example") !== null;
    if (sel === "[data-origin-toggle]") return node.getAttribute("data-origin-toggle") !== null;
    if (sel.charAt(0) === "#") return node.id === sel.slice(1);
    if (sel.charAt(0) === ".") return node.className.split(/\s+/).includes(sel.slice(1));
    return false;
  }
  const doc = {
    scrollingElement: null,
    fullscreenElement: null,
    getElementById(id) { return ids[id] || null; },
    createElement: make,
    querySelector() { return null; },
    querySelectorAll() { return []; },
    addEventListener() {},
    removeEventListener() {},
  };
  doc.documentElement = make("html");
  doc.body = make("body");
  const view = make("div");
  view.id = "view-study";
  const actions = make("div");
  actions.id = "study-actions";
  const button = make("button");
  button.id = "btn-mark-known";
  button.textContent = "Mark as known";
  button.setAttribute("data-mark-known", "");
  actions.appendChild(button);
  view.appendChild(actions);
  doc.body.appendChild(view);
  return doc;
}

test("answer cards show Mark as known, component lines, and the full example English", () => {
  const vocab = JSON.parse(fs.readFileSync(path.join(root, "data/vocab.json"), "utf8"));
  const enrich = JSON.parse(fs.readFileSync(path.join(root, "data/enrich.json"), "utf8"));
  const cards = Array.isArray(vocab.cards) ? vocab.cards : vocab;
  const ctx = loadScripts(["js/cards.js"]);
  const tuo = cards.find((card) => card.id === "tuo-bu-liao-shen");
  assert.equal(tuo.status, "known");
  assert.equal(tuo.exampleEn, "I");
  const tuoHtml = ctx.Cards.answerHtml(tuo, enrich.cards["tuo-bu-liao-shen"]);
  assert.match(tuoHtml, /I've been too busy with work lately, unable to get away/);
  assert.doesNotMatch(tuoHtml, /flashcard-example-en">I</);
  assert.match(tuoHtml, /data-char="脱">脱<\/button><span class="flashcard-comp-meta">radical /);
  assert.match(tuoHtml, /data-char="不">不<\/button><span class="flashcard-comp-meta">radical /);
  assert.match(tuoHtml, /data-char="了">了<\/button><span class="flashcard-comp-meta">radical /);
  assert.match(tuoHtml, /data-char="身">身<\/button><span class="flashcard-comp-meta">radical /);
  assert.equal((tuoHtml.match(/class="flashcard-components"/g) || []).length, 4);
  assert.doesNotMatch(tuoHtml, /<details[^>]*>\s*<summary class="flashcard-label">🧩 Components/);

  const blank = ctx.Cards.answerHtml(
    { id: "blank", hanzi: "测试", pinyin: "cè shì", gloss: "to test" },
    { chars: [{ char: "测" }, { char: "试" }] }
  );
  assert.doesNotMatch(blank, /🧩 Components/);

  const stub = ctx.Cards.answerHtml(
    { id: "stub", hanzi: "测", pinyin: "cè", gloss: "to test", example: "这是一句。", exampleEn: "I" },
    {}
  );
  assert.doesNotMatch(stub, /flashcard-example-en/);

  let stubs = 0;
  for (const card of cards) {
    const html = ctx.Cards.answerHtml(card, {});
    const english = html.match(/flashcard-example-en">([^<]*)</);
    if (!english) continue;
    const text = english[1];
    if (/[。！？]/.test(card.example || "") && text.indexOf(" ") < 0 && text.length <= 8) stubs += 1;
  }
  assert.equal(stubs, 0);

  const doc = miniDocument();
  const ui = loadScripts(["js/cards.js"], { document: doc });
  ui.App = { cards: [] };
  ui.Cards.init();
  function show(card) {
    const live = ui.Cards.session;
    live.active = true;
    live.flipped = true;
    live.waiting = false;
    live.locked = false;
    live.queue = [card];
    live.index = 0;
    ui.Cards.renderCard();
    const button = doc.getElementById("btn-mark-known");
    assert.equal(button.hidden, false, card.id);
    assert.equal(button.parentElement.getAttribute("data-known-slot"), "");
    assert.match(button.textContent, /Mark as known/);
  }
  show(tuo);
  show({ id: "qi", hanzi: "其", pinyin: "qí", gloss: "its", status: "learning", pos: "pronoun" });
  show({ id: "phrase", hanzi: "脱不了身", pinyin: "tuō bù liǎo shēn", gloss: "unable to get away", status: "learning", pos: "phrase" });
});

test("radicals and components stay out of the radical blocks", () => {
  const enrich = JSON.parse(fs.readFileSync(path.join(root, "data/enrich.json"), "utf8"));
  function inRadicalBlock(ch) {
    const code = ch.codePointAt(0);
    return (code >= 0x2e80 && code <= 0x2eff) || (code >= 0x2f00 && code <= 0x2fdf);
  }
  let meat = "";
  for (const card of Object.values(enrich.cards)) {
    for (const row of card.chars || []) {
      for (const field of ["radical", "components"]) {
        for (const ch of row[field] || "") {
          assert.equal(inRadicalBlock(ch), false, `${row.char} ${field} ${ch}`);
        }
      }
      if (row.char === "脱" && row.radical) meat = row.radical;
    }
  }
  assert.equal(meat, "肉");
});

test("answer screen grades Good without a Good button", () => {
  const html = fs.readFileSync(path.join(root, "index.html"), "utf8");
  const actions = html.slice(html.indexOf('id="study-actions"'), html.indexOf('id="practice-celebrate"'));
  assert.doesNotMatch(actions, /id="btn-good"/);
  assert.doesNotMatch(actions, />Good</);
  assert.match(actions, /Mark as known/);
  assert.doesNotMatch(actions, /id="btn-again"/);
  assert.doesNotMatch(actions, /id="btn-hard"/);
  assert.doesNotMatch(actions, /id="btn-easy"/);
  const cards = fs.readFileSync(path.join(root, "js/cards.js"), "utf8");
  assert.match(cards, /countAnswer\('good'\)|countAnswer\("good"\)/);
  assert.match(cards, /rate\('good'\)/);
  assert.doesNotMatch(cards, /ensureEl\('btn-good'/);
  assert.doesNotMatch(cards, /rate\('again'\)/);
  const ux = fs.readFileSync(path.join(root, "js/ux.js"), "utf8");
  assert.match(ux, /commitSwipe\("again"\)/);
  assert.match(ux, /commitSwipe\("good"\)/);
  assert.match(ux, /gradeGood\(/);
  assert.match(ux, /Cards\.rate\("good"\)/);
  assert.doesNotMatch(ux, /grade\("btn-good"\)/);
  assert.match(ux, /preferNativeScroll/);
  assert.match(ux, /if \(faceUp\(\)\) return true;/);
});

test("dong-ui topbar chrome omits theme toggle and keeps cache-busted assets", () => {
  const html = fs.readFileSync(path.join(root, "index.html"), "utf8");
  assert.match(html, /class="dong-topbar nav-glass"/);
  assert.match(html, /id="topbar-title"[\s\S]*href="https:\/\/dong-xuyong\.github\.io\/"/);
  assert.doesNotMatch(html, /← Hub|&larr; Hub/);
  assert.doesNotMatch(html, /dong-theme-toggle/);
  assert.doesNotMatch(html, /data-dong-theme-toggle/);
  assert.doesNotMatch(html, /\/ui\/shell\.css/);
  assert.match(html, /fonts\.googleapis\.com\/css2\?family=Encode\+Sans/);
  for (const asset of [
    "dong-ui/theme.js?v=",
    "dong-ui/theme.css?v=",
    "css/styles.css?v=",
    "css/ux.css?v=",
    "js/app.js?v=",
    "js/progress.js?v=",
    "js/ux.js?v=",
  ]) {
    assert.equal(html.includes(asset), true, `missing cache-busted asset ${asset}`);
  }
});

test("dong-ui/theme.js follows dong-ui-theme localStorage, prefers-color-scheme, and storage events", () => {
  function runTheme(seed, prefersDark) {
    const classes = new Set();
    const listeners = {};
    let metaContent = "";
    const document = {
      documentElement: {
        classList: {
          toggle(name, on) {
            if (on) classes.add(name);
            else classes.delete(name);
          },
          contains(name) {
            return classes.has(name);
          },
        },
        style: {},
        setAttribute() {},
      },
      querySelector() { return null; },
      querySelectorAll(sel) {
        if (sel === 'meta[name="theme-color"]') {
          return [{
            hasAttribute() { return false; },
            setAttribute(k, v) { if (k === "content") metaContent = v; },
            removeAttribute() {},
          }];
        }
        return [];
      },
      createElement() { return { setAttribute() {} }; },
      head: { appendChild() {} },
      addEventListener() {},
    };
    const ctx = loadScripts(["dong-ui/theme.js"], {
      document,
      localStorage: storage(seed),
      matchMedia() {
        return { matches: !!prefersDark, addEventListener() {} };
      },
      addEventListener(type, fn) {
        (listeners[type] = listeners[type] || []).push(fn);
      },
      CustomEvent: function CustomEvent(type, init) {
        this.type = type;
        this.detail = init && init.detail;
      },
      dispatchEvent() {},
    });
    return {
      isDark: () => classes.has("dark"),
      meta: () => metaContent,
      fireStorage(key, newValue) {
        for (const fn of listeners.storage || []) fn({ key, newValue });
      },
      ctx,
    };
  }

  const light = runTheme({ "dong-ui-theme": "light" }, true);
  assert.equal(light.isDark(), false);
  assert.equal(light.meta(), "#f6f4ef");

  const dark = runTheme({ "dong-ui-theme": "dark" }, false);
  assert.equal(dark.isDark(), true);
  assert.equal(dark.meta(), "#141414");

  const systemDark = runTheme({}, true);
  assert.equal(systemDark.isDark(), true);
  systemDark.ctx.localStorage.setItem("dong-ui-theme", "light");
  systemDark.fireStorage("dong-ui-theme", "light");
  assert.equal(systemDark.isDark(), false);
  systemDark.ctx.localStorage.setItem("dong-ui-theme", "dark");
  systemDark.fireStorage("dong-ui-theme", "dark");
  assert.equal(systemDark.isDark(), true);
});

test("every character has a mnemonic, meaning emoji, and component emojis", () => {
  const chars = JSON.parse(fs.readFileSync(path.join(root, "data/characters.json"), "utf8")).characters;
  const memory = JSON.parse(fs.readFileSync(path.join(root, "data/character-memory.json"), "utf8")).characters;
  const lexicon = JSON.parse(fs.readFileSync(path.join(root, "data/component-lexicon.json"), "utf8"));
  const keys = Object.keys(chars);
  assert.equal(keys.length, 3563);
  let mnemonics = 0;
  let meaningEmojis = 0;
  let componentEmojis = 0;
  for (const ch of keys) {
    const rec = memory[ch];
    assert.ok(rec, `missing memory record for ${ch}`);
    assert.ok(String(rec.mnemonic || "").trim(), `missing mnemonic for ${ch}`);
    assert.ok(String(rec.meaningEmoji || "").trim(), `missing meaning emoji for ${ch}`);
    assert.equal(["🈶", "🔹", "🏷️", "✳️"].includes(String(rec.meaningEmoji || "")), false);
    mnemonics += 1;
    meaningEmojis += 1;
    const parts = (chars[ch].composition && chars[ch].composition.parts) || [];
    const glyphs = parts.map((p) => p.char).filter(Boolean);
    const needed = glyphs.length ? glyphs : [ch];
    for (const glyph of needed) {
      const lex = lexicon[glyph];
      assert.ok(lex && lex.emoji && lex.gloss, `missing component lexicon for ${ch} / ${glyph}`);
      assert.notEqual(lex.gloss, glyph);
      assert.equal(["🈶", "🔹", "🏷️", "✳️"].includes(String(lex.emoji)), false);
      assert.equal(String(lex.gloss || "").toLowerCase().startsWith("surname") && !String((memory[glyph] && memory[glyph].displayMeaning) || chars[glyph].meaning || "").toLowerCase().startsWith("surname"), false);
    }
    componentEmojis += 1;
  }
  assert.equal(mnemonics, 3563);
  assert.equal(meaningEmojis, 3563);
  assert.equal(componentEmojis, 3563);
  assert.match(memory["查"].mnemonic, /check/);
  assert.equal(memory["查"].meaningEmoji, "🔍");
  assert.equal(lexicon["木"].gloss, "wood");
  assert.equal(lexicon["旦"].gloss, "dawn");
  assert.equal(lexicon["正"].gloss, "upright");
  assert.equal(lexicon["昔"].gloss, "former times");
});

test("character detail view labels mnemonics as a memory aid and uses short points", () => {
  const app = fs.readFileSync(path.join(root, "js/app.js"), "utf8");
  assert.match(app, /character-memory\.json/);
  assert.match(app, /Memory aid/);
  assert.match(app, /memory-aid/);
  assert.match(app, /component-lexicon\.json/);
  assert.match(app, /displayMeaning/);
  assert.match(app, /not etymology/);
  assert.match(app, /meaningEmoji/);
  assert.doesNotMatch(app, /No origin notes in the current character data/);
  const html = fs.readFileSync(path.join(root, "index.html"), "utf8");
  assert.match(html, /css\/styles\.css\?v=42/);
  assert.match(html, /js\/app\.js\?v=31/);
  assert.match(html, /js\/cards\.js\?v=28/);
  assert.match(app, /ensureCharacterMemory/);
  assert.match(app, /character-memory\.json\?v=4/);
  assert.match(app, /readableFormula/);
  assert.match(app, /withoutIds/);
  assert.doesNotMatch(app, /escapeHtml\(comp\.formula\)/);
  const cards = fs.readFileSync(path.join(root, "js/cards.js"), "utf8");
  assert.match(cards, /openCharacterOrigin\(ch\)/);
  assert.doesNotMatch(cards, /ensureCharacterSheetData\(\)[\s\S]{0,180}openCharacterOrigin/);
});

