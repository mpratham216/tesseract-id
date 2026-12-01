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

## UI-2b (CI)

- `package.json` script `test:visual` = `playwright test -c tests/playwright.visual.config.ts`. It runs only in the pinned Linux Playwright image (`mcr.microsoft.com/playwright:v1.65.1...@sha256:...`).
- Baselines live in `tests/visual/__screenshots__/shell.spec.ts/`. The shell PNGs are committed, taken from that image (CI run 46613847620; retaken once the UI-3a tokens landed). A first run writes the two shell PNGs there (never commit Windows ones). CI must not pass `--update-snapshots`.
- Budget: `python3 scripts/web_dep_budget.py <lockfile>` (repo root, stdlib only) counts the distinct packages reachable from the `.` importer's `dependencies` and `optionalDependencies` through `snapshots` (baseline 16). Exit 0 and print the count when within it; exit 1 and print count and baseline when over; non-zero when the lockfile is missing or unreadable.

## UI-3a (tokens, status components, stories)

- `src/styles/tokens.css`, loaded by the app and by `.storybook/preview.ts`; `body` background is `var(--surface)` in both. Themes follow `prefers-color-scheme`.
- Tokens: `--surface --surface-sunken --text --text-muted --line --control --accent --focus`, `--verdict-{pass,fail,risk}`, `--verdict-{pass,fail,risk}-bg`; `--radius` (0); type sizes `--t0` to `--t3`; unit `--u` (4px). Every colour token declared in that file differs between light and dark.
- Files `src/components/ui/{button,badge,verdict-badge,panel}.tsx`, `.stories.tsx` beside each. Meta titles `UI/Button`, `UI/Badge`, `UI/VerdictBadge`, `UI/Panel`; required story ids are in `tests/support/ui.ts` (export `LongText` gives `long-text`). Each Button story renders exactly one button.
- `verdict-badge.tsx` exports `VerdictBadge` with prop `verdict`. Only the exact strings PASS, FAIL, RISK are recognised; anything else renders UNKNOWN. Root element: `data-verdict` (the shown word), text is only that word, one `svg aria-hidden="true"` (a different shape per verdict), `color` and `background-color` are the verdict tokens.
- Button renders one native `button`; keyboard focus is an `outline` of at least 2px in `--focus`. The Compact story wraps it in `data-density="compact"` and is shorter than Default. LongText stories have at least 60 characters. Panel renders a `section`. No radius and no box-shadow.
- ESLint errors, with "colour" or "color" in the message, on raw colours in `src/components/**` (controls: `tests/config/controls/raw-colour/`). The HTML-sink and remote-import bans must still apply there.
- Script `test:stories` (ui-dev's). Visual baselines `tests/visual/__screenshots__/components.spec.ts/<story-id>-<scheme>.png`: committed, taken from the CI image's artifact (run 46613847620). The shell baselines were retaken with them.
