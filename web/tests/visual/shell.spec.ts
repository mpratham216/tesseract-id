import { existsSync } from "node:fs";
import { expect, test } from "@playwright/test";

// Baselines (__screenshots__/) come only from the pinned Linux image's output; QA owns them.
// Refuse other systems: a first run there would write a baseline.
test.beforeAll(() => {
  expect(process.platform, "visual tests run only in the pinned Linux image").toBe("linux");
});

for (const scheme of ["light", "dark"] as const) {
  test.describe(`${scheme} theme`, () => {
    test.use({ colorScheme: scheme, viewport: { width: 1280, height: 800 } });
    const shot = `shell-${scheme}.png`;
    const options = { fullPage: true, maxDiffPixels: 0 };

    test("shell matches the baseline", async ({ page }) => {
      await page.goto("/");
      await expect(page.getByRole("main")).toContainText("Tesseract");
      await expect(page).toHaveScreenshot(shot, options);
    });

    test("control: a deliberate visible change fails against the baseline", async ({ page }, testInfo) => {
      // An update run would save the changed page as the baseline.
      test.skip(
        ["all", "changed"].includes(testInfo.config.updateSnapshots),
        "never update from the control",
      );
      // Without a baseline, toHaveScreenshot would write the changed page as one.
      expect(
        existsSync(testInfo.snapshotPath(shot, { kind: "screenshot" })),
        `missing baseline ${shot}`,
      ).toBe(true);
      await page.goto("/");
      // One extra character. Changed through the DOM: the CSP blocks injected style tags.
      await page.getByRole("heading", { level: 1 }).evaluate((h) => (h.textContent += "."));
      await expect(expect(page).toHaveScreenshot(shot, { ...options, timeout: 3000 })).rejects.toThrow(
        /pixels[\s\S]*are different/,
      );
    });
  });
}
