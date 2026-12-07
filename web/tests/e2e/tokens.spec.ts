// UI-3a (TES-27) AC1, AC5, D11 and UI-3f (TES-32) AC1: tokens as the browser computes them, and the built CSS.
import { existsSync, readFileSync } from "node:fs";
import { expect, test, type Page } from "@playwright/test";
import { colour, files, resolved, SCHEMES } from "../support/ui";

// [light, dark] from design/TOKENS-r16.md (90f61c5); --surface-sunken is r16's --sunken.
const R16: Record<string, [string, string]> = {
  "--bg": ["#f6f6f5", "#121213"],
  "--surface": ["#ffffff", "#1a1a1b"],
  "--surface-sunken": ["#efefee", "#0d0d0e"],
  "--text": ["#1d1d1f", "#ededec"],
  "--text-muted": ["#55555a", "#a9a9ad"],
  "--line": ["#d4d4d6", "#3a3a3d"],
  "--control": ["#76767b", "#8a8a90"],
  "--focus": ["#1d1d1f", "#ededec"],
  "--mark-edge": ["#1d1d1f", "#d6d4d0"],
  "--verdict-fail": ["#a3191f", "#ff9a8f"],
  "--verdict-fail-bg": ["#fbeceb", "#2e1a19"],
  "--verdict-risk": ["#8a4b00", "#f3bd5a"],
  "--verdict-risk-bg": ["#fbf1e3", "#2b2316"],
  "--verdict-pass": ["#1d6b3c", "#7dd8a0"],
  "--verdict-pass-bg": ["#e9f3ec", "#17261c"],
};
// The one warm accent: the same in both themes, only inside the mark and favicon.
const ACCENT: Record<string, string> = {
  "--accent-sky": "#fff6e4",
  "--accent-gold": "#f2d29c",
  "--accent-lamp": "#d99a4e",
};
const rgba = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).concat(255);

const css = (hex: string) => `rgb(${rgba(hex).slice(0, 3).join(", ")})`;
const luminance = ([r, g, b]: number[]) => {
  const lin = (c: number) => (c / 255 <= 0.04045 ? c / 255 / 12.92 : ((c / 255 + 0.055) / 1.055) ** 2.4);
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
};

const open = async (page: Page, scheme: "light" | "dark") => {
  await page.emulateMedia({ colorScheme: scheme });
  await page.goto("/");
};

for (const [i, scheme] of SCHEMES.entries()) {
  test(`r16 token values, ${scheme}; no --accent; page background is --bg`, async ({ page }) => {
    await open(page, scheme);
    for (const [name, pair] of Object.entries(R16))
      expect.soft(await colour(page, name), name).toEqual(rgba(pair[i]));
    for (const [name, hex] of Object.entries(ACCENT))
      expect.soft(await colour(page, name), name).toEqual(rgba(hex));
    expect.soft(await colour(page, "--accent"), "the ink --accent is removed").toBeNull();
    expect.soft(await colour(page, "--hero"), "--hero waits for UI-3g").toBeNull();
    expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor)).toBe(
      css(R16["--bg"][i]),
    );
  });

  test(`r16 contrast pairs, ${scheme}: text 4.5:1, controls and mark edge 3:1`, async ({ page }) => {
    await open(page, scheme);
    const ratio = async (fg: string, bg: string) => {
      const [a, b] = [await colour(page, fg), await colour(page, bg)];
      expect(a, fg).not.toBeNull();
      expect(b, bg).not.toBeNull();
      const [hi, lo] = [luminance(a!), luminance(b!)].sort((x, y) => y - x);
      return (hi + 0.05) / (lo + 0.05);
    };
    for (const fg of ["--text", "--text-muted"])
      for (const bg of ["--bg", "--surface", "--surface-sunken"])
        expect.soft(await ratio(fg, bg), `${fg} on ${bg}`).toBeGreaterThanOrEqual(4.5);
    for (const fg of ["--control", "--mark-edge"])
      expect.soft(await ratio(fg, "--bg"), `${fg} on --bg`).toBeGreaterThanOrEqual(3);
  });

  test(`warm accent, ${scheme}: inside the header mark, and nowhere outside the logo`, async ({ page }) => {
    await open(page, scheme);
    const logo = page.getByRole("banner").getByRole("img", { name: "Tesseract ID", exact: true });
    await expect(logo).toBeVisible();
    const accents = Object.values(ACCENT).map(css);
    const used = await page.evaluate((wanted) => {
      const paints = ["color", "background-color", "outline-color", "fill", "stroke", "stop-color"].concat(
        ["top", "right", "bottom", "left"].map((side) => `border-${side}-color`),
      );
      const found = { inside: [] as string[], outside: [] as string[] };
      for (const el of document.body.querySelectorAll("*")) {
        const style = getComputedStyle(el);
        for (const p of paints) {
          const value = style.getPropertyValue(p);
          if (wanted.includes(value))
            (el.closest('[role="img"]') ? found.inside : found.outside).push(`${el.tagName} ${p} ${value}`);
        }
      }
      return found;
    }, accents);
    expect(used.outside, "accent used outside the logo").toEqual([]);
    expect(used.inside.join(), "the mark's light is the lamp accent").toContain(css(ACCENT["--accent-lamp"]));
  });
}

test("only the tokens file, logo.tsx and logo.css mention the warm accent", () => {
  const allowed = ["src/styles/tokens.css", "src/styles/logo.css", "src/components/ui/logo.tsx"];
  const users = files("src").filter((f) => readFileSync(f, "utf8").includes("--accent-"));
  expect(users, "no file defines the accent yet").toContain("src/styles/tokens.css");
  expect(users.filter((f) => !allowed.includes(f))).toEqual([]);
});

test("sizes: radius 0, four type sizes, 4px unit", async ({ page }) => {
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

test("parity: every colour token has a light and a different dark value (the accent: the same one)", async ({
  page,
}) => {
  expect(existsSync("src/styles/tokens.css"), "src/styles/tokens.css").toBe(true);
  const css = readFileSync("src/styles/tokens.css", "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
  const declared = [...new Set([...css.matchAll(/(--[\w-]+)\s*:/g)].map((m) => m[1]))];
  const values: Record<string, (number[] | null)[]> = {};
  const colours = new Set<string>(Object.keys(R16).concat(Object.keys(ACCENT)));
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
    if (name in ACCENT) expect.soft(dark, `${name}: one value for both themes`).toEqual(light);
    else expect.soft(dark, `${name}: dark equals light`).not.toEqual(light);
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
    // The themes stay a media query (UI-3a): no light-dark() in the build.
    ...(code.match(/light-dark\(/gi) ?? []),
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
    "a{color:light-dark(red,blue)}",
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
