import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { expect, test, type Page } from "@playwright/test";

// VS-A1 plan section 6, tests 12-14 (seam S5): the console page against a routed /api/verifications.
// Interface for ui-dev, chosen from the plan (section 4, EchoPage): one `input[type=file]`, a button whose
// name matches /send/i, a status region (role "status", aria-live) for loading and errors, and a table
// whose rows read "<entity type> <count>" in the order of the response, next to the `irVersion` text.

const repo = (path: string) => fileURLToPath(new URL(`../../../${path}`, import.meta.url));
const golden = (name: string) => repo(`contracts/ir/v0/golden/${name}`);
const invalid = (name: string) => repo(`contracts/ir/v0/invalid/${name}`);

// Not alphabetical, and with numbers no real snapshot would give: the page must show them as returned.
const routed = {
  counts: { user: 1234567, caPolicy: 9, group: 0 },
  irVersion: "0.1",
};
const routedBody = JSON.stringify(routed);

const status = (page: Page) => page.getByRole("status");
const send = (page: Page) => page.getByRole("button", { name: /send/i });

test("Send posts the file's bytes unchanged, always as application/json", async ({ page }) => {
  // duplicate-key.json would be merged by JSON.parse + stringify: only raw bytes arrive intact.
  for (const file of [golden("snapshot-full.json"), invalid("duplicate-key.json")]) {
    const posted = page.waitForRequest((r) => r.url().endsWith("/api/verifications"));
    await page.route("**/api/verifications", (route) =>
      route.fulfill({ status: 200, contentType: "application/json", body: routedBody }),
    );
    await page.goto("/");
    await page.locator('input[type="file"]').setInputFiles(file);
    await send(page).click();
    const request = await posted;

    expect(request.method()).toBe("POST");
    expect(request.headers()["content-type"]).toMatch(/^application\/json(;|$)/i);
    expect(request.postDataBuffer()!.equals(readFileSync(file))).toBe(true);
    await page.unroute("**/api/verifications");
  }
});

test("while the reply is pending the page shows loading and disables Send; then the echo, verbatim", async ({
  page,
}) => {
  let release!: () => void;
  const gate = new Promise<void>((resolve) => (release = resolve));
  await page.route("**/api/verifications", async (route) => {
    await gate;
    await route.fulfill({ status: 200, contentType: "application/json", body: routedBody });
  });
  await page.goto("/");
  await page.locator('input[type="file"]').setInputFiles(golden("snapshot-minimal.json"));
  await send(page).click();

  await expect(status(page)).toContainText(/sending|loading|working|waiting/i);
  await expect(send(page)).toBeDisabled();
  await expect(page.getByRole("table")).toHaveCount(0);

  release();

  await expect(page.getByText(routed.irVersion, { exact: true })).toBeVisible();
  const rows = Object.entries(routed.counts);
  for (const [name, count] of rows) {
    await expect(page.getByRole("row", { name: new RegExp(`^${name} ${count}$`) }), name).toBeVisible();
  }
  // response order, not sorted and not summed
  const text = await page.getByRole("main").innerText();
  const at = rows.map(([name]) => text.indexOf(name));
  expect(at).toEqual([...at].sort((a, b) => a - b));
  expect(at.every((i) => i >= 0)).toBe(true);
  await expect(send(page)).toBeEnabled();
});

for (const failure of [500, 413]) {
  test(`a routed ${failure} shows a generic error and no echo`, async ({ page }) => {
    const marker = "synthetic-server-detail-7731";
    await page.route("**/api/verifications", (route) =>
      route.fulfill({ status: failure, contentType: "text/plain", body: marker }),
    );
    await page.goto("/");
    await page.locator('input[type="file"]').setInputFiles(golden("snapshot-minimal.json"));
    await send(page).click();

    await expect(status(page)).toContainText(/error|failed|could not|couldn.t|unable|went wrong/i);
    await expect(page.getByText(marker)).toHaveCount(0); // generic text only (A3 refines it)
    await expect(page.getByRole("table")).toHaveCount(0);
    await expect(send(page)).toBeEnabled();
  });
}
