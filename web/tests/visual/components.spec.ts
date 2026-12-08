import { expect, test } from "@playwright/test";
import { buildStorybook, openStory, SCHEMES, STORY_IDS } from "../support/ui";

// UI-3a visual baselines: every required story in both themes. As for shell.spec.ts,
// baselines come only from the pinned Linux image's output; QA owns them.
test.describe.configure({ mode: "default" });
let sb: string;
test.beforeAll(() => {
  expect(process.platform, "visual tests run only in the pinned Linux image").toBe("linux");
  test.setTimeout(300_000);
  sb = buildStorybook();
});

for (const scheme of SCHEMES) {
  test(`${scheme} theme: every component story matches its baseline`, async ({ page }) => {
    test.setTimeout(300_000);
    await page.setViewportSize({ width: 640, height: 400 });
    await page.emulateMedia({ colorScheme: scheme, reducedMotion: "reduce" });
    for (const id of STORY_IDS.filter((s) => !s.startsWith("ui-logo"))) {
      await openStory(page, sb, id);
      // Soft: one run writes (or diffs) every story's PNG into the CI artifact.
      await expect.soft(page).toHaveScreenshot(`${id}-${scheme}.png`, { fullPage: true, maxDiffPixels: 0 });
    }
  });
}
