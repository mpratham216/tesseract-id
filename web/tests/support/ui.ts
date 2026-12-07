// Shared helpers for the UI-3a specs (run from web/).
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, type Page } from "@playwright/test";

// Plan section 6 "Required Storybook stories" (UI-3a and UI-3f rows). Meta title "UI/<Component>".
export const REQUIRED: Record<string, string[]> = {
  button: ["default", "disabled", "focus", "compact", "long-text"],
  badge: ["default", "empty", "long-text"],
  panel: ["default", "empty", "long-text"],
  verdictbadge: ["pass", "fail", "risk", "unknown"],
  logo: ["mark-and-name", "mark-only", "still"],
};
export const STORY_IDS = Object.entries(REQUIRED).flatMap(([c, names]) => names.map((n) => `ui-${c}--${n}`));
export const SCHEMES = ["light", "dark"] as const;

/** Every file under `dir`, recursively, with "/" separators; empty when it does not exist. */
export const files = (dir: string): string[] =>
  existsSync(dir)
    ? readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
        e.isDirectory() ? files(`${dir}/${e.name}`) : [`${dir}/${e.name}`],
      )
    : [];

const ORIGIN = "http://storybook.test";
let built: string | undefined;

/** Builds Storybook once per worker, outside the tree (config.spec.ts builds into storybook-static in parallel). */
export function buildStorybook(): string {
  if (built) return built;
  const out = mkdtempSync(join(tmpdir(), "tesseract-sb-"));
  const r = spawnSync(`pnpm exec storybook build --disable-telemetry -o "${out}"`, {
    shell: true,
    encoding: "utf8",
    timeout: 240_000,
  });
  expect(r.status, r.stdout + r.stderr).toBe(0);
  return (built = out);
}

export const storyIndex = (dir: string): string[] =>
  Object.keys(JSON.parse(readFileSync(join(dir, "index.json"), "utf8")).entries);

/** Serves the built Storybook from disk (no server) and opens one story in the preview iframe. */
export async function openStory(page: Page, dir: string, id: string) {
  expect(storyIndex(dir), `required story ${id} is missing from index.json`).toContain(id);
  await page.route(`${ORIGIN}/**`, (route) => {
    const path = join(dir, decodeURIComponent(new URL(route.request().url()).pathname));
    return existsSync(path) ? route.fulfill({ path }) : route.fulfill({ status: 404, body: "" });
  });
  await page.goto(`${ORIGIN}/iframe.html?id=${id}&viewMode=story`);
  await expect(page.locator("body")).toHaveClass(/sb-show-main/);
  // The class appears before the story renders; wait for the render (and any play function) to end,
  // or axe and the shape checks could pass on an empty root. Storybook 10.6 internal.
  await page.waitForFunction(() => {
    type Preview = { __STORYBOOK_PREVIEW__?: { currentRender?: { phase?: string } } };
    const phase = (window as unknown as Preview).__STORYBOOK_PREVIEW__?.currentRender?.phase;
    return phase === "completed" || phase === "finished";
  });
  await page.evaluate(() => document.fonts.ready);
}

/** A colour token as [r, g, b, a] in the page's current theme; null when the token is not defined. */
export const colour = (page: Page, token: string) =>
  page.evaluate((name) => {
    const el = document.body.appendChild(document.createElement("div"));
    el.style.color = `var(${name})`;
    const style = getComputedStyle(el);
    const defined = style.getPropertyValue(name).trim() !== "";
    const ctx = document.createElement("canvas").getContext("2d")!;
    ctx.fillStyle = style.color; // canvas also normalises color(srgb ...) from color-mix()
    ctx.fillRect(0, 0, 1, 1);
    el.remove();
    return defined ? Array.from(ctx.getImageData(0, 0, 1, 1).data) : null;
  }, token);

/** What the browser computes for `property: var(token)`. */
export const resolved = (page: Page, property: string, token: string) =>
  page.evaluate(
    ([p, name]) => {
      const el = document.body.appendChild(document.createElement("div"));
      el.style.setProperty(p, `var(${name})`);
      const value = getComputedStyle(el).getPropertyValue(p);
      el.remove();
      return value;
    },
    [property, token],
  );
