// UI-3a (TES-27) AC2-AC5 on the built Storybook, plus VerdictBadge rendered with hostile values.
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import { createElement, type FunctionComponent } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { buildStorybook, openStory, resolved, SCHEMES, STORY_IDS, storyIndex } from "../support/ui";

// One worker for this file, so Storybook is built once (again only after a failure restarts the worker).
test.describe.configure({ mode: "default" });
let sb: string;
test.beforeAll(() => {
  test.setTimeout(300_000);
  sb = buildStorybook();
});

const WORDS = ["PASS", "FAIL", "RISK", "UNKNOWN"];

test("required stories are in the built Storybook's index.json", () => {
  const ids = storyIndex(sb);
  for (const id of STORY_IDS) expect.soft(ids, id).toContain(id);
});

// Computed radius and shadow of every element and pseudo-element in the story: square and flat.
const decorated = (page: Page) =>
  page.locator("#storybook-root").evaluate((root) =>
    [root, ...root.querySelectorAll("*")].flatMap((el) =>
      [null, "::before", "::after"].flatMap((pseudo) => {
        const s = getComputedStyle(el, pseudo);
        const radii = [
          s.borderTopLeftRadius,
          s.borderTopRightRadius,
          s.borderBottomLeftRadius,
          s.borderBottomRightRadius,
        ];
        const round = radii.some((r) => !/^0(px|%)?$/.test(r));
        return round || s.boxShadow !== "none"
          ? [`${el.tagName}${pseudo ?? ""} ${radii} ${s.boxShadow}`]
          : [];
      }),
    ),
  );

for (const scheme of SCHEMES) {
  test(`every story, ${scheme}: themed, 0 axe violations (WCAG 2.2 AA), square and flat`, async ({
    page,
  }) => {
    test.setTimeout(180_000);
    await page.emulateMedia({ colorScheme: scheme });
    const index = storyIndex(sb);
    for (const id of STORY_IDS) {
      expect.soft(index, id).toContain(id);
      if (!index.includes(id)) continue;
      await openStory(page, sb, id);
      expect
        .soft(await page.evaluate(() => getComputedStyle(document.body).backgroundColor), `${id} background`)
        .toBe(await resolved(page, "background-color", "--bg"));
      const axe = await new AxeBuilder({ page })
        .include("#storybook-root")
        .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
        .analyze();
      const violations = axe.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.html)}`);
      expect.soft(violations, id).toEqual([]);
      expect.soft(await decorated(page), `${id}: rounded corner or shadow`).toEqual([]);
    }
  });
}

test("long text stories are long and do not scroll sideways at 320px; Panel is a section", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 640 });
  for (const id of ["ui-button--long-text", "ui-badge--long-text", "ui-panel--long-text"]) {
    await openStory(page, sb, id);
    const text = await page.locator("#storybook-root").innerText();
    expect(text.trim().length, `${id} text length`).toBeGreaterThanOrEqual(60);
    expect(await page.evaluate(() => document.documentElement.scrollWidth), id).toBeLessThanOrEqual(320);
  }
  await expect(page.locator("#storybook-root section")).not.toHaveCount(0); // last opened: Panel
});

// --- VerdictBadge (AC2) ---

for (const scheme of SCHEMES) {
  test(`VerdictBadge stories, ${scheme}: icon + word, verdict colours, UNKNOWN never PASS-coloured`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    const icons = new Set<string>();
    for (const word of WORDS) {
      await openStory(page, sb, `ui-verdictbadge--${word.toLowerCase()}`);
      const badge = page.locator("#storybook-root [data-verdict]");
      await expect(badge).toHaveCount(1);
      await expect(badge).toHaveAttribute("data-verdict", word);
      expect((await badge.innerText()).trim()).toBe(word);
      const icon = badge.locator("svg");
      await expect(icon).toHaveCount(1);
      await expect(icon).toBeVisible();
      await expect(icon).toHaveAttribute("aria-hidden", "true");
      icons.add(await icon.evaluate((el) => new XMLSerializer().serializeToString(el)));
      const [fg, bg] = await badge.evaluate((el) => {
        const s = getComputedStyle(el);
        return [s.color, s.backgroundColor];
      });
      if (word === "UNKNOWN") {
        expect(fg).not.toBe(await resolved(page, "color", "--verdict-pass"));
        expect(bg).not.toBe(await resolved(page, "background-color", "--verdict-pass-bg"));
      } else {
        const token = `--verdict-${word.toLowerCase()}`;
        expect.soft(fg, token).toBe(await resolved(page, "color", token));
        expect.soft(bg, `${token}-bg`).toBe(await resolved(page, "background-color", `${token}-bg`));
      }
    }
    expect(icons.size, "each verdict needs its own icon shape").toBe(WORDS.length);
  });
}

/** Renders the real component with any value, through the installed Vite. */
async function withBadge(body: (render: (props: object) => string) => Promise<void>) {
  const { createServer } = await import("vite");
  const server = await createServer({ server: { middlewareMode: true, ws: false }, appType: "custom" });
  try {
    const mod = await server.ssrLoadModule("/src/components/ui/verdict-badge.tsx");
    const VerdictBadge = mod.VerdictBadge as FunctionComponent<object>;
    await body((props) => renderToStaticMarkup(createElement(VerdictBadge, props)));
  } finally {
    await server.close();
  }
}

const shown = (page: Page) =>
  page.locator("body").evaluate((b) => ({
    // textContent and every attribute: no hidden or screen-reader-only PASS either.
    text: b.textContent!.trim(),
    attributes: [...b.querySelectorAll("*")].flatMap((e) => [...e.attributes].map((a) => a.value)),
    verdict: b.querySelector("[data-verdict]")?.getAttribute("data-verdict"),
    icons: b.querySelectorAll("[data-verdict] svg").length,
  }));

test("VerdictBadge: exactly PASS, FAIL and RISK are recognised", async ({ page }) => {
  await withBadge(async (render) => {
    for (const word of ["PASS", "FAIL", "RISK"]) {
      await page.setContent(render({ verdict: word }));
      expect(await shown(page)).toMatchObject({ text: word, verdict: word, icons: 1 });
    }
  });
});

test("VerdictBadge property: any other value shows UNKNOWN, never PASS", async ({ page }) => {
  test.setTimeout(120_000);
  const seed = Number(process.env.UI3A_SEED ?? 20261130);
  let state = seed;
  const next = (n: number) => (state = (state * 48271) % 2147483647) % n;
  const alphabet = "PASFILRKpasfilrk _-.0​‮Ѕ<>";
  const random = Array.from({ length: 200 }, () =>
    Array.from({ length: next(9) }, () => alphabet[next(alphabet.length)]).join(""),
  ).filter((v) => !["PASS", "FAIL", "RISK"].includes(v));
  const misspelt = ["pass", "Pass", "PASS ", " PASS", "PASS\n", "PAS", "PASSED", "PA​SS", "PАSS"];
  const odd = [
    "",
    " ",
    "fail",
    "risk",
    "OK",
    "UNKNOWN",
    "__proto__",
    "constructor",
    "toString",
    "<b>PASS</b>",
  ];
  const nonStrings = [undefined, null, 0, 1, true, false, {}, ["PASS"], { toString: () => "PASS" }];
  const values: unknown[] = [...misspelt, ...odd, ...nonStrings, ...random];
  await withBadge(async (render) => {
    for (const [i, value] of values.entries()) {
      const label = `seed ${seed}, case ${i}: ${JSON.stringify(value)}`;
      await page.setContent(render({ verdict: value }));
      const got = await shown(page);
      expect(got, label).toMatchObject({ text: "UNKNOWN", verdict: "UNKNOWN", icons: 1 });
      expect(
        got.attributes.filter((a) => /pass/i.test(a)),
        label,
      ).toEqual([]);
    }
    await page.setContent(render({})); // prop missing altogether
    expect(await shown(page)).toMatchObject({ text: "UNKNOWN", verdict: "UNKNOWN" });
  });
});

// --- Logo (UI-3f, TES-32) ---

test("Logo stories: one image named Tesseract ID; mark only has no name; Still does not move", async ({
  page,
}) => {
  const logo = page.locator("#storybook-root").getByRole("img", { name: "Tesseract ID", exact: true });
  for (const story of ["mark-and-name", "mark-only", "still"]) {
    await openStory(page, sb, `ui-logo--${story}`);
    await expect(logo, story).toHaveCount(1);
    await expect(logo.locator('svg[viewBox="-64 -64 128 128"]'), story).toBeVisible();
    const name = logo.locator('svg[viewBox="0 0 121.4 20"]');
    if (story !== "still") await expect(name, story).toHaveCount(story === "mark-only" ? 0 : 1);
    await expect(page.locator("#storybook-root [style]"), `${story}: style attribute`).toHaveCount(0);
  }
  await page.waitForTimeout(300); // the last story opened is Still; a play class would have started by now
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});

// --- Button (AC4) ---

const button = (page: Page) => page.locator("#storybook-root button");
const countClicks = async (page: Page) => {
  await button(page).evaluate((b) => {
    b.dataset.clicks = "0";
    b.addEventListener("click", () => (b.dataset.clicks = String(Number(b.dataset.clicks) + 1)));
  });
  return () => button(page).getAttribute("data-clicks");
};

for (const scheme of SCHEMES) {
  test(`Button keyboard and visible focus, ${scheme}: Tab order, Enter, Space, ink outline`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await openStory(page, sb, "ui-button--default");
    await expect(button(page)).toHaveCount(1);
    // Neighbours on both sides: the button takes its place in document order.
    await button(page).evaluate((b) => {
      for (const [where, id] of [
        ["beforebegin", "before"],
        ["afterend", "after"],
      ] as const) {
        const n = document.createElement("button");
        n.id = id;
        n.textContent = id;
        b.insertAdjacentElement(where, n);
      }
    });
    const target = page.locator("#storybook-root button:not(#before):not(#after)");
    await page.locator("#before").focus();
    await page.keyboard.press("Tab");
    await expect(target).toBeFocused();
    const focus = await target.evaluate((b) => {
      const s = getComputedStyle(b);
      return { style: s.outlineStyle, width: parseFloat(s.outlineWidth), colour: s.outlineColor };
    });
    expect(focus.style).not.toBe("none");
    expect(focus.width).toBeGreaterThanOrEqual(2);
    expect(focus.colour).toBe(await resolved(page, "color", "--focus"));
    await page.keyboard.press("Tab");
    await expect(page.locator("#after")).toBeFocused();
    await page.keyboard.press("Shift+Tab");
    await expect(target).toBeFocused();
    expect(await target.evaluate((b: HTMLElement) => b.tabIndex)).toBe(0);

    await openStory(page, sb, "ui-button--default"); // fresh: no neighbours
    const clicks = await countClicks(page);
    await page.keyboard.press("Tab");
    await expect(button(page)).toBeFocused();
    await page.keyboard.press("Enter");
    expect(await clicks()).toBe("1");
    await page.keyboard.press("Space");
    expect(await clicks()).toBe("2");
  });
}

test("disabled Button: not reachable by Tab and never activates", async ({ page }) => {
  await openStory(page, sb, "ui-button--disabled");
  await expect(button(page)).toBeDisabled();
  const clicks = await countClicks(page);
  await page.keyboard.press("Tab");
  await expect(button(page)).not.toBeFocused();
  await button(page).click({ force: true });
  expect(await clicks()).toBe("0");
});

test("Button targets are at least 24x24 CSS px, and compact density is denser", async ({ page }) => {
  const heights: Record<string, number> = {};
  for (const name of ["default", "disabled", "focus", "long-text", "compact"]) {
    await openStory(page, sb, `ui-button--${name}`);
    const box = (await button(page).boundingBox())!;
    heights[name] = box.height;
    expect.soft(box.width, `${name} width`).toBeGreaterThanOrEqual(24);
    expect.soft(box.height, `${name} height`).toBeGreaterThanOrEqual(24);
  }
  await expect(page.locator('[data-density="compact"] button')).toHaveCount(1);
  expect(heights.compact).toBeLessThan(heights.default);
  // The shortest possible label must not shrink the target below 24px.
  await button(page).evaluate((b) => (b.textContent = "i"));
  const box = (await button(page).boundingBox())!;
  expect(box.width).toBeGreaterThanOrEqual(24);
  expect(box.height).toBeGreaterThanOrEqual(24);
});
