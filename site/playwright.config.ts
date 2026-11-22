import { defineConfig } from "@playwright/test";

// Ported from the Barnraising site: three browsers x desktop and phone widths.
export default defineConfig({
  testDir: "./tests/e2e",
  reporter: "dot",
  timeout: 120_000,
  use: {
    serviceWorkers: "block",
    baseURL: process.env.BASE_URL ?? "http://localhost:4393",
  },
  webServer: process.env.BASE_URL
    ? undefined
    : {
        // A plain static server: Astro 7.3's preview refuses to stay in the foreground in agent sessions.
        command:
          "npm run build && python3 -m http.server 4393 --bind 127.0.0.1 --directory dist",
        url: "http://localhost:4393/",
        reuseExistingServer: false,
        timeout: 300_000,
      },
  workers: 3,
  projects: ["chromium", "firefox", "webkit"].flatMap((browserName) =>
    [1280, 500, 375].map((width) => ({
      name: `${browserName}-${width}`,
      use: {
        browserName: browserName as "chromium" | "firefox" | "webkit",
        viewport: { width, height: width === 1280 ? 800 : 844 },
      },
    })),
  ),
});
