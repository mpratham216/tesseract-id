import { defineConfig } from "@playwright/test";

// Interface for the stack job: run from web/ as `playwright test -c tests/playwright.stack.config.ts`
// (`pnpm test:stack`). Needs the compose stack up (platform on 127.0.0.1:8080, engine behind it);
// `vite preview` proxies /api to TESSERACT_PLATFORM_URL (default http://localhost:8080).
// Env TESSERACT_WEB_BASE_URL overrides the base URL and skips the built-in web server.
const baseURL = process.env.TESSERACT_WEB_BASE_URL ?? "http://127.0.0.1:4173";

export default defineConfig({
  testDir: "./stack",
  testMatch: "**/*.spec.ts",
  fullyParallel: false,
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
        reuseExistingServer: true,
      },
});
