# Digest hosts-r1-1: static-site hosts for a small hobby site (round 1)

- Researcher: hosts-r1-1 (web only, this session)
- Accessed: 2026-12-23 (all sources)
- Scope: Cloudflare Pages vs Workers Static Assets, GitHub Pages, Netlify, Codeberg Pages (git-pages), wildcard statichost.eu
- Method: 6 searches and 15 fetches. Official docs pages were read directly. Most CF/Netlify pages were modified within the last 3 months. "pub_date" means the page's dateModified where one was shown.

## Findings

### Cloudflare Pages / Workers Static Assets

| # | Claim | Source | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| C1 | No official Pages end-of-life date found. Pages docs call Workers "Cloudflare's primary platform for building applications" and say it supports most Pages use cases. Cloudflare publishes an official Pages→Workers migration guide. Third-party blogs say Pages was "deprecated" in April 2025, but that wording was not found in official docs. Treat Pages as maintenance mode: new features go to Workers. | https://developers.cloudflare.com/workers/static-assets/migrate-from-pages/ ; https://dev.to/rickcogley/cloudflare-pages-vs-workers-in-2026-migration-guide-ka7 | Cloudflare; DEV (R. Cogley) | guide ~Aug 2026 (preview copy); blog 2026 | medium | policy |
| C2 | Pages Free limits: 500 builds/month, 1 concurrent build, 20-min build timeout, 20,000 files/site, 25 MiB per file, 100 custom domains/project, `_redirects` 2,000 static + 100 dynamic, `_headers` 100 rules. No deprecation notice on the page. | https://developers.cloudflare.com/pages/platform/limits/ | Cloudflare | 2026-11-28 | high | limits |
| C3 | Workers Static Assets: requests to static assets are free and unlimited on all plans. Only requests that invoke Worker code are billed or limited, and the free tier returns 429 when exceeded with `run_worker_first`. | https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/ | Cloudflare | 2026-11-12 | high | pricing |
| C4 | Workers Free static-asset limits: 20,000 files per Worker version, 25 MiB per file. Wrangler ≥ 4.34.0 is needed for the higher file count. | https://developers.cloudflare.com/workers/platform/limits/ | Cloudflare | 2026-12-22 | high | limits |
| C5 | Workers Builds (git-connected CI) Free: 3,000 build minutes/month, 1 concurrent build, 20-min timeout. | https://developers.cloudflare.com/workers/ci-cd/builds/limits-and-pricing/ | Cloudflare | 2026-10-28 | high | limits |
| C6 | Workers Static Assets supports a `_redirects` file with the same limits as Pages (2,000 static + 100 dynamic, 1,000 chars per rule). `_headers` is referenced on that page but not documented there. | https://developers.cloudflare.com/workers/static-assets/redirects/ | Cloudflare | 2026-08-25 | high (redirects) / low (headers) | feature |
| C7 | Pages custom domains: an apex domain must be a Cloudflare zone, meaning the nameservers move to Cloudflare. A subdomain can use a CNAME from external DNS to `<site>.pages.dev`, but must be added in the dashboard first or it returns 522. | https://developers.cloudflare.com/pages/configuration/custom-domains/ | Cloudflare | undated (read 2026-12-23) | high | feature |
| C8 | Workers Custom Domains need "an active Cloudflare zone" that you own, so the domain's DNS must be on Cloudflare. That rules out a CNAME-only setup with Workers custom domains. | https://developers.cloudflare.com/workers/configuration/routing/custom-domains/ | Cloudflare | 2026-12-22 | high | feature |
| C9 | Since 2025-10-15, Cloudflare Web Analytics (a JS RUM beacon, cookieless, no IP fingerprinting) has been enabled by default on free-plan proxied domains. It can be opted out and stays off once disabled. By default it excludes EU visitors' data. Pages projects document a manual one-click enable step. Not confirmed either way: whether a new Pages/Workers site on a free zone gets the beacon automatically. | https://blog.cloudflare.com/the-rum-diaries-enabling-web-analytics-by-default ; https://developers.cloudflare.com/pages/how-to/web-analytics | Cloudflare | 2025-09-17 (mod. 2026-07-15) | medium | policy |

### GitHub Pages

| # | Claim | Source | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| G1 | Published site ≤ 1 GB, source repo recommended ≤ 1 GB. Soft bandwidth limit 100 GB/month. Soft limit of 10 builds/hour, which does not apply to custom Actions workflows. Deployments time out after 10 min. Excess traffic can get HTTP 429. | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | GitHub | undated | high | limits |
| G2 | "Not intended for or allowed to be used as a free web-hosting service to run your online business". Sensitive transactions are barred. | same | GitHub | undated | high | policy |
| G3 | The visitor's IP address is logged and stored for security purposes. Site owners get no server-log access (no log feature found). | https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages | GitHub | undated | high (IP logging) / low (no owner logs) | policy |
| G4 | Not verified this run: no native redirects or custom headers, and private-repo Pages needs a paid plan. These come from prior knowledge and need confirmation. | — | — | — | low | feature |

### Netlify

| # | Claim | Source | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| N1 | Free plan: 300 credits/month with a hard limit, no auto-recharge, never charged. Paid tiers: Personal $9/mo (1,000 credits), Pro $20/mo (3,000 credits). | https://www.netlify.com/pricing/ ; https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/ | Netlify | docs 2026-12-22 | high | pricing |
| N2 | Credit costs: production deploy 15 credits, 1 GB bandwidth 20 credits, 10k requests 2 credits. Deploy previews, branch deploys and failed deploys are not metered. No separate build-minute meter is listed. Implication: 300 credits ≈ 20 production deploys/month with zero traffic, or ~10 deploys plus ~7 GB. That is tight if you deploy on every push. | same | Netlify | 2026-12-22 | high | pricing |
| N3 | What happens when credits run out on Free. A "resume paused projects" page exists, which implies the site is paused, but the URL returned 404. Unverified. | (404) | — | — | low | policy |

### Codeberg Pages (git-pages)

| # | Claim | Source | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| K1 | Codeberg Pages has migrated to the new open-source git-pages server, which works with any Forgejo host. Legacy Pages v2 accepts no new users because of abuse, and v2 stops serving on 2026-12-31. | https://docs.codeberg.org/codeberg-pages/ ; https://docs.codeberg.org/codeberg-pages/migrating-from-pages-v2/ | Codeberg e.V. | undated | high | policy |
| K2 | Deploy via a webhook from a `pages` branch, or via a Forgejo Actions workflow that publishes SSG output. Custom domains are supported on git-pages (separate guide, not read). Redirects are supported, but splats only for simple patterns. Auto `path`→`path.html` is gone; use the `pretty-urls` option instead. CORS headers are set by default. No custom headers documented. | same | Codeberg e.V. | undated | medium | feature |
| K3 | Reliability: many Community issues from Apr–Sep 2026 report custom-domain TLS certificates never being issued during the git-pages migration (#2528, #2655, #2824, #2869–2871, #3138), and pushes not reliably triggering redeploys (#3223). No official status found on whether these are fixed. | https://codeberg.org/Codeberg/Community/issues/2655 ; https://codeberg.org/Codeberg/Community/issues/3223 | Codeberg users | 2026 | medium | reliability |
| K4 | On 2026-11-18 the registrar NameSilo put codeberg.org on hold after abuse reports, and all codeberg.org services stopped resolving until about 11-19. Sites on a custom domain may have been less affected (not verified). | https://webhosting.today/2026/11/24/namesilos-hold-took-codeberg-org-offline-while-its-servers-kept-running/ | webhosting.today | 2026-11-24 | medium | reliability |

### Wildcard: statichost.eu (EU-based)

| # | Claim | Source | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| S1 | The free "Hobby" tier is pay-as-you-go beyond its allowance: 10 GB bandwidth (then €1 per 10 GB) and 100 build minutes (then €1 per 100 min). Premium is price on request. A second directory source matches these figures. | https://statichost.eu/pricing ; https://european-alternatives.eu/product/statichost | statichost; european-alternatives.eu | undated | medium (search snippet, page not fetched) | pricing |

## Synthesis notes (researcher's reading, not sourced claims)

- **Cloudflare Workers Static Assets + Workers Builds** comes out best on paper: 0 kr, unlimited static requests, 3,000 build minutes, `_redirects`, 20k files. The catch is that a custom domain requires moving the domain's DNS to Cloudflare. Pages allows a CNAME for a subdomain, but Pages is in maintenance mode. Turn off the Web Analytics beacon and check that it is off.
- **GitHub Pages** costs 0 kr and is simple, but its redirect and header gaps (unverified this run) matter for serving `.ttl` as `text/turtle` and for redirects.
- **Netlify Free** works, but credits are consumed by every production deploy (15 each), so it is fragile for frequent pushes.
- **Codeberg** is FOSS and EU-based, but went through a 2026 migration with TLS problems on custom domains and a domain outage. Higher maintenance risk right now.
- Exit is easy for all of them because the output is plain static files. Lock-in is mostly config files (`_redirects`/`_headers` are shared by CF and Netlify) and, for Cloudflare, DNS custody.

## Leads worth chasing

1. Cloudflare Workers `html_handling` (auto-trailing-slash, drop-trailing-slash) for clean URLs, and `_headers` docs for Workers static assets (setting `Content-Type: text/turtle` for `.ttl`).
2. Whether a new Workers/Pages site on a free zone gets the Web Analytics beacon injected automatically. Check the zone's Web Analytics settings after setup.
3. Netlify behaviour when the Free credit hard limit is hit (paused until the next cycle?).
4. GitHub Pages: confirm no `_redirects`/headers support, confirm the private-repo plan requirement, and whether GitHub serves `.ttl` with a sensible MIME type.
5. Codeberg: custom-domain guide (DNS records), size limits, Codeberg ToS restriction on non-FOSS content, and whether the TLS issue was resolved after the v2 shutdown.
6. statichost.eu: fetch the pricing page directly, plus `_redirects`/headers support and data location.
7. Cloudflare server/access logs on the free plan. Workers Logs exist, but static-asset requests may not be logged. Instant Logs/Logpush are paid.

## Looked for, not found

- An official Cloudflare Pages sunset or deprecation announcement (none found).
- The Netlify "paused project" doc (404).
- Codeberg Pages size limits and custom-header support.
- GitHub Pages private-repo plan wording (not on the "what is" page).
- Owner-accessible raw server logs on any of the free tiers (not documented in the pages read).
