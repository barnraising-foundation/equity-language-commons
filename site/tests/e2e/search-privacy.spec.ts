import { test, expect, offOrigin } from "./fixtures";

// The privacy page says: "What you type in the search box is not sent to us or saved."
// Pagefind fetches hashed index chunks from this site; the query itself must never leave the browser.
for (const [query, expectResults] of [
  ["intersectionality", true],
  ["zqxjvprobe", false],
] as const) {
  test(`search for "${query}" sends no request containing the query`, async ({
    page,
    baseURL,
    requests,
  }) => {
    await page.goto("/search/");
    const box = page.locator("pagefind-searchbox input");
    await expect(box).toBeVisible();
    const before = requests.length;
    await box.pressSequentially(query, { delay: 40 });

    if (expectResults)
      await expect(
        page.locator(".pf-searchbox-result").first(),
      ).toHaveAttribute("href", `/terms/${query}/`);
    else await page.waitForTimeout(2_000);

    // Prove the search ran and the test saw its traffic: index chunks were fetched after typing began.
    const after = requests.slice(before);
    if (expectResults)
      expect(
        after.some(({ url }) =>
          /\/pagefind\/.+\.pf_(index|fragment)$/.test(url),
        ),
      ).toBe(true);

    const leaks = requests.filter(
      ({ url, body }) =>
        decodeURIComponent(url).toLowerCase().includes(query) ||
        body.toLowerCase().includes(query),
    );
    expect(leaks).toEqual([]);
    expect(offOrigin(requests, baseURL!)).toEqual([]);
  });
}
