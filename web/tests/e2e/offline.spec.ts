import { expect, test } from "@playwright/test";

test("no request leaves the app origin (both themes)", async ({ browser, baseURL }) => {
  const origin = new URL(baseURL!).origin;
  for (const scheme of ["light", "dark"] as const) {
    const ctx = await browser.newContext({ colorScheme: scheme });
    const page = await ctx.newPage();
    const offOrigin: string[] = [];
    page.on("request", (r) => {
      const u = new URL(r.url());
      if (/^(https?|wss?):$/.test(u.protocol) && u.origin !== origin) offOrigin.push(r.url());
    });
    await page.goto("/");
    await page.waitForLoadState("networkidle");
    expect(offOrigin).toEqual([]);
    await ctx.close();
  }
});
