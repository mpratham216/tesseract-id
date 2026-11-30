# web/tests (QA-owned): interface for ui-dev (UI-2a)

Run from `web/`. Do not edit this folder (only an `import` line may move).

- `package.json` scripts: `format:check`, `lint`, `typecheck`, `build`, `preview`, `storybook:build`,
  `test:e2e` = `playwright test -c tests/playwright.config.ts`.
- `pnpm preview` serves `dist/` on **127.0.0.1:4173** (`--strictPort`) and sends the exact CSP of plan section 5 as a response header (`preview.headers` in `vite.config.ts`).
- Env `TESSERACT_WEB_BASE_URL` overrides the base URL and skips the built-in web server (UI-5 re-targets with it).
- Exact-pinned devDependencies needed: `@playwright/test`, `@axe-core/playwright`.
- Themes follow `prefers-color-scheme`; `body` background differs between light and dark.
- Page: `<title>` contains "Tesseract"; exactly one `main` landmark containing "Tesseract".
- Files: `pnpm-workspace.yaml` with `minimumReleaseAge: 10080`, `trustPolicy: no-downgrade` and an `allowBuilds` map with no entry set to `true` (and never `dangerouslyAllowAllBuilds: true`); `tsconfig.json` with `"strict": true`; `.storybook/main.ts` with `disableTelemetry: true`; TypeScript 6.0.x; `pnpm-lock.yaml`.
- ESLint (flat config) must error on `dangerouslySetInnerHTML` and on `https://` imports for `.ts/.tsx`, including `tests/config/controls/*` when run with `--no-ignore`. `pnpm lint`, `typecheck` and `format:check` must exclude `tests/config/controls/` (those files fail on purpose).
