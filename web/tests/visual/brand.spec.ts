import { expect, test } from "@playwright/test";
import { SCHEMES } from "../support/ui";

// UI-3f (TES-32) baselines: the header on its final frame, and the favicon at its two sizes.
// As for shell.spec.ts, baselines come only from the pinned Linux image's output; QA owns them.
test.beforeAll(() => {
  expect(process.platform, "visual tests run only in the pinned Linux image").toBe("linux");
});

for (const scheme of SCHEMES) {
  for (const width of [1440, 390]) {
    test(`header final frame, ${width}px, ${scheme}`, async ({ page }) => {
      await page.setViewportSize({ width, height: 800 });
      // Not reduced motion: that may hide the Pause button. Saved "off" gives the same final frame.
      await page.emulateMedia({ colorScheme: scheme });
      await page.addInitScript(() => localStorage.setItem("motion", "off"));
      await page.goto("/");
      await expect(page.getByRole("img", { name: "Tesseract ID", exact: true })).toBeVisible();
      await page.evaluate(() => document.fonts.ready);
      await expect(page.getByRole("banner")).toHaveScreenshot(`header-${width}-${scheme}.png`, {
        maxDiffPixels: 0,
      });
    });
  }
}

// r16 --bg values: the favicon file has no theme of its own, only the tab strip behind it changes.
for (const [name, bg] of [
  ["light", "#f6f6f5"],
  ["dark", "#121213"],
]) {
  for (const size of [16, 32]) {
    test(`favicon ${size}px on ${name}`, async ({ page }) => {
      await page.goto("/");
      await page.evaluate(
        async ([px, colour]) => {
          const box = document.createElement("div");
          box.id = "favicon-box";
          // CSSOM, not a style attribute in HTML: the CSP allows it.
          box.style.display = "inline-block";
          box.style.padding = "4px";
          box.style.lineHeight = "0";
          box.style.background = String(colour);
          const img = new Image(Number(px), Number(px));
          img.src = "/favicon.svg";
          box.append(img);
          document.body.replaceChildren(box);
          await img.decode();
        },
        [size, bg] as const,
      );
      await expect(page.locator("#favicon-box")).toHaveScreenshot(`favicon-${size}-${name}.png`, {
        maxDiffPixels: 0,
      });
    });
  }
}
