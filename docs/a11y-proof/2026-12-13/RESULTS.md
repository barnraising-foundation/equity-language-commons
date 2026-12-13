# Accessibility proof, 2026-12-13 (launch checklist P1, B6, D6)

Build: branch `elc-reskin`. Checklist used: `claude-management/reference/website-accessibility-check.md` (WCAG 2.2 AA).

## Automated
- **axe** (tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa): zero violations. 15 page types (home, term, chapter index, chapter, glossary, sources, source, about, methodology, contribute, search, privacy, terms of use, accessibility, 404) in Chromium, Firefox and WebKit at 1280, 500 and 375 wide, light and dark; plus every one of the 195 built pages in Chromium 1280, light and dark. `e2e-main.txt`: 835 passed, 0 failed.
- **Emulated iPhone 15 (WebKit) and Pixel 7 (Chromium)** in portrait and landscape, **Edge 159** desktop and phone, and **phone landscape** (844×390) in Chromium, Firefox and WebKit: `e2e-edge-landscape.txt`, 825 passed, 0 failed (`cd site && npm run test:browsers-extra`).
- **Lighthouse 13.6.0** accessibility: 100 on all 60 runs (15 page types × light/dark × phone/desktop). `lighthouse.txt`; re-run with `cd site && npm run build && npm run test:lighthouse`.

## Keyboard (tests/e2e/launch.spec.ts)
For every page type, light and dark, in Chromium, Firefox and Edge at every width: the first Tab lands on a visible "Skip to content" link; Enter moves focus to the main content; each following Tab stop (up to 60 per page) has a 2px-or-wider outline and is not covered by anything; focus never drops to the page body before the last stop. WebKit is skipped because it only tabs to links when a macOS setting is on.

The pass found and fixed three real problems:
1. No skip link existed (2.4.1). Added in `site/src/layouts/BaseLayout.astro`.
2. The search box showed focus only as a border colour change (2.4.7). It now gets the site's 3px focus outline (`site/src/styles/global.css`).
3. The home video showed no outline when tabbed to (2.4.7). Fixed with `video:focus-within`.

The test was checked against real failures: it failed on each of those three before the fix.

## Checklist sections (summary)
- Pass 1 automated: Pass (above). 3.1.2 Language of parts: Not present (English only). 1.3.5 input purpose: Not present (no personal-data fields).
- Pass 2 keyboard: Pass (above). 2.1.4 character shortcuts: Not present. 2.4.11 focus not obscured: Pass (the only sticky element is the glossary's letter bar; the keyboard test checks each focused item is uncovered, glossary included).
- Pass 3 zoom/phone: reflow at 375 without sideways scroll in every page type (scaffold.spec.ts), portrait and landscape pass. Drag, gesture and motion controls: Not present. Hover pop-ups: Not present. Targets: axe target-size (wcag22aa) and Lighthouse target-size pass.
- Pass 4 meaning, colour, motion: links in body text are underlined; position badges carry text labels, not colour alone; the home entrance animation is under 1.5s and is off with reduced motion (`prefers-reduced-motion` rules in `global.css` and `index.astro`). The video does not autoplay and has English captions (scaffold.spec.ts). Time limits and flashing: Not present.
- Pass 5 forms: Not present (no forms; search is a single labelled field with no submission).
- Pass 6 across pages: header, footer and help links ("Report an error", Accessibility) are the same on every page; multiple ways = navigation, glossary index and search.

## Not done here
- **Screen reader pass:** not run. No VoiceOver or NVDA pass was possible in this session. Needs Jordan: run it, or waive it in writing as he did for barnraising.foundation (`side-hustle/civic/barnraising/site/CLAUDE.md`, "VoiceOver pass waived").

## Added after the first pass
4. On the glossary, tabbing backwards parked focus under the sticky letter bar on 18 of 40 stops (2.4.11). The page now sets `scroll-padding-top` to the bar's height (`site/src/pages/glossary/index.astro`); 0 of 40 hidden in Chromium and Firefox at 375 and 1280, and `launch.spec.ts` keeps testing it.
