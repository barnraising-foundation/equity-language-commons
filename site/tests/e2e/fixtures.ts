import { test as base, expect } from "@playwright/test";

// Every test records each request (URL + body) and blocks anything off the site's origin,
// so a page that quietly loads a third-party font, script or beacon fails instead of passing.
export type SeenRequest = { url: string; body: string };
export const test = base.extend<{ requests: SeenRequest[] }>({
  requests: [
    async ({ context, baseURL }, use) => {
      const origin = new URL(baseURL!).origin;
      const seen: SeenRequest[] = [];
      context.on("request", (request) =>
        seen.push({ url: request.url(), body: request.postData() ?? "" }),
      );
      await context.route("**/*", (route) =>
        new URL(route.request().url()).origin === origin
          ? route.continue()
          : route.abort(),
      );
      await use(seen);
    },
    { auto: true },
  ],
});

export const offOrigin = (requests: SeenRequest[], baseURL: string) =>
  requests
    .map(({ url }) => url)
    .filter((url) => !url.startsWith("data:") && !url.startsWith("blob:"))
    .filter((url) => new URL(url).origin !== new URL(baseURL).origin)
    // On the live domain only, Cloudflare (the disclosed host) injects Web Analytics and
    // Page Shield sends script-monitor reports; neither carries what a visitor types.
    .filter(
      (url) =>
        ![
          "https://static.cloudflareinsights.com",
          "https://csp-reporting.cloudflare.com",
        ].includes(new URL(url).origin),
    );

export { expect };
