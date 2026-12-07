import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test } from "@playwright/test";

// VS-A1 plan section 6, test 1 (seam S1): the tracer bullet.
// Browser on `vite preview` (proxying /api) -> real platform -> real engine (compose stack).
// Runs only through `pnpm test:stack` (tests/playwright.stack.config.ts).

const golden = (name: string) =>
  fileURLToPath(new URL(`../../../contracts/ir/v0/golden/${name}`, import.meta.url));

test("a full snapshot picked in the console comes back as the golden echo", async ({ page }) => {
  const expected = JSON.parse(readFileSync(golden("echo-full.json"), "utf8")) as {
    irVersion: string;
    counts: Record<string, number>;
  };
  expect(Object.keys(expected.counts)).toHaveLength(11);

  await page.goto("/");
  await page.locator('input[type="file"]').setInputFiles(golden("snapshot-full.json"));
  await page.getByRole("button", { name: /send/i }).click();

  await expect(page.getByText(expected.irVersion, { exact: true })).toBeVisible();
  for (const [name, count] of Object.entries(expected.counts)) {
    await expect(page.getByRole("row", { name: new RegExp(`^${name} ${count}$`) }), name).toBeVisible();
  }
});
