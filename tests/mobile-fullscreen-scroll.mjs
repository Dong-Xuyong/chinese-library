// Headless mobile check for full-screen practice scrolling and swipes.
// Usage:
//   python3 -m http.server 8765
//   node tests/mobile-fullscreen-scroll.mjs
// Requires Playwright (`npm install playwright` in a scratch dir is enough).

import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const base = process.env.APP_URL || "http://127.0.0.1:8765/";
const outDir = process.env.SCROLL_SHOTS || "";

function loadPlaywright() {
  const candidates = [
    "playwright",
    "/tmp/node_modules/playwright/index.mjs",
    path.join(process.cwd(), "node_modules/playwright/index.mjs"),
  ];
  for (const candidate of candidates) {
    try {
      if (candidate.endsWith(".mjs") && fs.existsSync(candidate)) {
        return import(pathToFileURL(candidate).href);
      }
      return Promise.resolve(require(candidate));
    } catch {
      /* try next */
    }
  }
  throw new Error("Playwright is required to run tests/mobile-fullscreen-scroll.mjs");
}

function assert(cond, message) {
  if (!cond) throw new Error(message);
}

async function loadCard(page, hanzi) {
  await page.evaluate((word) => {
    const card = window.App.cards.find((c) => c.hanzi === word);
    if (!card) throw new Error("missing " + word);
    if (!window.Cards.session || !window.Cards.session.active) window.Cards.startSession({});
    const live = window.Cards.session;
    const rest = (live.queue || []).filter((c) => c.id !== card.id);
    live.queue = [card].concat(rest).slice(0, 20);
    live.index = 0;
    live.flipped = false;
    live.active = true;
    live.locked = false;
    live.waiting = false;
    window.Cards.renderCard();
    window.Cards.enterPracticeFocus();
  }, hanzi);
  await page.waitForSelector("html.practice-focus");
  const reveal = page.locator("#btn-reveal");
  if (await reveal.isVisible()) await reveal.click();
  await page.waitForSelector("#flashcard.is-flipped");
  await page.waitForTimeout(200);
}

async function cardMetrics(page) {
  return page.evaluate(() => {
    const card = document.getElementById("flashcard");
    const html = document.documentElement;
    const cr = card.getBoundingClientRect();
    const rows = [...card.querySelectorAll(".flashcard-components, .flashcard-attrib, .flashcard-label")].map((node) => {
      const r = node.getBoundingClientRect();
      return {
        text: (node.textContent || "").trim().slice(0, 40),
        fullyVisible: r.top >= cr.top - 1 && r.bottom <= cr.bottom + 1,
      };
    });
    return {
      hanzi: document.querySelector(".flashcard-hanzi")?.textContent,
      overflow: card.scrollHeight - card.clientHeight,
      scrollTop: card.scrollTop,
      maxScroll: card.scrollHeight - card.clientHeight,
      clientWidth: html.clientWidth,
      scrollWidth: Math.max(html.scrollWidth, document.body.scrollWidth, card.scrollWidth),
      dark: html.classList.contains("dark"),
      pad: getComputedStyle(card).paddingBottom,
      rows,
      componentsVisible: rows.filter((row) => /Components|究|竟|radical/.test(row.text)).every((row) => row.fullyVisible),
    };
  });
}

async function swipe(context, page, dx, dy, steps = 14) {
  const box = await page.locator("#flashcard").boundingBox();
  const x = box.x + box.width / 2;
  const y = box.y + box.height * 0.62;
  const client = await context.newCDPSession(page);
  await client.send("Input.dispatchTouchEvent", {
    type: "touchStart",
    touchPoints: [{ x, y }],
  });
  for (let i = 1; i <= steps; i++) {
    await client.send("Input.dispatchTouchEvent", {
      type: "touchMove",
      touchPoints: [{ x: x + (dx * i) / steps, y: y + (dy * i) / steps }],
    });
  }
  await client.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
}

async function withTheme(browser, theme) {
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 2,
    isMobile: true,
    hasTouch: true,
    colorScheme: theme,
    userAgent:
      "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (err) => errors.push(String(err)));
  page.on("console", (msg) => {
    if (msg.type() === "error") errors.push(msg.text());
  });

  await page.addInitScript((mode) => {
    try {
      localStorage.setItem("dong-ui-theme", mode);
    } catch {
      /* ignore */
    }
  }, theme);

  await page.goto(base, { waitUntil: "networkidle" });
  await page.waitForFunction(() => window.Cards && window.App && window.App.cards && window.App.cards.length);
  await page.evaluate(() => (document.fonts ? document.fonts.ready : null));

  await loadCard(page, "究竟");
  let metrics = await cardMetrics(page);
  assert(metrics.hanzi === "究竟", `${theme}: expected 究竟, got ${metrics.hanzi}`);
  assert(metrics.scrollWidth <= metrics.clientWidth + 1, `${theme}: horizontal overflow ${metrics.scrollWidth} > ${metrics.clientWidth}`);
  if (theme === "dark") assert(metrics.dark, "dark theme class missing");
  if (theme === "light") assert(!metrics.dark, "light theme still has html.dark");

  await page.evaluate(() => {
    window.__touchPrevented = [];
    document.getElementById("flashcard").addEventListener(
      "touchmove",
      (event) => {
        window.__touchPrevented.push(event.defaultPrevented);
      },
      { passive: true }
    );
  });

  if (metrics.overflow > 2) {
    await swipe(context, page, 0, -220);
    await page.waitForTimeout(300);
    metrics = await cardMetrics(page);
    const prevented = await page.evaluate(() => window.__touchPrevented.slice());
    assert(metrics.scrollTop > 8, `${theme}: finger-up drag should scroll 究竟, scrollTop=${metrics.scrollTop}`);
    assert(
      prevented.length === 0 || prevented.every((flag) => flag === false),
      `${theme}: vertical scroll touchmove was preventDefaulted: ${JSON.stringify(prevented)}`
    );
  } else {
    await swipe(context, page, 0, -80);
    await page.waitForTimeout(200);
    const prevented = await page.evaluate(() => window.__touchPrevented.slice());
    assert(
      prevented.length === 0 || prevented.every((flag) => flag === false),
      `${theme}: vertical touchmove on 究竟 was preventDefaulted: ${JSON.stringify(prevented)}`
    );
  }

  await page.evaluate(() => {
    const card = document.getElementById("flashcard");
    card.scrollTop = card.scrollHeight;
  });
  await page.waitForTimeout(80);
  metrics = await cardMetrics(page);
  const componentRows = await page.evaluate(() => {
    const card = document.getElementById("flashcard");
    const cr = card.getBoundingClientRect();
    return [...card.querySelectorAll(".flashcard-components")].map((node) => {
      const r = node.getBoundingClientRect();
      return {
        text: (node.textContent || "").trim().slice(0, 40),
        fullyVisible: r.top >= cr.top - 1 && r.bottom <= cr.bottom + 1,
      };
    });
  });
  assert(componentRows.length >= 2, `${theme}: 究竟 should show both component rows`);
  for (const row of componentRows) {
    assert(row.fullyVisible, `${theme}: Components row "${row.text}" is not fully visible`);
  }

  if (outDir) {
    fs.mkdirSync(outDir, { recursive: true });
    await page.screenshot({ path: path.join(outDir, `fullscreen-jiujing-${theme}.png`) });
  }

  const tallHanzi = await page.evaluate(() => {
    const live = window.Cards.session;
    const cards = (live.queue || []).slice();
    let best = null;
    for (const card of cards) {
      live.queue = [card];
      live.index = 0;
      live.flipped = true;
      window.Cards.renderCard();
      const el = document.getElementById("flashcard");
      const overflow = el.scrollHeight - el.clientHeight;
      if (!best || overflow > best.overflow) best = { hanzi: card.hanzi, overflow };
    }
    return best;
  });
  assert(tallHanzi && tallHanzi.overflow > 8, `${theme}: expected a tall overflowing card, got ${JSON.stringify(tallHanzi)}`);
  await loadCard(page, tallHanzi.hanzi);
  await page.evaluate(() => {
    window.__touchPrevented = [];
    document.getElementById("flashcard").scrollTop = 0;
    document.getElementById("flashcard").addEventListener(
      "touchmove",
      (event) => {
        window.__touchPrevented.push(event.defaultPrevented);
      },
      { passive: true }
    );
  });
  await swipe(context, page, 0, -220);
  await page.waitForTimeout(300);
  const tallAfter = await cardMetrics(page);
  const tallPrevented = await page.evaluate(() => window.__touchPrevented.slice());
  assert(tallAfter.scrollTop > 8, `${theme}: finger-up drag should scroll ${tallHanzi.hanzi}, scrollTop=${tallAfter.scrollTop}`);
  assert(
    tallPrevented.length === 0 || tallPrevented.every((flag) => flag === false),
    `${theme}: tall-card vertical touchmove was preventDefaulted`
  );
  await page.evaluate(() => {
    const card = document.getElementById("flashcard");
    card.scrollTop = card.scrollHeight;
  });
  const tallBottom = await page.evaluate(() => {
    const card = document.getElementById("flashcard");
    const cr = card.getBoundingClientRect();
    const last = card.querySelector(".flashcard-comp-list") || card.querySelector(".flashcard-body");
    const r = last.getBoundingClientRect();
    return {
      scrollTop: card.scrollTop,
      maxScroll: card.scrollHeight - card.clientHeight,
      lastVisible: r.bottom <= cr.bottom + 1,
    };
  });
  assert(tallBottom.scrollTop >= tallBottom.maxScroll - 1, `${theme}: could not reach bottom of ${tallHanzi.hanzi}`);
  assert(tallBottom.lastVisible, `${theme}: bottom content of ${tallHanzi.hanzi} is still clipped`);

  await loadCard(page, "究竟");
  await swipe(context, page, -140, 0);
  await page.waitForTimeout(300);
  const afterSwipe = await page.evaluate(() => ({
    hanzi: document.querySelector(".flashcard-hanzi")?.textContent,
    flipped: document.getElementById("flashcard").classList.contains("is-flipped"),
  }));
  assert(afterSwipe.hanzi && afterSwipe.hanzi !== "究竟", `${theme}: left swipe should leave 究竟`);
  assert(afterSwipe.flipped === false, `${theme}: next card should show the front`);

  await page.click("#btn-reveal");
  await page.waitForSelector("#flashcard.is-flipped");
  const nextHanzi = await page.evaluate(() => document.querySelector(".flashcard-hanzi")?.textContent);
  await swipe(context, page, 140, 8);
  await page.waitForTimeout(300);
  const afterGood = await page.evaluate(() => document.querySelector(".flashcard-hanzi")?.textContent);
  assert(afterGood !== nextHanzi, `${theme}: right swipe should grade Good and advance`);

  const overflow = await page.evaluate(() => ({
    clientWidth: document.documentElement.clientWidth,
    scrollWidth: document.documentElement.scrollWidth,
  }));
  assert(overflow.scrollWidth <= overflow.clientWidth + 1, `${theme}: horizontal overflow after navigation`);
  assert(errors.length === 0, `${theme}: console errors: ${errors.join(" | ")}`);

  await context.close();
  return { theme, tallHanzi, afterSwipe, afterGood, errors };
}

const playwright = await loadPlaywright();
const browser = await playwright.chromium.launch({ headless: true });
const results = [];
try {
  results.push(await withTheme(browser, "light"));
  results.push(await withTheme(browser, "dark"));
} finally {
  await browser.close();
}

console.log(JSON.stringify({ ok: true, results }, null, 2));
