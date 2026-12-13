# Launch checklist

Label: elc-reskin
Kind: redesign
Template: fetched 2026-12-13, 67 rows
Snapshot: sha256 07b371f04a26a63c39f8bc6484629f6b3fc59912bef496cd87aa72a40684f540

## Before build

| ID | Task | Priority | Applies to | Pass test | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| B6 | Check the design for accessibility before coding | Critical | All | Every text and control color pair meets contrast in light and dark; a visible focus style, 24 by 24 pixel minimum targets, heading outline, form labels and error messages, and a reduced-motion version are all in the design. |  |  |
| B5 | Write the redirect map | Critical | Redesign only | Every old URL has one row: stays the same, moves to a named new URL (permanent 301 or 308), or is removed on purpose (404 or 410). No redirect points to another redirect. |  |  |
| B4 | Take stock of the old site | Critical | Redesign only | Saved: list of every live URL (sitemap, Search Console and a crawl), current titles and descriptions, forms and where they deliver, an export of all DNS records including email records, and current traffic and speed numbers. |  |  |
| B3 | Choose the hosting setup | Important | All | The repository records Cloudflare Workers static assets or Cloudflare Pages, and why. New sites use Workers static assets; existing Pages sites stay on Pages. |  |  |
| B2 | Secure the domain | Critical | All | Domain is registered to the right owner, auto-renew is on, the registrar account has two-factor sign-in, and the renewal contact email is one someone reads. |  |  |
| B1 | Write down the site facts | Critical | All | A note in the site's repository says: who owns the site (nonprofit, personal or business), every kind of data it will collect, every outside service it will load, whether it has forms, whether the domain sends or receives email, and whether it targets children, health topics, or people in the EU or UK. Later rows marked "If …" are answered from this note. |  |  |

## During build

| ID | Task | Priority | Applies to | Pass test | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| D25 | Use simple URLs and standard slash-page names | Important | All | Top-level page paths are lowercase and one or two plain words, with no dates, IDs or file extensions (post slugs under /blog/ can be longer). Any page whose purpose matches an entry on slashpages.net uses that entry's name at the root (/now, /uses, /colophon, /contact, /follow, /changelog...), and the alternate names slashpages.net lists for it (e.g. /feeds and /subscribe for /follow), plus /feed, 301-redirect to it. A renamed URL 301-redirects from the old one. |  |  |
| D24 | Add ACCESSIBILITY.md to the repository | Important | All | An ACCESSIBILITY.md file sits in the repo root, .github/ or docs/, and GitHub shows it on the repository's overview page. It links to the site's Accessibility page (D4) and uses the same WCAG target, barrier-reporting contact and review dates. It also covers how contributors keep the site accessible (the axe and preview checks in D6) and how to suggest changes. It names a target without claiming conformance beyond what P1 actually verified. |  |  |
| D23 | Meet bulk and marketing email rules | Important | If sending newsletters | Every marketing message has a working unsubscribe link, one-click unsubscribe headers (required for bulk senders; use them anyway) and, for commercial mail, a postal address. Spam rate stays under 0.1%. |  |  |
| D22 | Lock a domain that sends no email | Important | If the domain sends no email | SPF is "v=spf1 -all" and DMARC is p=reject. If it also receives none, publish a null MX record and no other MX. |  |  |
| D21 | Set up DMARC | Important | If the domain sends email | Every service that sends as the domain is listed in the site facts note (B1), and a test message from each shows SPF or DKIM passing. Only then is the DMARC record published, at p=reject, with a reporting address that someone reads; a final test message shows DMARC pass. |  |  |
| D20 | Set up SPF and DKIM | Critical | If the domain sends email | Exactly one SPF record, covering every sender (including the form and newsletter services), within the 10 DNS lookup limit. Each sender signs with DKIM (2048-bit where offered). A received test message shows SPF and DKIM passing. |  |  |
| D19 | Set up mailboxes and receiving | Critical | If the domain handles email | Needed addresses exist (a mailbox or Cloudflare Email Routing, which only receives), MX records point to the provider, and a test message from outside arrives. |  |  |
| D18 | Decide the AI crawler policy | Important | All | robots.txt allows all crawlers, and the Cloudflare dashboard shows no AI crawler blocking (new domains may get blocking defaults, so check). The live robots.txt and the Cloudflare bot settings both match it, and no setting blocks Googlebot, Bingbot or Applebot unless the site facts note (B1) records a different choice. |  |  |
| D17 | Add structured data | Nice to Have | All | The Rich Results Test shows no errors, and the markup describes only what visitors can see. |  |  |
| D16 | Ask for consent only when needed | Important | All | Browser developer tools list every cookie, stored item and outside request. If none is non-essential tracking, there is no banner. If the site targets the EU or UK and sets non-essential cookies, nothing loads until the visitor agrees. Any banner passes the accessibility section. |  |  |
| D15 | Protect forms from spam and bad input | Critical | If forms | The server validates every field. A spam check (for example Turnstile) is verified on the server, and a request without a valid token is rejected. Secret keys are not in the repository or page code. The spam check works by keyboard and screen reader. |  |  |
| D14 | Set security headers | Important | All | Content-Security-Policy without unsafe-inline for scripts and with frame-ancestors; X-Content-Type-Options: nosniff; Referrer-Policy: strict-origin-when-cross-origin; Permissions-Policy turning off unused features; Strict-Transport-Security. MDN Observatory grade A or better. Headers set in _headers do not apply to Pages Functions responses, so check those too. |  |  |
| D13 | Optimize images and media | Important | All | Photos are AVIF or WebP at the size shown, width and height are set, the main above-the-fold image is not lazy-loaded, and no image over 300 KB is left without a written reason. |  |  |
| D12 | Add site icons | Important | All | favicon.ico (32 by 32), an SVG icon and a 180 by 180 apple-touch-icon load without errors. A theme color and web app manifest are optional. |  |  |
| D11 | Set up social sharing previews | Important | All | Every page has og:title, og:type, og:image, og:url, og:description and og:image:alt, plus one twitter:card tag. The image is 1200 by 630 and loads at a full https URL. |  |  |
| D10 | Create sitemap and robots.txt | Important | All | /sitemap.xml lists only canonical URLs that return 200, with true last-modified dates. /robots.txt does not block pages, styles or scripts, and names the sitemap. |  |  |
| D9 | Set canonical URLs | Important | All | Every page has one absolute https canonical link that matches the final hostname and path form. |  |  |
| D8 | Write page titles and meta descriptions | Critical | All | Every page has its own descriptive title (not just "Home") and its own description. No duplicates. |  |  |
| D7 | Check outside embeds; no overlay widgets | Critical | All | Each embedded form, donation box, video player, map or chat tool passes the accessibility section or has an accessible alternative on the same page. No "accessibility overlay" script is installed. |  |  |
| D6 | Scan for accessibility problems on every preview | Important | All | Each new page or component has zero axe violations before it is merged. |  |  |
| D5 | Create the 404 page | Important | All | A made-up URL shows the custom page, returns status 404 (not 200) and links back to the home page. On Pages this is a top-level 404.html. |  |  |
| D4 | Create the Accessibility page | Critical | All | Footer link on every page. States the commitment, the target (WCAG 2.2 AA), what was checked and how, known gaps in plain words, how to report a barrier, last-checked date and next review date. |  |  |
| D3 | Create the Terms of Use page | Critical | All | Page exists with an effective date and a footer link on every page. Never marked "not applicable". |  |  |
| D2 | Create the Privacy page | Critical | All | Footer link on every page, next to Terms and Accessibility. Says what is collected (forms, email, hosting logs, visitor counts), which outside parties receive or collect it, how to ask to see or change it, how changes are announced, how the site responds to Do Not Track and Global Privacy Control signals, and an effective date. |  |  |
| D1 | Create home, About and Contact pages | Important | All (home is Critical) | All three exist and are linked from every page. Contact gives at least one way to reach a person, in the same place on every page. |  |  |

## Pre-launch

| ID | Task | Priority | Applies to | Pass test | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| P14 | Decide Cloudflare analytics and alerts | Important | All | Observatory real-user monitoring is either turned off or named on the Privacy page (P6) and allowed by the CSP. The free Cloudflare notifications for this zone go to an inbox someone reads, and a test notification arrived. |  |  |
| P13 | Set Cloudflare speed settings | Important | All | HTTP/3, Brotli, Early Hints, 0-RTT and Smart Tiered Cache on; Speed Brain left on for Workers sites. Rocket Loader and Always Online off. Cloudflare Fonts on only if the site links Google Fonts. Cache Rules decided and written down for a site with its own server. |  |  |
| P12 | Set Cloudflare security settings | Critical | All | A settings export of the zone is saved before any change. Then: Free Managed Ruleset deployed (not log only), minimum TLS 1.2, TLS 1.3 on, DNSSEC on (L1's order first), Replace insecure JS libraries on, Page Shield script monitor on. Rocket Loader, Email Address Obfuscation, Block AI Bots, AI Labyrinth and Bot Fight Mode off. SSL mode Full (strict) if the site has its own server. If forms: the one free rate-limit rule covers the form POST path. Security Insights shows no Critical or Moderate item open for this zone. |  |  |
| P11 | Set up editors and train them | Important | If staff edit the site | Each person who will edit has their own account with two-factor sign-in, has a written guide, and has made one change on the preview themselves. Accounts of people who no longer need access are removed. |  |  |
| P10 | Get written content sign-off from the site owner | Critical | All | The person who approves content for the site's owner has said in writing (email or document) that every page's text can go live, and the repository or project notes record who approved it and the date. Pages they have not approved are hidden or unlinked at launch. | Pass | Jordan approved the reskin pages to go live on 2026-12-13 after reviewing screenshots and the private preview (see private notes 2026-12-13) |
| P9 | Test the redirect map on a preview | Critical | Redesign only | A script requests every old URL from the map and gets the planned status and destination in one hop. |  |  |
| P8 | Confirm backup and rollback | Critical | All | Source and content are pushed to a remote repository. Any stored data (form entries, database) has a tested way to restore it. Someone has located the rollback button or command. |  |  |
| P7 | Install privacy-friendly analytics | Important | All | Visits appear in the dashboard. Default is Cloudflare Web Analytics. With automatic setup, allow static.cloudflareinsights.com in script-src and 'self' in connect-src; with the manual snippet, also allow cloudflareinsights.com in connect-src. HTML is not sent with Cache-Control no-transform. Privacy page says so the same day. |  |  |
| P6 | Check the privacy page against what the site does | Critical | All | Every cookie, outside request, form field and log seen in testing is covered by the Privacy page, and the page claims nothing that is untrue (for example "no cookies"). |  |  |
| P5 | Check speed in the lab | Important | All | PageSpeed Insights or Lighthouse, mobile setting, on each page type: Largest Contentful Paint 2.5 seconds or less and Cumulative Layout Shift 0.1 or less. |  |  |
| P4 | Test phones and browsers | Critical | All | Main pages and tasks work in current Safari (iPhone), Chrome (Android), and desktop Chrome, Firefox, Safari and Edge, in portrait and landscape. |  |  |
| P3 | Test all forms end to end | Critical | If forms | For each form: a good submission reaches the right inbox or record; empty and wrong input show clear errors; the confirmation is announced; the sender is not lost in spam. |  |  |
| P2 | Test all links | Critical | All | A crawl of the preview finds zero broken internal links, anchors or files. Outside links are checked and fixed or removed. |  |  |
| P1 | Pass the full accessibility check | Critical | All | Every line in the accessibility section is Pass or Not present (with a reason), on every page type, in light and dark, on phone and desktop widths. Zero axe violations, Lighthouse accessibility 100, keyboard and screen reader passes done. Results are saved in the repository. Checklist: claude-management/reference/website-accessibility-check.md. |  |  |

## Launch day

| ID | Task | Priority | Applies to | Pass test | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| L11 | Re-test the site with Cloudflare settings on | Critical | All | On the live hostname after DNS points (L2), with P12 and P13 applied: the site's e2e suite and link check pass; no console or CSP errors on any page type; every form works end to end; curl shows http to https 301, TLS 1.1 refused and 1.2 accepted, alt-svc listing h3; the uptime monitor, RSS feed, a link preview (LinkedIn Post Inspector), Search Console's live test and every inbound webhook all get through; no page type is slower in LCP or CLS than before the settings changed. A failing setting is turned off and named here. |  |  |
| L10 | Register the site and turn on its monitoring package | Critical | All | All six are true on the live domain: (1) the site is in Drift's sites registry and shows on Drift's /sites page with visitors counting; (2) an Uptime Kuma HTTP monitor on the Beelink checks the home page and its test alert arrived; (3) browser errors go to the right GlitchTip (personal sites: the personal GlitchTip; SB118 and CH sites: their own), and a test error showed up; (4) Cloudflare Web Analytics counts visits (row P7); (5) if the site links to Ko-fi, every Ko-fi link goes through /support so clicks are counted; (6) the site has a row in the Notion Websites database, linked to its project, with every column filled in. |  |  |
| L8 | Freeze the old site and carry over its last changes | Critical | Redesign only | The old site's owner agreed a freeze date and nothing was published there after it. Every item added or changed on the old site since the build copied its content is on the new site, and the carry-over report is saved. |  |  |
| L9 | Remove preview addresses and test recipients | Critical | All | A search of the live content, settings and database finds no staging or preview hostname. Every form and notification sends to the real inbox, not a test address. |  |  |
| L7 | Switch on redirects and re-test | Critical | Redesign only | The redirect script passes against the live domain. |  |  |
| L6 | Set up Search Console | Important | All | Domain property is verified by DNS (leave the record in place) and the sitemap is submitted. A redesign that changes domain also files Change of Address. |  |  |
| L5 | Run the live smoke test | Critical | All | On the real domain: no noindex tag or header, robots.txt is the production one, previews are still noindex, 404 works, each form delivers, analytics counts, headers are present, sharing preview shows the right image. |  |  |
| L4 | Send every hostname to one address | Important | All | www (or the bare domain) and the project's .pages.dev or .workers.dev address permanently redirect to the main hostname, keeping the path. |  |  |
| L3 | Force HTTPS | Critical | All | http:// redirects to https:// on every hostname, the certificate is valid, and no mixed-content warnings appear. |  |  |
| L2 | Point DNS at the site | Critical | All | The domain is added in the Cloudflare project first, then the records resolve to it. Email records are unchanged or deliberately updated. |  |  |
| L1 | Prepare DNSSEC before moving nameservers | Critical | If nameservers change | DNSSEC is turned off at the old registrar and the old record has expired before nameservers change; it is turned back on afterwards if wanted. |  |  |

## After launch

| ID | Task | Priority | Applies to | Pass test | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| A11 | Review Cloudflare security events | Important | All | About a week after launch, Security Events shows no challenges or blocks on real visitors or good bots, and Security Insights shows no new Critical item. |  |  |
| A10 | Keep the old hosting until the new site is proven | Important | Redesign only | The old hosting stays paid and untouched until the new site has been live 30 days, a restore from the new site's backup has been tested, and any email or files still on the old host have moved. The cancellation date is written down. |  |  |
| A9 | Set up conversion tracking | Nice to Have | If there is a goal to measure | The one or two actions that matter are counted, and the Privacy page still matches. |  |  |
| A8 | Review domain, accounts and renewals | Important | All | Yearly: auto-renew on, payment card valid, contacts current, only current people have access. |  |  |
| A7 | Watch DMARC reports | Important | If the domain sends email | DMARC reports are read monthly for the first three months, then quarterly. A real sender that fails is fixed at once, because at p=reject its mail is being refused. A new sending service is added and tested before it goes live. |  |  |
| A6 | Review Privacy and Terms | Important | All | Reviewed yearly and before any new form, tool or data use goes live. State law thresholds re-checked. |  |  |
| A5 | Re-check accessibility | Critical | All | New pages and components pass before publishing. The full check is repeated at least yearly, and the Accessibility page's dates are updated. |  |  |
| A4 | Watch redirects and 404s | Important | Redesign only | Weekly for the first month, missed old URLs are added to the map. Redirects stay for at least one year. |  |  |
| A3 | Check search and real-visitor speed | Important | All | About a month after launch: no unexplained indexing errors, and Core Web Vitals are good at the 75th percentile (LCP 2.5 s, Interaction to Next Paint 200 ms, CLS 0.1). Small sites may show no data; then repeat the lab check. |  |  |
| A2 | Check for broken links monthly | Important | All | A scheduled or calendar-driven crawl runs monthly with zero unresolved broken links. |  |  |
| A1 | Monitor uptime and failed deploys | Important | All | The Uptime Kuma monitor added in L10 has run for a week without a missed alert, and the site still shows up in Drift. Cloudflare's deploy-failure notification is on (Pages and Workers projects). |  |  |
