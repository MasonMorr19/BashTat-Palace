// Optional offline browser check: NODE_PATH must contain Playwright.
// CHROMIUM can point to an installed Chrome or Edge executable.
const assert = require("node:assert/strict");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

async function check(page, file) {
  const url = pathToFileURL(path.resolve(__dirname, "..", file)).href;
  await page.goto(url + "#everyday/russian/home");
  const summary = await page.evaluate(() => {
    function click(selector) {
      const button = document.querySelector(selector);
      if (!button || button.disabled) throw Error("Cannot use " + selector);
      button.click();
    }
    const drill = name => click('[data-walk="' + name + '"]');
    const panel = () => document.querySelector(".walk-practice");
    const data = window.BASHTAT;
    const result = [];
    for (const p of data.palaces) {
      click('[data-palace="' + p.id + '"]');
      const station = p.wings.find(w => w.id === "everyday").stations.find(s => s.nature === "home");
      if (document.querySelector("[data-station]:disabled")?.dataset.station !== station.id) {
        throw Error("Lost the current Perch switching to " + p.id);
      }
      const before = localStorage.getItem("bashtat-review-v1");
      drill("speak");
      const seen = new Set();
      for (let i = 0; i < 12; i++) {
        if (document.querySelector(".nature-room")) throw Error("Visible answer cards during practice");
        const cue = panel().querySelector("h3").textContent;
        const target = station.words.findIndex(w => cue.endsWith(" " + w.en + "."));
        if (target < 0 || seen.has(target)) throw Error("Invalid or repeated cue: " + cue);
        seen.add(target);
        const options = [...panel().querySelectorAll("[data-index]")].map(x => Number(x.dataset.index));
        if (new Set(options).size !== 4 || !options.includes(target)) throw Error("Bad choices");
        const answer = i === 0 ? options.find(x => x !== target) : target;
        click('[data-index="' + answer + '"]');
        if (!panel().textContent.includes(data.practiceLines[p.id][station.words[target].en][1])) {
          throw Error("Missing model answer");
        }
        drill("next");
      }
      if (!panel().textContent.includes("11 / 12")) throw Error("Incorrect score");
      drill("retry");
      if (!panel().textContent.includes("1 of 1")) throw Error("Retry should contain just one word");
      drill("close");
      drill("listen");
      if (!panel().querySelector("[data-clip]") || panel().querySelector(".walk-exchange")) {
        throw Error("Missing listening prompt or visible transcript");
      }
      drill("close");
      if (localStorage.getItem("bashtat-review-v1") !== before) throw Error("Changed review progress");
      result.push([p.id, seen.size]);
    }
    return result;
  });
  assert.equal(summary.length, 4);
  console.log(file, summary);
  await page.goto(url + "?check=mobile#nature/tatar/island");
  await page.setViewportSize({width: 375, height: 812});
  await page.locator('[data-walk="listen"]').click();
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  await page.locator('.walk-practice [data-clip]').first().click();
  await page.waitForFunction(() => window.heard);
  await page.setViewportSize({width: 1280, height: 860});
}

(async () => {
  const browser = await chromium.launch(process.env.CHROMIUM ? {executablePath: process.env.CHROMIUM} : {});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    await page.route(/^https?:/, r => r.abort());
    await page.addInitScript(() => {
      const play = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function () {
        this.muted = true;
        this.addEventListener("playing", () => { window.heard = true; }, {once: true});
        return play.call(this);
      };
    });
    for (const file of ["explorer/index.html", "web/bashtat.html"]) await check(page, file);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
