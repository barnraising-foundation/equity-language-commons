# Backup and rollback (launch checklist P8)

- **Source:** production deploys only from a push to `main` on github.com/barnraising-foundation/equity-language-commons (`.github/workflows/deploy.yml`), so whatever is live is on GitHub. The private source archive is described in `CLAUDE.md` (Deploy section).
- **Stored data:** none. The site has no database, forms or user content; `site/public/data/elc-index.sqlite` is rebuilt from the repository on every build.
- **Roll back a bad deploy (fastest):** Cloudflare dashboard → Workers & Pages → equity-language-commons → Deployments → the previous production deployment → "Rollback to this deployment". The same through the API:
  ```
  curl -X POST -H "Authorization: Bearer $PERSONAL_CLOUDFLARE_API_TOKEN" \
    https://api.cloudflare.com/client/v4/accounts/f00242a6a1d94ee54ad9a5792e722252/pages/projects/equity-language-commons/deployments/<deployment-id>/rollback
  ```
  List deployment ids with `GET .../deployments?env=production`. Before the reskin, production was deployment `11ae28f8` (main `94ded35`, 2026-12-11) — located 2026-12-13.
- **Roll back in git:** revert the merge on `main` and push; the workflow redeploys.
