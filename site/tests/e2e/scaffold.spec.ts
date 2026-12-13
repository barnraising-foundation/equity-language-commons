import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test, expect, offOrigin } from "./fixtures";
import { builtPages, representative } from "./pages";

for (const path of representative) {
  for (const colorScheme of ["light", "dark"] as const) {
    test(`${path} renders self-hosted without sideways scrolling in ${colorScheme} mode`, async ({
      page,
      baseURL,
      requests,
    }) => {
      await page.emulateMedia({ colorScheme });
      expect((await page.goto(path))?.status()).toBe(200);
      await expect(page.locator("h1")).toHaveCount(1);
      await expect(page.locator("h1")).toBeVisible();
      await page.evaluate(() => document.fonts.ready.then(() => undefined));
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);

      const footer = page.locator("footer.site-footer");
      for (const [name, href] of [
        ["Privacy", "/privacy/"],
        ["Terms of use", "/terms-of-use/"],
        ["Accessibility", "/accessibility/"],
      ])
        await expect(
          footer.getByRole("link", { name, exact: true }),
        ).toHaveAttribute("href", href);

      expect(offOrigin(requests, baseURL!)).toEqual([]);
    });
  }
}

for (const [path, heading, dated] of [
  ["/privacy/", "Privacy", "In effect from December 13, 2026."],
  ["/terms-of-use/", "Terms of use", "In effect from November 22, 2026."],
  ["/accessibility/", "Accessibility", "Last checked December 13, 2026. Next review by June 2027."],
]) {
  test(`${path} is a real policy page, not a fallback`, async ({ page }) => {
    expect((await page.goto(path))?.status()).toBe(200);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(heading);
    await expect(page).toHaveTitle(`${heading}: Equity Language Commons`);
    await expect(page.locator("main")).toContainText(dated);
  });
}

test("/terms/ still redirects to the glossary, not the terms of use", () => {
  const redirects = readFileSync(
    join(import.meta.dirname, "../../public/_redirects"),
    "utf8",
  );
  expect(redirects).toMatch(/^\/terms\/ \/glossary\/ 301$/m);
});

test("sitemap lists every policy page", async ({ request }) => {
  const sitemap = await (await request.get("/sitemap.xml")).text();
  for (const path of ["/privacy/", "/terms-of-use/", "/accessibility/"])
    expect(sitemap).toContain(
      `<loc>https://equitylanguagecommons.org${path}</loc>`,
    );
});

test("policy pages stay out of the search index, like the other site pages", async () => {
  // Only content pages (terms, chapters, sources, glossary) carry data-pagefind-body.
  const dist = join(import.meta.dirname, "../../dist");
  const indexed = builtPages().filter((path) =>
    readFileSync(join(dist, path, "index.html"), "utf8").includes(
      "data-pagefind-body",
    ),
  );
  for (const path of [
    "/privacy/",
    "/terms-of-use/",
    "/accessibility/",
    "/about/",
    "/methodology/",
  ])
    expect(indexed).not.toContain(path);
  expect(indexed).toContain("/terms/latinx/");
});

test("home video has an English captions track that loads", async ({
  page,
  request,
}) => {
  await page.goto("/");
  const track = page.locator("figure.film video track");
  await expect(track).toHaveAttribute("kind", "captions");
  await expect(track).toHaveAttribute("srclang", "en");
  await expect(track).toHaveAttribute("label", "English");
  await expect(track).toHaveAttribute("default", "");
  const vtt = await request.get((await track.getAttribute("src"))!);
  expect(vtt.status()).toBe(200);
  const text = await vtt.text();
  expect(text.startsWith("WEBVTT")).toBe(true);
  for (const line of [
    "Seven organizations. Three different answers.",
    "Trans Journalists Association, 2026: Use with care",
    "The commons does not issue its own rulings.",
    "equitylanguagecommons.org",
  ])
    expect(text).toContain(line);
});
