// UI-3a (TES-27) AC1: components contain no raw colours; the gate script exists.
import { readdirSync, readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import { ESLint } from "eslint";
import { files } from "../support/ui";

const dir = "tests/config/controls/raw-colour";
const AS = "src/components/ui/zz-lint-control.tsx"; // never written to disk
const errors = async (code: string) => {
  const [result] = await new ESLint().lintText(code, { filePath: AS });
  return result.messages.filter((m) => m.severity === 2).map((m) => `${m.ruleId}: ${m.message}`);
};

test("scripts: test:stories exists and `lint` still runs eslint over everything", () => {
  const s = JSON.parse(readFileSync("package.json", "utf8")).scripts;
  expect(s["test:stories"], "script test:stories").toBeTruthy();
  expect(s.lint).toBe("eslint .");
});

test("raw-colour lint control: a component with a raw colour fails lint, the token twin passes", async () => {
  const controls = readdirSync(dir).sort();
  expect(controls.length).toBeGreaterThanOrEqual(10);
  for (const f of controls) {
    const found = await errors(readFileSync(`${dir}/${f}`, "utf8"));
    if (f === "clean.tsx") expect.soft(found, f).toEqual([]);
    // The message must name the colour, so an unrelated error cannot satisfy the control.
    else expect.soft(found.join("\n"), f).toMatch(/colou?r/i);
  }
});

test("the HTML-sink and remote-import bans still apply inside src/components", async () => {
  // A per-folder `no-restricted-syntax` override replaces the whole list; it must not drop these.
  for (const f of ["control-dangerous-html.tsx", "control-remote-import.ts"]) {
    const found = await errors(readFileSync(`tests/config/controls/${f}`, "utf8"));
    expect(found.join("\n"), f).toContain("no-restricted-syntax");
  }
});

// Lint does not read CSS, so stylesheets (and anything else beside the components) are scanned too.
test("no raw colour in any file under src/components", () => {
  const sources = files("src/components").filter((f) => !f.endsWith(".stories.tsx"));
  expect(sources.length, "src/components is empty").toBeGreaterThan(0);
  const raw =
    /#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})(?![\w-])|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(/gi;
  for (const f of sources) expect.soft(readFileSync(f, "utf8").match(raw) ?? [], f).toEqual([]);
});

test("the UI-3a component files, their stories and tokens.css exist", () => {
  const have = files("src");
  const names = ["button", "badge", "verdict-badge", "panel"];
  const want = names.flatMap((n) => [`src/components/ui/${n}.tsx`, `src/components/ui/${n}.stories.tsx`]);
  for (const f of [...want, "src/styles/tokens.css"]) expect.soft(have, f).toContain(f);
});
