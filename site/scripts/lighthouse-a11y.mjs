// Launch checklist P1: Lighthouse accessibility score on every page type, light and dark,
// phone and desktop. Serves an already-built dist/ (run `npm run build` first).
// Usage: node scripts/lighthouse-a11y.mjs   (exit 1 if any score is below 100)
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";
import { launch } from "chrome-launcher";
import lighthouse from "lighthouse";

const paths = [
  "/",
  "/terms/latinx/",
  "/chapters/",
  "/chapters/race-ethnicity/",
  "/glossary/",
  "/sources/",
  "/sources/sierra-club/",
  "/about/",
  "/methodology/",
  "/contribute/",
  "/search/",
  "/privacy/",
  "/terms-of-use/",
  "/accessibility/",
  "/404.html",
];
const port = 4395;
const dist = fileURLToPath(new URL("../dist", import.meta.url));
const server = spawn("python3", ["-m", "http.server", String(port), "--bind", "127.0.0.1", "--directory", dist], { stdio: "ignore" });
await new Promise((r) => setTimeout(r, 1000));

const desktop = {
  formFactor: "desktop",
  screenEmulation: { mobile: false, width: 1280, height: 800, deviceScaleFactor: 1, disabled: false },
};
let failed = 0;
try {
  for (const scheme of ["light", "dark"]) {
    const chrome = await launch({
      chromePath: chromium.executablePath(),
      // Blink: preferredColorScheme 0 = dark (--force-dark-mode does not change the media query).
      chromeFlags: ["--headless", "--no-sandbox", ...(scheme === "dark" ? ["--blink-settings=preferredColorScheme=0"] : [])],
      logLevel: "silent",
    });
    try {
      for (const width of ["phone", "desktop"]) {
        for (const path of paths) {
          const url = `http://127.0.0.1:${port}${path}`;
          const result = await lighthouse(
            url,
            { port: chrome.port, onlyCategories: ["accessibility"], logLevel: "error" },
            width === "desktop" ? { extends: "lighthouse:default", settings: desktop } : undefined,
          );
          const score = Math.round(result.lhr.categories.accessibility.score * 100);
          const misses = Object.entries(result.lhr.audits)
            .filter(([, a]) => a.score === 0)
            .map(([id]) => id);
          if (score < 100) failed++;
          console.log(`${score === 100 ? "PASS" : "FAIL"} ${score} ${scheme} ${width} ${path}${misses.length ? " " + misses.join(",") : ""}`);
        }
      }
    } finally {
      await chrome.kill();
    }
  }
} finally {
  server.kill();
}
console.log(failed ? `FAIL ${failed} Lighthouse runs below 100` : "PASS Lighthouse accessibility 100 on every run");
process.exit(failed ? 1 : 0);
