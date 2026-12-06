// UI-3a (TES-27) AC1, AC5, D11: tokens as the browser computes them, and the built CSS.
import { existsSync, readFileSync } from "node:fs";
import { expect, test, type Page } from "@playwright/test";
import { colour, files, resolved, SCHEMES } from "../support/ui";

// [light, dark] from v3.css; the pass pair and risk-bg are direction B's (plan UI-3a).
const V3: Record<string, [string, string]> = {
  "--surface": ["#ffffff", "#141b21"],
  "--text": ["#14202a", "#e6edf1"],
  "--text-muted": ["#4c5b66", "#a5b4be"],
  "--line": ["#b9c4ca", "#3d4d58"],
  "--control": ["#6d7c86", "#7d8f9b"],
  "--accent": ["#14202a", "#e6edf1"],
  "--focus": ["#14202a", "#e6edf1"],
  "--verdict-fail": ["#b00020", "#ff8f98"],
  "--verdict-fail-bg": ["#fde8ea", "#3a1a20"],
  "--verdict-risk": ["#854800", "#f5b94d"],
  "--verdict-risk-bg": ["#fff1d6", "#35280f"],
  "--verdict-pass": ["#0b6b3a", "#6bd699"],
  "--verdict-pass-bg": ["#e0f4e8", "#12301f"],
};
const rgba = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).concat(255);

const open = async (page: Page, scheme: "light" | "dark") => {
  await page.emulateMedia({ colorScheme: scheme });
  await page.goto("/");
};

for (const [i, scheme] of SCHEMES.entries()) {
  test(`v3 token values, ${scheme}`, async ({ page }) => {
    await open(page, scheme);
    for (const [name, pair] of Object.entries(V3))
      expect.soft(await colour(page, name), name).toEqual(rgba(pair[i]));
    // --surface-sunken: 4% text mixed into surface (+-1 for rounding).
    const sunken = await colour(page, "--surface-sunken");
    expect(sunken, "--surface-sunken").not.toBeNull();
    const [surface, text] = [rgba(V3["--surface"][i]), rgba(V3["--text"][i])];
    surface.forEach((s, c) =>
      expect.soft(Math.abs(sunken![c] - (s * 0.96 + text[c] * 0.04)), `sunken[${c}]`).toBeLessThanOrEqual(1),
    );
    expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor)).toBe(
      await resolved(page, "background-color", "--surface"),
    );
  });
}

test("v3 sizes: radius 0, four type sizes, 4px unit", async ({ page }) => {
  await open(page, "light");
  const radius = await page.evaluate(() =>
    getComputedStyle(document.documentElement).getPropertyValue("--radius"),
  );
  expect(radius.trim(), "--radius").toMatch(/^0(px)?$/);
  const sizes = { "--t0": 12.5, "--t1": 14, "--t2": 17.5, "--t3": 27.34 };
  for (const [name, px] of Object.entries(sizes))
    expect.soft(parseFloat(await resolved(page, "font-size", name)), name).toBeCloseTo(px, 1);
  expect(await resolved(page, "width", "--u"), "--u").toBe("4px");
});

test("parity: every colour token declared in tokens.css has a light and a different dark value", async ({
  page,
}) => {
  expect(existsSync("src/styles/tokens.css"), "src/styles/tokens.css").toBe(true);
  const css = readFileSync("src/styles/tokens.css", "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
  const declared = [...new Set([...css.matchAll(/(--[\w-]+)\s*:/g)].map((m) => m[1]))];
  const values: Record<string, (number[] | null)[]> = {};
  const colours = new Set<string>(Object.keys(V3).concat("--surface-sunken"));
  for (const scheme of SCHEMES) {
    await open(page, scheme);
    for (const name of declared) {
      const isColour = await page.evaluate((n) => {
        const v = getComputedStyle(document.documentElement).getPropertyValue(n).trim();
        return v !== "" && CSS.supports("color", v);
      }, name);
      if (isColour) colours.add(name);
    }
    for (const name of colours) (values[name] ??= []).push(await colour(page, name));
  }
  for (const name of colours) {
    const [light, dark] = values[name];
    expect.soft(declared, `${name} is declared in tokens.css`).toContain(name);
    expect.soft(light, `${name} light`).not.toBeNull();
    expect.soft(dark, `${name} dark`).not.toBeNull();
    expect.soft(dark, `${name}: dark equals light`).not.toEqual(light);
  }
});

// Built CSS (the web server ran `pnpm build`).
const cssProblems = (css: string): string[] => {
  const code = css.replace(/\/\*[\s\S]*?\*\//g, "");
  const zero = /^(?:(?:0(?:px|rem|em|%)?|var\(--radius\)|inherit|initial|unset|\/)\s*)+(?:!important)?$/;
  return [
    ...[...code.matchAll(/(border(?:-[a-z]+)*-radius)\s*:\s*([^;}]+)/g)]
      .filter((m) => !zero.test(m[2].trim()))
      .map((m) => `${m[1]}: ${m[2]}`),
    ...(code.match(/#4a3fa8|#b3a9ff|rgb\(\s*74[ ,]+63[ ,]+168|rgb\(\s*179[ ,]+169[ ,]+255/gi) ?? []),
    // Remote or data: assets (the CSP blocks data: fonts and images too).
    ...(code.match(/url\(\s*["']?\s*(?:https?:|\/\/|data:)[^)]{0,80}/gi) ?? []),
    ...(code.match(/@import\s+(?:url\()?\s*["']?\s*(?:https?:|\/\/)[^;]*/gi) ?? []),
  ];
};

test("control: the built-CSS check catches radius, violet and remote assets", () => {
  for (const bad of [
    "a{border-radius:4px}",
    "a{border-top-left-radius:.25rem}",
    "a{border-radius:0 0 2px}",
    "a{border-radius:var(--rad)}",
    "a{color:#4A3FA8}",
    "a{color:#b3a9ff}",
    "@font-face{src:url(https://fonts.example/a.woff2)}",
    'a{background:url("//cdn.example/i.svg")}',
    "a{background:url(data:image/svg+xml,x)}",
    '@import "https://fonts.example/css";',
  ])
    expect.soft(cssProblems(bad), bad).not.toEqual([]);
  const ok = "a{border-radius:0}b{border-radius:var(--radius)!important}@font-face{src:url(/assets/a.woff2)}";
  expect(cssProblems(ok)).toEqual([]);
});

test("built CSS: ships the tokens, square corners, no violet, fonts and icons self-hosted", () => {
  const css = files("dist")
    .filter((f) => f.endsWith(".css"))
    .map((f) => readFileSync(f, "utf8"))
    .join("\n");
  expect(css, "tokens are not in the built CSS").toContain("--verdict-fail");
  expect(cssProblems(css)).toEqual([]);
  expect(readFileSync("dist/index.html", "utf8")).not.toMatch(/<link[^>]+href=["'](?:https?:)?\/\//i);
});
