import AxeBuilder from "@axe-core/playwright";
import type { Page } from "@playwright/test";
import { test, expect } from "./fixtures";
import { builtPages, representative } from "./pages";

const schemes = ["light", "dark"] as const;

async function axeViolations(page: Page, path: string) {
  expect((await page.goto(path))?.status(), path).toBe(200);
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  // shortcut: axe and the runner resolve different Page versions; remove the cast when they align.
  const { violations } = await new AxeBuilder({
    page: page as unknown as ConstructorParameters<
      typeof AxeBuilder
    >[0]["page"],
  })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
    .analyze();
  return violations.map(({ id, impact, nodes }) => ({
    path,
    id,
    impact,
    targets: nodes.map((node) => node.target.join(" ")),
  }));
}

// Every template and top-level page, in all three browsers at all three widths.
for (const path of representative) {
  for (const colorScheme of schemes) {
    test(`${path} has no WCAG 2 A/AA axe violations in ${colorScheme} mode`, async ({
      page,
    }) => {
      await page.emulateMedia({ colorScheme });
      expect(await axeViolations(page, path)).toEqual([]);
    });
  }
}

// Every built page (about 200), split into chunks so workers share the load.
// Runs in one browser project only: the per-template set above covers the other eight.
const CHUNKS = 8;
for (let chunk = 0; chunk < CHUNKS; chunk++) {
  for (const colorScheme of schemes) {
    test(`every built page, chunk ${chunk + 1}/${CHUNKS}, has no WCAG 2 A/AA axe violations in ${colorScheme} mode`, async ({
      page,
    }, testInfo) => {
      test.skip(
        testInfo.project.name !== "chromium-1280",
        "full sweep runs in chromium-1280 only",
      );
      test.setTimeout(600_000);
      const pages = builtPages();
      // A sweep over an empty or half-built dist/ must fail, not pass.
      expect(pages.length).toBeGreaterThan(150);
      await page.emulateMedia({ colorScheme });
      const found = [];
      for (const path of pages.filter((_, index) => index % CHUNKS === chunk))
        found.push(...(await axeViolations(page, path)));
      expect(found).toEqual([]);
    });
  }
}
