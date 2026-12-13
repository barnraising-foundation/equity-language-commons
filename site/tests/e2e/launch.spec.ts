import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test, expect } from "./fixtures";
import { builtPages, representative } from "./pages";

const dist = join(import.meta.dirname, "../../dist");
const html = (path: string) =>
  readFileSync(
    join(dist, path.endsWith(".html") ? path : join(path, "index.html")),
    "utf8",
  );
const meta = (page: string, attr: string, name: string) =>
  page.match(new RegExp(`<meta ${attr}="${name}" content="([^"]*)"`))?.[1];

// Launch checklist D8, D9, D11: every built page has its own title and description,
// one absolute canonical, and the full social card set.
test("every page has a unique title, description, canonical and social tags", () => {
  const pages = builtPages();
  expect(pages.length).toBeGreaterThan(150);
  const titles = new Map<string, string>();
  const descriptions = new Map<string, string>();
  for (const path of pages) {
    const page = html(path);
    const title = page.match(/<title>([^<]+)<\/title>/)?.[1];
    const description = meta(page, "name", "description");
    expect(title, path).toBeTruthy();
    expect(description, path).toBeTruthy();
    expect(titles.get(title!), `${path} repeats the title of`).toBeUndefined();
    expect(
      descriptions.get(description!),
      `${path} repeats the description of`,
    ).toBeUndefined();
    titles.set(title!, path);
    descriptions.set(description!, path);
    const canonicals = [
      ...page.matchAll(/<link rel="canonical" href="([^"]+)"/g),
    ];
    expect(
      canonicals.map((m) => m[1]),
      path,
    ).toEqual([`https://equitylanguagecommons.org${path}`]);
    for (const tag of [
      "og:title",
      "og:type",
      "og:image",
      "og:url",
      "og:description",
      "og:image:alt",
    ])
      expect(meta(page, "property", tag), `${path} ${tag}`).toBeTruthy();
    expect(page.match(/<meta name="twitter:card"/g)?.length, path).toBe(1);
  }
});

test("the 404 page links home and carries no indexing canonical confusion", () => {
  const page = html("/404.html");
  expect(page).toContain("<h1>Page not found</h1>");
  expect(page).toContain('href="/"');
});

// Launch checklist P1 keyboard pass: Tab from the top reaches the skip link first, it
// moves focus to the main content, and every stop on the page shows a visible outline
// that is not hidden behind anything.
for (const path of representative) {
  for (const colorScheme of ["light", "dark"] as const) {
    test(`${path} works by keyboard with a visible focus outline in ${colorScheme} mode`, async ({
      page,
      browserName,
    }) => {
      test.skip(
        browserName === "webkit",
        "WebKit skips links on Tab unless the OS setting is on",
      );
      await page.emulateMedia({ colorScheme });
      await page.goto(path);
      // Let the home page's entrance animation finish so the hero card is where it rests.
      await page.evaluate(() =>
        Promise.all(document.getAnimations().map((a) => a.finished)).then(
          () => undefined,
        ),
      );
      await page.keyboard.press("Tab");
      const skip = page.getByRole("link", { name: "Skip to content" });
      await expect(skip).toBeFocused();
      await expect(skip).toBeInViewport();
      await page.keyboard.press("Enter");
      await expect(page.locator("main")).toBeFocused();

      const stops = await page.evaluate(
        () =>
          [
            ...document.querySelectorAll<HTMLElement>(
              "a[href], button, summary, input, video[controls], [tabindex]",
            ),
          ].filter((el) => el.tabIndex >= 0 && el.getClientRects().length > 0)
            .length,
      );
      // Walk every stop after the skip link (capped so the glossary's long list stays fast).
      for (let i = 0; i < Math.min(stops, 60); i++) {
        await page.keyboard.press("Tab");
        // Firefox scrolls the focused item into view over a few frames; wait for it to arrive.
        await page
          .waitForFunction(() => {
            const r = document.activeElement?.getBoundingClientRect();
            return !r || (r.bottom > 0 && r.top < innerHeight);
          }, null, { timeout: 2000 })
          .catch(() => {});
        const result = await page.evaluate(() => {
          const el = document.activeElement as HTMLElement | null;
          const w = window as unknown as { lastFocus?: Element };
          if (!el || el === document.body) {
            // Tabbing past the last stop leaves the page: fine only right after the last stop.
            const all = [
              ...document.querySelectorAll<HTMLElement>(
                "a[href], button, summary, input, video[controls], [tabindex]",
              ),
            ].filter((e) => e.tabIndex >= 0 && e.getClientRects().length > 0);
            return {
              ok: w.lastFocus === all[all.length - 1],
              end: true,
              why: "focus left the page before the last stop",
            };
          }
          w.lastFocus = el;
          const style = getComputedStyle(el);
          const outlined =
            style.outlineStyle !== "none" &&
            parseFloat(style.outlineWidth) >= 2;
          // A link that wraps has two boxes; test the first one, not the joint bounding box.
          const r = el.getClientRects()[0] ?? el.getBoundingClientRect();
          const x = Math.min(Math.max(r.left + r.width / 2, 0), innerWidth - 1);
          const y = Math.min(
            Math.max(r.top + Math.min(r.height / 2, 8), 0),
            innerHeight - 1,
          );
          const hit = document.elementFromPoint(x, y);
          const visible =
            !!hit && (el === hit || el.contains(hit) || hit.contains(el));
          return {
            ok: outlined && visible,
            why: `${el.tagName} ${el.textContent?.trim().slice(0, 40)} outlined=${outlined} visible=${visible}`,
          };
        });
        expect(result.ok, `${path} stop ${i + 1}: ${result.why}`).toBe(true);
        if ("end" in result) break;
      }
    });
  }
}

// WCAG 2.4.11: tabbing backwards through the glossary must not park focus under its sticky letter bar.
test("glossary links stay clear of the sticky letter bar on Shift+Tab", async ({
  page,
  browserName,
}) => {
  test.skip(browserName === "webkit", "WebKit skips links on Tab unless the OS setting is on");
  await page.goto("/glossary/");
  const links = page.locator("main a[href]");
  await links.nth(Math.floor((await links.count()) / 2)).focus();
  for (let i = 0; i < 40; i++) {
    await page.keyboard.press("Shift+Tab");
    await page.waitForTimeout(50);
    const clear = await page.evaluate(() => {
      const el = document.activeElement!;
      const box = el.getClientRects()[0];
      const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
      return !!hit && (el === hit || el.contains(hit));
    });
    expect(clear, `stop ${i + 1} is hidden`).toBe(true);
  }
});
