import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page, type Request } from "@playwright/test";

// M1-S1a plan section 6, tests 11-13 (seam S3): the Connect form against a routed /api/connections.
// Interface for ui-dev: a `form` with an accessible name matching /pingone/i, holding exactly the fields
// "Region" (select, option values = the contract's regions), "Environment ID", "Client ID", "Client secret",
// a "Connect" button, and an `aria-live="polite"` element for the outcome. Not a second role="status":
// the echo specs need that role to stay unique on the page.

const SECRET = 'sentinel-S1a-not-a-secret-"\\&+=%<x>';
const MARKER = "S1a-not-a-secret";
const ENV = "00000000-0000-4000-8000-00000000051a";
const CLIENT = "synthetic-client.S1a";

const connected = {
  vendor: "PINGONE",
  environmentId: ENV,
  region: "NA",
  clientId: CLIENT,
  secretSetAt: "2026-03-04T09:05:59.987Z",
  lastCheck: { checkedAt: "2026-03-04T09:07:01Z", outcome: "TOKEN_ISSUED" },
};
const failures = {
  CREDENTIAL_REJECTED: /PingOne refused/i,
  PINGONE_UNAVAILABLE: /unavailable|could not (be )?reach/i,
  HOST_NOT_ALLOWED: /not allowed/i,
  UNEXPECTED_RESPONSE: /unexpected/i,
};
const generic = /error|failed|could not|couldn.t|unable|went wrong/i;
const replies = [
  { status: 200, body: connected, shows: /Secret set on/ },
  { status: 422, body: { outcome: "CREDENTIAL_REJECTED" }, shows: failures.CREDENTIAL_REJECTED },
  { status: 500, body: { detail: "synthetic-server-detail-7731" }, shows: generic },
];

const form = (page: Page) => page.getByRole("form", { name: /pingone/i });
const secret = (page: Page) => form(page).getByLabel("Client secret");
const outcome = (page: Page) => form(page).locator('[aria-live="polite"]');

const reply = (page: Page, status: number, body: object) =>
  page.route("**/api/connections/**", (route) =>
    route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) }),
  );

async function connect(page: Page) {
  await form(page).getByLabel("Region").selectOption("NA");
  await form(page).getByLabel("Environment ID").fill(ENV);
  await form(page).getByLabel("Client ID").fill(CLIENT);
  await secret(page).fill(SECRET);
  await form(page)
    .getByRole("button", { name: /^connect$/i })
    .click();
}

const axe = async (page: Page) =>
  expect(
    (await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze())
      .violations,
  ).toEqual([]);

test("Connect sends exactly one PUT and the secret goes nowhere else", async ({ page }) => {
  await reply(page, 200, connected);
  await page.goto("/");
  await page.waitForLoadState("networkidle");
  const sent: Request[] = [];
  page.on("request", (r) => sent.push(r));

  await connect(page);
  await expect(outcome(page)).toContainText("Secret set on");

  expect(sent.map((r) => `${r.method()} ${r.url().replace(new URL(page.url()).origin, "")}`)).toEqual([
    `PUT /api/connections/pingone/${ENV}`,
  ]);
  expect(sent[0].headers()["content-type"]).toMatch(/^application\/json(;|$)/i);
  expect(sent[0].postDataJSON()).toStrictEqual({ region: "NA", clientId: CLIENT, clientSecret: SECRET });
  expect(JSON.stringify(await sent[0].allHeaders())).not.toContain(MARKER);
  expect(page.url()).not.toContain(MARKER);
});

for (const { status, body, shows } of replies) {
  test(`after a ${status} the secret is cleared and kept nowhere in the browser`, async ({ page }) => {
    const messages: string[] = [];
    page.on("console", (m) => messages.push(m.text()));
    page.on("pageerror", (e) => messages.push(String(e)));
    await reply(page, status, body);
    await page.goto("/");
    await expect(secret(page)).toHaveAttribute("type", "password");
    await expect(secret(page)).toHaveAttribute("autocomplete", "off");

    await connect(page);
    await expect(outcome(page)).toContainText(shows);

    await expect(secret(page)).toHaveValue("");
    const kept = await page.evaluate(() =>
      [
        JSON.stringify({ ...localStorage }),
        JSON.stringify({ ...sessionStorage }),
        document.cookie,
        location.href,
      ].join("\n"),
    );
    expect(kept).not.toContain(MARKER);
    expect(await page.content()).not.toContain(MARKER);
    expect(messages.join("\n")).not.toContain(MARKER);
  });
}

test.describe("what the console shows", () => {
  // not UTC: a date formatted in local time would be wrong
  test.use({ timezoneId: "Asia/Kolkata" });

  test("a connection shows when the secret was set, in UTC, and the last test", async ({ page }) => {
    await reply(page, 200, connected);
    await page.goto("/");
    await connect(page);

    await expect(outcome(page)).toContainText("Secret set on 2026-03-04 09:05 UTC");
    await expect(outcome(page)).toContainText("Last connection test: PingOne issued a token");
    await axe(page);
  });

  for (const [code, text] of Object.entries(failures)) {
    test(`422 ${code} shows its own text`, async ({ page }) => {
      await reply(page, 422, { outcome: code });
      await page.goto("/");
      await connect(page);

      await expect(outcome(page)).toContainText(text);
      await expect(outcome(page)).not.toContainText("Secret set on");
      for (const other of Object.values(failures).filter((p) => p !== text))
        await expect(outcome(page)).not.toContainText(other);
      await axe(page);
    });
  }

  test("500 shows a generic error, never the server's text", async ({ page }) => {
    await reply(page, 500, replies[2].body);
    await page.goto("/");
    await connect(page);

    await expect(outcome(page)).toContainText(generic);
    await expect(page.getByText("synthetic-server-detail-7731")).toHaveCount(0);
    await axe(page);
  });
});

test("six fixed regions, and no field takes a host or URL", async ({ page }) => {
  await page.goto("/");
  const options = await form(page)
    .getByLabel("Region")
    .locator("option")
    .evaluateAll((all) => all.map((o) => [(o as HTMLOptionElement).value, o.textContent ?? ""]));
  const suffix = { NA: "com", CA: "ca", EU: "eu", AU: "com.au", SG: "sg", ASIA: "asia" };

  expect(options.map(([value]) => value)).toEqual(Object.keys(suffix));
  for (const [value, label] of options)
    expect(label.match(/\.[a-z]+(\.[a-z]+)?/)?.[0], value).toBe(`.${suffix[value as keyof typeof suffix]}`);
  // the four named fields and nothing else
  await expect(form(page).locator("input, select, textarea")).toHaveCount(4);
});
