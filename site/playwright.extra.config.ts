import { defineConfig, devices } from "@playwright/test";
import base from "./playwright.config";
// Launch checklist P4 extras: emulated iPhone (WebKit) and Pixel (Chromium) in both orientations,
// desktop Edge, and phone landscape in Chromium, Firefox and WebKit.
export default defineConfig({
  ...base,
  webServer: undefined,
  projects: [
    { name: "iphone", use: { ...devices["iPhone 15"] } },
    { name: "iphone-landscape", use: { ...devices["iPhone 15 landscape"] } },
    { name: "pixel", use: { ...devices["Pixel 7"] } },
    { name: "pixel-landscape", use: { ...devices["Pixel 7 landscape"] } },
    { name: "edge-1280", use: { browserName: "chromium", channel: "msedge", viewport: { width: 1280, height: 800 } } },
    { name: "edge-375", use: { browserName: "chromium", channel: "msedge", viewport: { width: 375, height: 844 } } },
    ...(["chromium", "firefox", "webkit"] as const).map((browserName) => ({
      name: `${browserName}-landscape`,
      use: { browserName, viewport: { width: 844, height: 390 } },
    })),
  ],
});
