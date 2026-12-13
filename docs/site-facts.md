# Site facts (launch checklist B1, B3)

Checked 2026-12-13 against the repository, the private preview and the Cloudflare API.

| Topic | Answer |
| --- | --- |
| Owner | A Barnraising program (Barnraising is a Pennsylvania nonprofit in formation, per `site/src/components/SiteFooter.astro`). Run by Jordan Krueger. Domain registered at Cloudflare Registrar on Jordan's personal Cloudflare account. |
| Data collected | No accounts, no forms, no cookies of the site's own, no browser storage (preview audit 2026-12-13: only request host was the site itself; localStorage and sessionStorage empty). Cloudflare handles IP address and browser details to serve pages. Cloudflare Web Analytics counts page views without cookies. Browser JavaScript errors go to the personal GlitchTip (errors.memoryalpha.net) with the address stripped of query strings and no user data (`site/src/lib/error-reporting.js`). Email sent to hello@ is forwarded to Jordan. |
| Outside services loaded by browsers | None on page load: fonts, painting, video and scripts are self-hosted, and the e2e suite blocks and fails any off-site request (`site/tests/e2e/fixtures.ts`). Only after a JavaScript error does the page send a report to errors.memoryalpha.net. Cloudflare may inject its Web Analytics beacon at the edge. |
| Forms | None. Search runs in the browser (Pagefind) and sends nothing (`site/tests/e2e/search-privacy.spec.ts`). Error reports and suggestions go by email link or GitHub. |
| Email | Receives only: `hello@equitylanguagecommons.org` forwards to Jordan through Cloudflare Email Routing (MX route1-3.mx.cloudflare.net). The domain sends no mail of its own; its SPF record covers only Cloudflare's forwarding. |
| Children, health, EU/UK | Not aimed at children, not a health site, not targeted at the EU or UK. General-audience reference for U.S. communicators. |
| Hosting (B3) | Cloudflare Pages, project `equity-language-commons` (Direct Upload, deployed by GitHub Actions on push to main). An existing Pages site, so it stays on Pages. |
| AI crawlers | The site's own `site/public/robots.txt` allows all crawlers. Cloudflare's managed robots.txt setting currently adds AI-crawler blocks on the live zone; see the checklist row D18. |
