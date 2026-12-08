// UI-3f (TES-32) AC6: the favicon file, its link, and that it reads on light and dark.
import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

test("/favicon.svg is served as image/svg+xml with no script, style, style= or data:", async ({
  request,
}) => {
  const res = await request.get("/favicon.svg");
  expect(res.status()).toBe(200);
  expect(res.headers()["content-type"]).toMatch(/^image\/svg\+xml/);
  const svg = await res.text();
  expect(svg).toContain('viewBox="-64 -64 128 128"');
  for (const forbidden of [/<script/i, /<style/i, /\sstyle\s*=/i, /data:/i, /\son\w+\s*=/i])
    expect.soft(svg, String(forbidden)).not.toMatch(forbidden);
  // Nothing outside the file: references are fragments only.
  expect.soft(svg.match(/(?:href\s*=\s*["']|url\(\s*["']?)(?![#"'])[^"')]*/gi) ?? []).toEqual([]);
});

test("index.html links the SVG favicon", () => {
  const links = readFileSync("dist/index.html", "utf8").match(/<link\b[^>]*>/gi) ?? [];
  const icons = links.filter((l) => /rel=["']icon["']/i.test(l));
  expect(icons).toHaveLength(1);
  expect(icons[0]).toContain('href="/favicon.svg"');
});

test("opened directly under the page CSP: it renders with 0 violations", async ({ page }) => {
  const violations: string[] = [];
  page.on("console", (m) => {
    if (/content security policy/i.test(m.text())) violations.push(m.text());
  });
  const res = await page.goto("/favicon.svg");
  expect(res!.headers()["content-type"]).toMatch(/^image\/svg\+xml/);
  expect(res!.headers()["content-security-policy"]).toBeTruthy();
  await expect(page.locator("svg").first()).toBeVisible();
  expect(violations).toEqual([]);
});

// r16 --bg, light and dark. "Reads": a round mark with enough of its pixels at 3:1 against the background.
for (const size of [16, 32]) {
  for (const bg of ["#f6f6f5", "#121213"]) {
    test(`favicon reads at ${size}px on ${bg}`, async ({ page }) => {
      await page.goto("/");
      const got = await page.evaluate(
        async ([px, colour]) => {
          const img = new Image();
          img.src = "/favicon.svg";
          await img.decode();
          const canvas = document.createElement("canvas");
          canvas.width = canvas.height = Number(px);
          const ctx = canvas.getContext("2d")!;
          ctx.fillStyle = String(colour);
          ctx.fillRect(0, 0, Number(px), Number(px));
          const luminance = (d: Uint8ClampedArray, i: number) => {
            const lin = (c: number) =>
              c / 255 <= 0.04045 ? c / 255 / 12.92 : ((c / 255 + 0.055) / 1.055) ** 2.4;
            return 0.2126 * lin(d[i]) + 0.7152 * lin(d[i + 1]) + 0.0722 * lin(d[i + 2]);
          };
          const back = luminance(ctx.getImageData(0, 0, 1, 1).data, 0);
          ctx.drawImage(img, 0, 0, Number(px), Number(px));
          const data = ctx.getImageData(0, 0, Number(px), Number(px)).data;
          let strong = 0;
          for (let i = 0; i < data.length; i += 4) {
            const [hi, lo] = [luminance(data, i), back].sort((a, b) => b - a);
            if ((hi + 0.05) / (lo + 0.05) >= 3) strong++;
          }
          return { corner: Math.abs(luminance(data, 0) - back), strong: strong / (data.length / 4) };
        },
        [size, bg] as const,
      );
      expect(got.corner, "the corner is background: the mark is round").toBeLessThan(0.01);
      expect(got.strong, "share of pixels at 3:1").toBeGreaterThan(0.04);
    });
  }
}
