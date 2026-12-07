import { defineConfig } from "@playwright/test";

// Interface for ui-dev: run from web/ as `playwright test -c tests/playwright.config.ts`.
// Base URL defaults to the production build served by `pnpm preview` (UI-5 re-targets it by env var).
const baseURL = process.env.TESSERACT_WEB_BASE_URL ?? "http://127.0.0.1:4173";

export default defineConfig({
  testDir: ".",
  testMatch: "**/*.spec.ts",
  testIgnore: ["visual/**", "stack/**"], // stack/** needs the compose stack: `pnpm test:stack`
  fullyParallel: true,
  forbidOnly: true,
  retries: 0,
  reporter: [["list"]],
  use: { baseURL },
  webServer: process.env.TESSERACT_WEB_BASE_URL
    ? undefined
    : {
        command: "pnpm build && pnpm preview --host 127.0.0.1 --port 4173 --strictPort",
        url: baseURL,
        timeout: 180_000,
        reuseExistingServer: false,
      },
});
