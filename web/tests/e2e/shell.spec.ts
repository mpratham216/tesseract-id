import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

for (const scheme of ["light", "dark"] as const) {
  test.describe(`${scheme} theme`, () => {
    test.use({ colorScheme: scheme });

    test("empty Tesseract page: title, one main landmark, 0 axe violations", async ({ page }) => {
      await page.goto("/");
      await expect(page).toHaveTitle(/Tesseract/);
      await expect(page.getByRole("main")).toHaveCount(1);
      await expect(page.getByRole("main")).toContainText("Tesseract");
      const result = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
        .analyze();
      expect(result.violations).toEqual([]);
    });
  });
}

test("light and dark themes render differently (prefers-color-scheme)", async ({ browser }) => {
  const bg: Record<string, string> = {};
  for (const scheme of ["light", "dark"] as const) {
    const ctx = await browser.newContext({ colorScheme: scheme });
    const page = await ctx.newPage();
    await page.goto("/");
    bg[scheme] = await page.evaluate(() => getComputedStyle(document.body).backgroundColor);
    await ctx.close();
  }
  expect(bg.light).not.toBe(bg.dark);
});
