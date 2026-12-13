# Old site inventory, 2026-12-13 (launch checklist B4, B5, P9)

The live site before the reskin: equitylanguagecommons.org, production deployment `11ae28f8` (main `94ded35`).

## URLs, titles and descriptions
`old-site-urls.csv`: every URL in the live sitemap plus every same-site link found by crawling from the home page (`scripts/inventory-live-site.py`). 193 pages, all 200; 192 in the sitemap, plus `/search/` (linked, not in the sitemap). Each row has the live title and meta description.

Search Console was not opened in this session. In its place, git history was checked for every page ever removed or renamed since launch: the only one is `/terms/multiracial/` (removed 2026-11-22, on this branch). No term, source or chapter slug has changed since before launch.

## Redirect map
`redirect-map.csv`: 196 rows. 192 pages keep their address. `/terms/multiracial/` (and its no-slash form) moves with a 301 to `/glossary/#multiracial`. `/terms` and `/terms/` keep their existing 301 to `/glossary/`. No redirect points to another redirect. Checked on the preview with `scripts/check-redirects.py` (`redirect-check-preview.txt`: PASS 196/196). New in the reskin: `/privacy/`, `/terms-of-use/`, `/accessibility/` and a real 404 page.

## Forms
None on the old site or the new one.

## DNS (exported 2026-12-13; the full zone file is in Jordan's Cloudflare backups)
| Type | Name | Value |
| --- | --- | --- |
| CNAME (proxied) | equitylanguagecommons.org | equity-language-commons.pages.dev |
| CNAME (proxied) | www | equity-language-commons.pages.dev |
| MX | equitylanguagecommons.org | route1, route2, route3 .mx.cloudflare.net (Cloudflare Email Routing) |
| TXT | equitylanguagecommons.org | v=spf1 include:_spf.mx.cloudflare.net ~all |
| TXT | cf2024-1._domainkey | Cloudflare Email Routing DKIM key |
| TXT | _dmarc | v=DMARC1; p=none; reporting to Cloudflare DMARC Management |
| TXT | equitylanguagecommons.org | google-site-verification (Search Console) |
| TXT | _atproto | Bluesky handle verification |

## Traffic (Cloudflare, 2026-11-13 to 2026-12-12)
- Zone analytics: 45,799 requests, 32,181 page views (includes bots and crawlers).
- Web Analytics (real browsers): 670 page loads, 340 visits.

## Speed (Lighthouse 13.6.0, mobile, live site)
| Page | Performance | LCP | CLS |
| --- | --- | --- | --- |
| / | 100 | 0.8 s | 0 |
| /terms/latinx/ | 100 | 0.9 s | 0 |
| /glossary/ | 100 | 1.3 s | 0 |
