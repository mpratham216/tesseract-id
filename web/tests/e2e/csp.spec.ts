import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const CSP =
  "default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; connect-src 'self'";

type W = { __csp?: string[] };

const record = () => {
  (window as unknown as W).__csp = [];
  document.addEventListener("securitypolicyviolation", (e) =>
    (window as unknown as W).__csp!.push(e.violatedDirective),
  );
};

test("production build sends the exact CSP header", async ({ request }) => {
  const res = await request.get("/");
  expect(res.status()).toBe(200);
  expect(res.headers()["content-security-policy"]).toBe(CSP);
});

for (const scheme of ["light", "dark"] as const) {
  test(`0 CSP violations and 0 axe violations in ${scheme} theme`, async ({ browser }) => {
    const ctx = await browser.newContext({ colorScheme: scheme });
    const page = await ctx.newPage();
    await page.addInitScript(record);
    const consoleCsp: string[] = [];
    page.on("console", (m) => {
      if (/content security policy/i.test(m.text())) consoleCsp.push(m.text());
    });
    await page.goto("/");
    await page.waitForLoadState("networkidle");
    expect(await page.evaluate(() => (window as unknown as W).__csp)).toEqual([]);
    expect(consoleCsp).toEqual([]);
    const axe = await new AxeBuilder({ page }).analyze();
    expect(axe.violations).toEqual([]);
    await ctx.close();
  });
}

test("control: an inline script under the real CSP is blocked", async ({ page, request }) => {
  const header = (await request.get("/")).headers()["content-security-policy"];
  expect(header).toBeTruthy();
  await page.route("**/__csp-control", (route) =>
    route.fulfill({
      status: 200,
      contentType: "text/html",
      headers: { "content-security-policy": header },
      body: "<!doctype html><title>c</title><script>window.__ran=true</script><main>control</main>",
    }),
  );
  await page.addInitScript(record);
  await page.goto("/__csp-control");
  expect(await page.evaluate(() => (window as unknown as { __ran?: boolean }).__ran)).toBeUndefined();
  const v = await page.evaluate(() => (window as unknown as W).__csp);
  expect(v!.some((d) => d.startsWith("script-src"))).toBe(true);
});
