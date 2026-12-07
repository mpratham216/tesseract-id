// UI-3f (TES-32) AC2-AC5, AC7: the brand in the console header, against the production build.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import { files, SCHEMES } from "../support/ui";

// design/v3.js r16 header (90f61c5): the mark and the name are told apart by their viewBox.
const MARK = 'svg[viewBox="-64 -64 128 128"]';
const NAME = 'svg[viewBox="0 0 121.4 20"]';
const logoOf = (page: Page) =>
  page.getByRole("banner").getByRole("img", { name: "Tesseract ID", exact: true });
const motionButton = (page: Page) =>
  page.getByRole("banner").getByRole("button", { name: /^(Pause|Play) motion$/ });
const saved = (page: Page) => page.evaluate(() => localStorage.getItem("motion"));
// Hover or focus transitions are not the mark moving.
const running = (page: Page) =>
  page.evaluate(() => document.getAnimations().filter((a) => !(a instanceof CSSTransition)).length);

type Log = { starts: string[]; ends: string[]; moved: string[]; frames: number; csp: string[] };
type W = { __log: Log };
const log = (page: Page) => page.evaluate(() => (window as unknown as W).__log);

// Installed before the page's scripts: animation events, CSP violations, and every frame of the mark.
// "Still" is the rest picture: no transform, or the last stop of A-s (which looks the same: self-similar).
const record = (mark: string) => {
  const w = window as unknown as W;
  w.__log = { starts: [], ends: [], moved: [], frames: 0, csp: [] };
  for (const [type, list] of [
    ["animationstart", "starts"],
    ["animationend", "ends"],
  ] as const)
    document.addEventListener(type, (e) => w.__log[list].push((e as AnimationEvent).animationName), true);
  document.addEventListener("securitypolicyviolation", (e) => w.__log.csp.push(e.violatedDirective));
  const frame = () => {
    const svg = document.querySelector(`header ${mark}`);
    if (svg) {
      w.__log.frames++;
      for (const el of [svg, ...svg.querySelectorAll("*")]) {
        const t = getComputedStyle(el).transform;
        if (t === "none") continue;
        const [a, b, c, d, x, y] = (t.match(/-?[\d.]+/g) ?? []).map(Number);
        const rest = [1, 1.6667].some((k) => Math.abs(a - k) < 0.001 && Math.abs(d - k) < 0.001);
        if (!rest || b || c || x || y) w.__log.moved.push(t);
      }
    }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
};

const open = async (page: Page) => {
  await page.addInitScript(record, MARK);
  await page.goto("/");
  await expect(logoOf(page)).toBeVisible();
};

const expectStill = async (page: Page) => {
  await page.waitForTimeout(600); // long enough for a class added after first paint to start
  const l = await log(page);
  expect(l.frames, "no frame of the mark was sampled").toBeGreaterThan(0);
  expect(l.starts, "an animation started").toEqual([]);
  expect(l.moved, "the mark was off its final frame").toEqual([]);
  expect(await running(page)).toBe(0);
};

const blockStorage = () =>
  Object.defineProperty(window, "localStorage", {
    configurable: true,
    get() {
      throw new DOMException("blocked", "SecurityError");
    },
  });

// --- AC2 mark ---

for (const width of [1440, 390, 380, 379, 320]) {
  test(`header logo at ${width}px: one name, hidden SVG parts, no style attribute`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.goto("/");
    const logo = logoOf(page);
    await expect(logo).toBeVisible();
    await expect(page.getByRole("img", { name: "Tesseract ID", exact: true })).toHaveCount(1);
    await expect(logo.locator(MARK)).toBeVisible();
    await expect(logo.locator(NAME)).toBeVisible({ visible: width >= 380 });
    await expect(logo.locator('svg:not([aria-hidden="true"])')).toHaveCount(0);
    await expect(page.locator("header [style], header[style]")).toHaveCount(0);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    if (width === 1440) {
      const box = (await logo.locator(MARK).boundingBox())!;
      expect([box.width, box.height]).toEqual([24, 24]);
    }
  });
}

test("the mark keeps r16's two blends, from the stylesheet", async ({ page }) => {
  await page.goto("/");
  await expect(logoOf(page)).toBeVisible();
  const blends = await logoOf(page)
    .locator(MARK)
    .evaluate((svg) => [...svg.querySelectorAll("*")].map((el) => getComputedStyle(el).mixBlendMode));
  expect(blends).toContain("multiply");
  expect(blends).toContain("screen");
});

for (const scheme of SCHEMES) {
  test(`the mark's edge is --mark-edge, ${scheme}`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.goto("/");
    await expect(logoOf(page)).toBeVisible();
    const strokes = await logoOf(page)
      .locator(MARK)
      .evaluate((svg) =>
        [...svg.querySelectorAll("circle")]
          .filter((c) => getComputedStyle(c).fill === "none")
          .map((c) => getComputedStyle(c).stroke),
      );
    expect(strokes).toContain(scheme === "light" ? "rgb(29, 29, 31)" : "rgb(214, 212, 208)");
  });
}

// --- Built CSS: r16's Inside out keyframes (golden values from design/v3.css) ---

const GOLDEN: Record<string, number[]> = {
  "A-b": [
    1, 1.001, 1.0043, 1.01, 1.0183, 1.0295, 1.0438, 1.0613, 1.0822, 1.1064, 1.1337, 1.1635, 1.1952, 1.2278,
    1.2601, 1.2912, 1.3201, 1.346, 1.3686, 1.3876, 1.4029, 1.4144, 1.4224, 1.4271, 1.4286,
  ],
  "A-s": [
    1, 1.0015, 1.0062, 1.0144, 1.0264, 1.0425, 1.0633, 1.089, 1.1198, 1.1558, 1.1969, 1.2423, 1.291, 1.3416,
    1.3925, 1.442, 1.4884, 1.5305, 1.5674, 1.5987, 1.6239, 1.6431, 1.6564, 1.6642, 1.6667,
  ],
};

type Stop = { at: number; props: string[]; value: string };
const keyframes = (css: string): Record<string, Stop[]> =>
  Object.fromEntries(
    [...css.matchAll(/@(?:-webkit-)?keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*)\s*\}/g)].map((k) => [
      k[1],
      [...k[2].matchAll(/([^{}]+)\{([^{}]*)\}/g)]
        .flatMap((s) =>
          s[1].split(",").map((sel) => ({
            at: sel.trim() === "from" ? 0 : sel.trim() === "to" ? 100 : parseFloat(sel),
            props: s[2].split(";").flatMap((d) => (d.trim() ? [d.split(":")[0].trim()] : [])),
            value: s[2],
          })),
        )
        .sort((a, b) => a.at - b.at),
    ]),
  );
const notTransform = (css: string) =>
  Object.entries(keyframes(css)).flatMap(([name, stops]) =>
    stops.flatMap((s) => s.props.filter((p) => p !== "transform").map((p) => `${name}: ${p}`)),
  );

test("control: the keyframe check catches a keyframe on width", () => {
  expect(notTransform("@keyframes x{0%{transform:scale(1)}to{width:1px}}")).toEqual(["x: width"]);
  expect(notTransform("@keyframes y{from,50%{transform:scale(1)}}")).toEqual([]);
});

test("built CSS: A-b and A-s have r16's 25 stops and change only transform", () => {
  const css = files("dist")
    .filter((f) => f.endsWith(".css"))
    .map((f) => readFileSync(f, "utf8"))
    .join("\n");
  const found = keyframes(css);
  for (const [name, scales] of Object.entries(GOLDEN)) {
    const stops = found[name] ?? [];
    expect(stops.length, `${name} stops`).toBe(25);
    stops.forEach((stop, i) => {
      expect.soft(stop.at, `${name} stop ${i}`).toBeCloseTo((100 * i) / 24, 1);
      const scale = Number(stop.value.match(/scale\(([\d.]+)\)/)?.[1]);
      expect.soft(scale, `${name} stop ${i} scale`).toBeCloseTo(scales[i], 4);
    });
  }
  expect(notTransform(css)).toEqual([]);
});

// --- AC3 plays once ---

test("after load the mark plays once for 1.5 s, stands still, and a re-render does not replay it", async ({
  page,
}) => {
  await open(page);
  await page.waitForFunction(() => document.getAnimations().length > 0);
  const timings = await page.evaluate(() =>
    document.getAnimations().map((a) => {
      const t = a.effect!.getTiming();
      return [t.duration, t.iterations, t.delay];
    }),
  );
  for (const timing of timings) expect(timing).toEqual([1500, 1, 0]);
  await page.waitForFunction(() => (window as unknown as W).__log.ends.length > 0);
  await page.waitForTimeout(300);
  const first = (await log(page)).starts;
  // A-s is the 24px mark's set; A-b is the large mark's. Neither may start twice.
  expect(first).toContain("A-s");
  expect(first.filter((n) => !(n in GOLDEN))).toEqual([]);
  expect(new Set(first).size, "a set started twice").toBe(first.length);
  expect(await running(page)).toBe(0);

  await motionButton(page).click(); // Pause, then Play: the header renders again
  await motionButton(page).click();
  await page.waitForTimeout(600);
  expect((await log(page)).starts).toEqual(first);
  expect(await running(page)).toBe(0);
});

// --- AC4 still ---

test("reduced motion, with motion saved on: still from the first frame", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.addInitScript(() => localStorage.setItem("motion", "on"));
  await open(page);
  await expectStill(page);
});

test("print: still from the first frame", async ({ page }) => {
  await page.emulateMedia({ media: "print" });
  await open(page);
  await expectStill(page);
});

test("a tab hidden at load: still from the first frame", async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(Document.prototype, "hidden", { configurable: true, get: () => true });
    Object.defineProperty(Document.prototype, "visibilityState", {
      configurable: true,
      get: () => "hidden",
    });
  });
  await open(page);
  await expectStill(page);
});

test("motion saved off: still from the first frame, and the button offers Play", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("motion", "off"));
  await open(page);
  await expect(motionButton(page)).toHaveAccessibleName("Play motion");
  await expectStill(page);
});

test("storage blocked: no error, the mark plays once, and Pause still works for the page", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.addInitScript(blockStorage);
  await open(page);
  await page.waitForFunction(() => (window as unknown as W).__log.starts.length > 0);
  await motionButton(page).click();
  await expect(motionButton(page)).toHaveAccessibleName("Play motion");
  expect(await running(page)).toBe(0);
  expect(errors).toEqual([]);
});

test("storage blocked under reduced motion: still", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.addInitScript(blockStorage);
  await open(page);
  await expectStill(page);
});

// --- AC5 Pause ---

test("Pause mid-play jumps to the final frame", async ({ page }) => {
  await open(page);
  await page.waitForFunction(() => document.getAnimations().some((a) => a.playState === "running"));
  await motionButton(page).click();
  await expect(motionButton(page)).toHaveAccessibleName("Play motion");
  expect(await running(page), "a held or running animation remains").toBe(0);
  await page.evaluate(() => ((window as unknown as W).__log.moved = []));
  await page.waitForTimeout(300);
  expect((await log(page)).moved).toEqual([]);
});

test("the button is keyboard operable, at least 24x24, and remembered across reloads", async ({ page }) => {
  await open(page);
  const button = motionButton(page);
  await expect(button).toHaveAccessibleName("Pause motion");
  const box = (await button.boundingBox())!;
  expect(box.width).toBeGreaterThanOrEqual(24);
  expect(box.height).toBeGreaterThanOrEqual(24);
  for (let i = 0; i < 5 && !(await button.evaluate((b) => b === document.activeElement)); i++)
    await page.keyboard.press("Tab");
  await expect(button).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(button).toHaveAccessibleName("Play motion");
  expect(await saved(page)).toBe("off");

  await page.reload();
  await expect(button).toHaveAccessibleName("Play motion");
  await expectStill(page);

  await button.focus();
  await page.keyboard.press("Space");
  await expect(button).toHaveAccessibleName("Pause motion");
  expect(await saved(page)).toBe("on");
  await page.reload();
  await expect(button).toHaveAccessibleName("Pause motion");
  await page.waitForFunction(() => (window as unknown as W).__log.starts.includes("A-s"));
});

// --- AC7 ---

test("the header and logo stay when the page content throws", async ({ page }) => {
  await page.route("**/api/verifications", (route) =>
    route.fulfill({ json: { irVersion: "0.1", counts: { user: 1 } } }),
  );
  await page.goto("/");
  await page
    .locator('input[type="file"]')
    .setInputFiles(
      fileURLToPath(new URL("../../../contracts/ir/v0/golden/snapshot-minimal.json", import.meta.url)),
    );
  // Forced throw: React cannot create the result table, so rendering the page content fails.
  await page.evaluate(() => {
    const create = Document.prototype.createElement;
    Document.prototype.createElement = function (this: Document, tag: string, options?: object) {
      if (tag === "table") {
        document.documentElement.dataset.threw = "yes";
        throw new Error("synthetic render failure");
      }
      return create.call(this, tag, options);
    } as typeof create;
  });
  await page.getByRole("button", { name: /send/i }).click();
  await expect(page.locator("html")).toHaveAttribute("data-threw", "yes");
  await expect(page.getByRole("table")).toHaveCount(0);
  await expect(logoOf(page)).toBeVisible();
  await motionButton(page).click();
  await expect(motionButton(page)).toHaveAccessibleName("Play motion");
});

for (const scheme of SCHEMES) {
  test(`playing, played and paused, ${scheme}: 0 axe and 0 CSP violations`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await open(page);
    await page.waitForFunction(() => (window as unknown as W).__log.ends.length > 0);
    const axe = () =>
      new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze();
    expect((await axe()).violations).toEqual([]);
    await motionButton(page).click();
    expect((await axe()).violations).toEqual([]);
    expect((await log(page)).csp).toEqual([]);
  });
}

test("index.html: motion-pref.js runs in head before paint; no inline script or style", async ({
  page,
  request,
}) => {
  const res = await request.get("/motion-pref.js");
  expect(res.headers()["content-type"]).toMatch(/javascript/);
  const html = readFileSync("dist/index.html", "utf8");
  await page.setContent("<p></p>");
  const doc = await page.evaluate((source) => {
    const d = new DOMParser().parseFromString(source, "text/html");
    const pref = d.querySelector('head script[src="/motion-pref.js"]');
    return {
      blocking: !!pref && !["async", "defer"].some((a) => pref.hasAttribute(a)) && !pref.getAttribute("type"),
      inline: d.querySelectorAll("script:not([src]), style, [style]").length,
    };
  }, html);
  expect(doc).toEqual({ blocking: true, inline: 0 });
});
