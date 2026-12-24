---
title: 'Technical research: static-site hosting and off-site backup for Väderlore P1'
type: 'technical'
shape: 'select'
topic: 'Static-site hosting and off-site backup for Väderlore P1'
decision: 'Pick one hosting + backup combination for P1 (spike 5, RT-13); the builder decides'
source: 'native run (web), 3 researchers, 1 round + lead spot-checks'
status: complete
preset: 'standard'
validation: 'normal'
created: '2026-12-23'
updated: '2026-12-23'
claims_verified: 6
claims_unverified: 14
---

# Technical research: static-site hosting and off-site backup for Väderlore P1

**Decision this research serves:** where the P1 static site runs and where its off-site backups go, at what monthly cost (spike 5 · RT-13 · NFR-COST-01, NFR-DUR-03, NFR-OPS-01, NFR-PRIV-01). The builder decides; the sign-off is in [summary.md](summary.md).

## Executive summary

**Recommendation: host the site on the builder's existing server (the one that serves vejdemo.se) and keep three copies of the repository on three different providers. The extra cost is 0 kr/month.** The three copies are the primary git host, a mirror on a second forge, and a weekly encrypted restic snapshot in Backblaze B2's free tier. A monthly CI job tests the restore.

What drives the answer:

1. **Every serious host is free at this scale**, so cost does not separate them. Cloudflare Workers static assets [2][4], GitHub Pages [12], Codeberg Pages [17] and an existing server all cost 0 kr. Netlify's free plan is free but capped at about 20 production deploys a month [16]. What separates them is control of URLs, privacy, lock-in and upkeep.
2. **Only the own server meets every requirement without a caveat:**
   - Full server logs, and no third party in the request path.
   - Redirects and correct content types (for example `text/turtle` for `.ttl` files) are a line of config.
   - The data stays where the server is.
   - It is also the natural home for P2's triple store and SPARQL endpoint.

   Caddy renews HTTPS certificates itself and survives a CA outage without help [21]. That matters because Let's Encrypt is cutting certificate lifetime to 45 days [23].
3. **Cloudflare is a close and legitimate runner-up**, but two of its defaults conflict with the brief:
   - **DNS:** using the main domain means moving its DNS to Cloudflare [6][7][11].
   - **Analytics:** since 15 October 2025 Cloudflare turns on its Web Analytics beacon by default for free domains [9][10]. That has to be switched off to honour "no tracking".

   Cloudflare is also steering new projects from Pages to Workers [8].

**Biggest caveat:** the own-server option moves upkeep (OS patches, reboots, uptime) onto the builder. The *extra* effort is small only because that server is already running. If it might be retired, pick Cloudflare Workers instead (see *Runner-up*).

## Requirements (agreed at the plan gate)

| Kind | Requirement | Source |
|---|---|---|
| Hard gate | Builds from git (CI on push) | RT-13, NFR-DUR-01 |
| Hard gate | Custom domain + free HTTPS (domain undecided, OQ-09) | spike 5 |
| Hard gate | Stable clean URLs; a saying's IRI opens its page; redirects for moved IRIs | FR (page per saying) |
| Hard gate | No analytics or tracking forced on visitors; server logs are fine | NFR-PRIV-01, OQ-03 |
| Hard gate | Open formats, plain static output, easy exit | NFR-DUR-03 |
| Hard gate | Within budget: about 0 kr/month marginal (builder: "Cloudflare for nothing" or own server) | NFR-COST-01, OQ-04 |
| Weight 30% | Monthly cost | NFR-COST-01 |
| Weight 30% | Maintenance effort | NFR-OPS-01 |
| Weight 25% | Lock-in / exit cost | NFR-DUR-03 |
| Weight 15% | EU / GDPR data location | NFR-PRIV-02 |

## Hosting

### Comparison table

| Option | Monthly cost | Build from git | Custom domain + HTTPS | Clean URLs / redirects / headers | Lock-in / exit | Maintenance | Logs, privacy, location |
|---|---|---|---|---|---|---|---|
| **A. Own existing server** (Caddy, CI builds then rsync) | **0 kr** marginal | Yes: GitHub/Forgejo Actions build, then rsync over SSH with a key locked to the web root by rrsync [25] | Yes, automatic Let's Encrypt/ZeroSSL via Caddy [21] | Full control: `try_files` for clean URLs [22], redirects, any content type | None: plain files on a box you own | Low *extra*. The builder already patches and runs the server. unattended-upgrades handles security updates but not reboots [24] | Full raw logs. No third party. Location: wherever the server is (unverified) |
| **B. Cloudflare Workers static assets** (+ Workers Builds) | **0 kr**. Static requests free and unlimited [2]; 3,000 build min/month [4] | Yes, git-connected Workers Builds [4] | Yes, but the custom domain needs an active Cloudflare zone, so DNS moves to Cloudflare [7] | `_redirects` (2,000 static + 100 dynamic rules) [5]; 20k files at 25 MiB each [3]; `_headers` on Workers not confirmed | Low for content, medium for DNS custody | Very low | Web Analytics beacon on by default for free domains since 2025-10-15, can be opted out [9][10]. US company, global edge. No raw logs on the free plan (not found) |
| *B′. Cloudflare Pages* | 0 kr; 500 builds/month [1] | Yes | Apex domain must be a Cloudflare zone; a subdomain can CNAME from outside DNS [6][11] | `_redirects` + `_headers` (100 rules) [1] | As B | Very low, but Workers is now the "primary platform" with an official Pages→Workers migration guide [8] | As B |
| **C. GitHub Pages** | **0 kr**; 1 GB site, 100 GB/month soft bandwidth [12] | Yes, Actions | Yes | Clean URLs via `dir/index.html`. **No server-side redirects or custom headers** [14][15]: moved IRIs only get meta-refresh pages | Low | Very low | GitHub logs visitor IPs; no owner log access [13]. Not allowed as free hosting for an online business [12]. US |
| **D. Codeberg Pages** (git-pages) | 0 kr | Yes, Forgejo Actions or a `pages` branch [17] | Yes | Redirects (simple splats), a `pretty-urls` option [17] | None (FOSS, Forgejo-portable) | **Higher right now**: many 2026 reports of custom-domain TLS certificates not being issued [18]; codeberg.org offline after a registrar hold on 2026-11-18 [19]; v2 server shuts down 2026-12-31 [17] | EU (Germany), non-profit |
| **E. Netlify Free** | 0 kr but a hard 300 credits/month: 15 per production deploy, 20 per GB [16], so about 20 deploys/month | Yes | Yes | `_redirects` + `_headers` | Low | Medium: the credit cap can bite with frequent pushes; what happens at the cap is unverified | US |
| *F. Fallbacks if paying* | Bunny Storage + CDN about $1–2/month (two $1 minimums) [29][30]; Hetzner Cloud VPS from €5.49/month excl. VAT [26] after two 2026 price rises [27][28]; statichost.eu free Hobby tier (10 GB, 100 build min) [20] | — | Bunny SSL on custom domains unverified | — | Low | Low | EU |

Prices in kr are left unconverted because exchange rates were not part of the research. €3.20 is roughly 35–40 kr at late-2026 rates (an approximation, unverified).

### Weighted decision matrix (scores 1–5; re-weight freely)

| Option | Cost (30%) | Maintenance (30%) | Lock-in (25%) | EU location (15%) | **Weighted** | Gate notes |
|---|---|---|---|---|---|---|
| A. Own server | 5 | 3 | 5 | 5* | **4.40** | Passes all gates |
| C. GitHub Pages | 5 | 5 | 4 | 2 | **4.30** | **Partial** on redirects; no `text/turtle` headers |
| D. Codeberg Pages | 5 | 2 | 5 | 5 | **4.10** | Passes, but 2026 reliability is poor |
| B. Cloudflare Workers | 5 | 5 | 3 | 2 | **4.05** | Passes **only after** switching off Web Analytics; DNS must move |
| E. Netlify Free | 4 | 3 | 4 | 2 | **3.40** | Deploy cap |

\* Assumes the vejdemo.se server is in the EU; please confirm. If maintenance is weighted 50% instead of 30% (taking weight from cost), B and C move ahead of A. **The choice turns on how much the builder minds running a server.**

### Pick, runner-up and hedge

- **Pick: A. Own existing server.**
  - **Setup:** one Caddy site block, a DNS A/AAAA record, a deploy user with an rrsync-restricted key [25], and a CI workflow that builds and rsyncs.
  - **Maintenance:** Caddy handles certificates, including the coming 45-day lifetimes [21][23]. unattended-upgrades handles security patches [24]. Reboots stay manual.
- **Runner-up: B. Cloudflare Workers static assets.** It wins if the builder wants no server duties, plans to retire the server, or wants the edge cache. Conditions:
  1. Move the domain's DNS to Cloudflare [7].
  2. Turn off Web Analytics and check it stays off [9].
  3. Use Workers, not Pages, for a new project [8].
- **Strongest argument against the pick:** the site's uptime becomes the builder's uptime. A hosted platform has no OS to patch and no box to reboot (the self-host researcher's estimate is inference, not a sourced figure).
- **Cheapest reversibility hedge:**
  - Keep the build output plain static files, and keep redirects in one generated file that both Caddy and Cloudflare's `_redirects` format can be produced from.
  - Moving between A and B is then a DNS change plus one deploy step.
  - Do not use platform-specific functions in P1.

## Backup

The master copy is the git repository (NFR-DUR-01), so "backup" means copies of the repository, not of the built site, which can be rebuilt. A plain mirror is **not** a full backup: a default push mirror copies force-pushes, history rewrites and branch deletions to every remote within minutes [33]. At least one copy must be versioned or append-only.

### Comparison table

| Option | Monthly cost | Automation | Open format | Lock-in | Maintenance | Restore |
|---|---|---|---|---|---|---|
| **1. Second git remote** (GitLab push mirror with "Keep divergent refs", or an Action pushing to Codeberg) | 0 kr; GitLab push mirroring is in the Free tier [33] | Built-in mirror, or a workflow step `git push --mirror` [46] | Yes (git) | None | Very low | `git clone`. Does **not** protect against force-push or deletion unless "Keep divergent refs" is set [33]. Codeberg discourages pull mirrors and allows only 100 MB of private content [34][35] |
| **2. restic → Backblaze B2** (S3 API) | **0 kr** under the 10 GB always-free tier; $6.95/TB above that [42] | Scheduled CI job or cron | Yes: documented repo format, OSS tool, many backends [37] | Low: the same repo can be copied to SFTP, S3 or rclone targets [37] | Low (password custody, prune policy) | `restic restore latest`. Verify with `restic check --read-data-subset` [38]. B2 Object Lock at no extra fee [43]; how it interacts with restic prune is unverified |
| **3. restic or dated `git bundle` → own server** | 0 kr | cron; rest-server `--append-only` blocks deletion by a compromised client [39] | Yes. A bundle is one file in git's own format [36] | None | Low | `git clone x.bundle` then `git fsck --full`. `git bundle verify` checks format only [36] |
| **4. restic or borg → Hetzner Storage Box BX11** | €3.20/month excl. VAT for 1 TB [41] | cron | Yes | Low | Low | Snapshots exist; immutability from the client side is undocumented [41]. borg append-only has caveats [40] |

### Pick

**Copies 1 and 2 together, plus a monthly restore test. 0 kr/month.** That is three copies on three providers (git host, second forge, B2), with one versioned and encrypted. This follows the 3-2-1 rule CISA recommends [44].

- **Where copy 3 lives:** copy 3 (B2) is preferred over the own server because the own server is already the web host. Putting the backup on the same box would concentrate risk. Option 3 is the fallback if B2 signup needs a credit card the builder doesn't want to give (unverified).
- **Paid fallback:** option 4 is the paid choice if storage ever outgrows 10 GB, which is unlikely for text.

**Minimal tested restore** (synthesised from [36][38]; no single source prescribes it): a monthly scheduled workflow does the following.

1. Clone from the mirror and run `git fsck --full`.
2. Run `restic check --read-data-subset=n/4`, rotating n so the whole repository is read every four months.
3. Run `restic restore latest`.
4. Build the site from the restored tree and smoke-test a few saying URLs.
5. Fail loudly if anything breaks.

That job is the evidence for NFR-DUR-03's "tested restore".

## Cross-dimension insights

- **Hosting and backup interact.** Choosing the own server for hosting is what pushes the third backup copy *off* that server (to B2). With Cloudflare hosting, the own server becomes a good 0 kr backup target instead (option 3).
- **P1 hosting choice is a P2 choice in disguise.** P2 needs a triple store and an agent, which a static host cannot run. An own server is already where P2 would live, so option A avoids a second migration later. This is reasoning from the brief's phasing, not from a source.
- **The privacy requirement does more work than cost.** With every option free, NFR-PRIV-01 (no tracking) and server-log access are what separate the hosted platforms from the own server [9][13].

## Recommendations

1. **Hosting:** use option A, the own server. It feeds spike 5's recorded decision and story 2.5 (first live slice). Confidence: high on the Caddy, rrsync and Let's Encrypt facts [21][23][25]; the maintenance rating is inference.
2. **Backup:** use options 1 and 2 with a monthly restore workflow. This feeds story 8.1 (backups). Confidence: high on prices and features [33][38][42]; the restic plus Object Lock interaction is unverified.
3. **If the builder prefers Cloudflare:** use Workers static assets, not Pages, switch off Web Analytics, and move DNS [7][8][9]. Backup copy 3 then goes to the own server (option 3).
4. **Re-check before acting** if this report is more than six months old (select-shape reports age fast).

## Open questions

- **Where is the vejdemo.se server, and what OS and web server does it run?** This decides the EU score and whether Caddy or the existing nginx/Apache is used. To answer: the builder checks.
- **Will the repository be public?** This decides whether Codeberg (100 MB private limit [34]) or GitLab is the mirror. To answer: the builder decides alongside the licences (NFR-LIC).
- **Which git host is primary?** The repo has no remote yet. GitHub is assumed because its Actions run the build and backup jobs; free Actions minutes on public repos were not verified.
- **Domain cost** (OQ-09) is outside this budget and was not researched.
- **Unverified:**
  - whether `_headers` works on Workers static assets;
  - what Netlify does at the credit cap;
  - whether B2 signup requires a credit card;
  - how restic prune interacts with B2 Object Lock;
  - whether Codeberg's 2026 TLS issues are fixed.

## Source appendix

| # | Supports | Publisher | Pub date | Accessed | Confidence |
|---|---|---|---|---|---|
| [1] | Pages Free limits: 500 builds, 20k files, `_redirects`/`_headers` | [Cloudflare Docs](https://developers.cloudflare.com/pages/platform/limits/) | 2026-11-28 | 2026-12-23 | high |
| [2] | Workers static asset requests free and unlimited | [Cloudflare Docs](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) | 2026-11-12 | 2026-12-23 | high |
| [3] | Workers static assets: 20k files, 25 MiB each | [Cloudflare Docs](https://developers.cloudflare.com/workers/platform/limits/) | 2026-12-22 | 2026-12-23 | high |
| [4] | Workers Builds Free: 3,000 min/month | [Cloudflare Docs](https://developers.cloudflare.com/workers/ci-cd/builds/limits-and-pricing/) | 2026-10-28 | 2026-12-23 | high |
| [5] | Workers `_redirects` limits | [Cloudflare Docs](https://developers.cloudflare.com/workers/static-assets/redirects/) | 2026-08-25 | 2026-12-23 | high |
| [6] | Pages apex domain must be a Cloudflare zone; subdomain CNAME allowed | [Cloudflare Docs](https://developers.cloudflare.com/pages/configuration/custom-domains/) | undated | 2026-12-23 | high (verified with [11]) |
| [7] | Workers custom domain needs an active Cloudflare zone | [Cloudflare Docs](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/) | 2026-12-22 | 2026-12-23 | high |
| [8] | Workers is the primary platform; Pages→Workers migration guide | [Cloudflare Docs](https://developers.cloudflare.com/workers/static-assets/migrate-from-pages/) | ~2026-08 | 2026-12-23 | medium |
| [9] | Web Analytics on by default for free domains from 2025-10-15; opt-out possible; EU visitors excluded | [Cloudflare Blog](https://blog.cloudflare.com/the-rum-diaries-enabling-web-analytics-by-default) | 2025-09-17 | 2026-12-23 | high (verified with [10]) |
| [10] | Users report analytics injected after a nameserver switch; Cloudflare staff: paid plans opt-in | [Hacker News](https://hn.svelte.dev/item/49322107) | undated | 2026-12-23 | medium |
| [11] | Pointing a domain to Pages: apex needs Cloudflare nameservers | [NameSilo](https://www.namesilo.com/questions/dns-and-email/how-do-i-point-a-domain-to-a-cloudflare-pages-website) | undated | 2026-12-23 | medium |
| [12] | GitHub Pages limits (1 GB, 100 GB/month soft); not for an online business | [GitHub Docs](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) | undated | 2026-12-23 | high |
| [13] | GitHub Pages logs visitor IPs | [GitHub Docs](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) | undated | 2026-12-23 | high |
| [14] | GitHub Pages has no custom HTTP headers | [GitHub Community](https://github.com/orgs/community/discussions/54257) | undated | 2026-12-23 | medium |
| [15] | GitHub Pages has no server-side redirects; meta-refresh workaround | [opensource.com](https://opensource.com/article/19/7/permanently-redirect-github-pages) | 2019-07 | 2026-12-23 | medium (old, consistent with [14]) |
| [16] | Netlify Free: 300 credits, 15 per deploy, 20 per GB | [Netlify Docs](https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/) | 2026-12-22 | 2026-12-23 | high |
| [17] | Codeberg git-pages: deploy, redirects, pretty-urls; v2 ends 2026-12-31 | [Codeberg Docs](https://docs.codeberg.org/codeberg-pages/) | undated | 2026-12-23 | high |
| [18] | Codeberg custom-domain TLS certificates not issued (2026 reports) | [Codeberg Community](https://codeberg.org/Codeberg/Community/issues/2655) | 2026 | 2026-12-23 | medium |
| [19] | codeberg.org offline after registrar hold, 2026-11-18 | [webhosting.today](https://webhosting.today/2026/11/24/namesilos-hold-took-codeberg-org-offline-while-its-servers-kept-running/) | 2026-11-24 | 2026-12-23 | medium |
| [20] | statichost.eu Hobby tier allowances | [statichost.eu](https://statichost.eu/pricing) | undated | 2026-12-23 | medium (snippet) |
| [21] | Caddy automatic HTTPS, renewal fallback to ZeroSSL, 30-day retry | [Caddy](https://caddyserver.com/docs/automatic-https) | undated | 2026-12-23 | high |
| [22] | Caddy `try_files` for clean URLs | [Caddy](https://caddyserver.com/docs/caddyfile/directives/try_files) | undated | 2026-12-23 | high |
| [23] | Let's Encrypt lifetimes 90→45 days by Feb 2028 | [Let's Encrypt](https://letsencrypt.org/2025/12/02/from-90-to-45.html) | 2025-12-02 | 2026-12-23 | high |
| [24] | Debian unattended-upgrades: security updates by default, no reboots | [Debian Wiki](https://wiki.debian.org/UnattendedUpgrades) | undated | 2026-12-23 | high |
| [25] | rrsync locks an SSH key to one directory; caveats | [Debian manpages](https://manpages.debian.org/unstable/rsync/rrsync.1.en.html) | undated | 2026-12-23 | high |
| [26] | Hetzner Cloud cheapest available plan €5.49/month excl. VAT | [Hetzner](https://www.hetzner.com/cloud/) | live page | 2026-12-23 | high |
| [27] | Hetzner second price rise 2026-06-15, average 99% (DE, new orders) | [heise online](https://heise.de/-11333037) | 2026-06-15 | 2026-12-23 | high |
| [28] | Hetzner price rise 2026-04-01 incl. existing products | [Tom's Hardware](https://www.tomshardware.com/tech-industry/hetzner-to-raise-prices-by-up-to-37-percent-from-april-1) | 2026-02 | 2026-12-23 | medium |
| [29] | Bunny Storage $0.01/GB, $1 minimum | [bunny.net](https://bunny.net/pricing/storage/) | undated | 2026-12-23 | high |
| [30] | Bunny CDN EU $0.01/GB, $1 minimum | [bunny.net](https://bunny.net/pricing/cdn/) | undated | 2026-12-23 | high |
| [33] | GitLab push mirror Free; overwrites diverged refs; "Keep divergent refs" | [GitLab Docs](https://docs.gitlab.com/user/project/repository/mirror/push/) | undated | 2026-12-23 | high |
| [34] | Codeberg discourages pull mirrors; 100 MB private limit | [Codeberg Docs](https://docs.codeberg.org/getting-started/faq/) | undated | 2026-12-23 | high |
| [35] | Codeberg froze new pull mirrors (2020) | [Codeberg Blog](https://blog.codeberg.org/mirror-repos-easily-created-consuming-resources-forever.html) | 2020-03-11 | 2026-12-23 | medium (old) |
| [36] | `git bundle` single-file format; `verify` checks format only | [Git](https://git-scm.com/docs/git-bundle) | undated | 2026-12-23 | high |
| [37] | restic backends; B2 via S3 API recommended | [restic Docs](https://restic.readthedocs.io/en/stable/030_preparing_a_new_repo.html) | undated | 2026-12-23 | high |
| [38] | `restic check --read-data-subset` | [restic Docs](https://restic.readthedocs.io/en/stable/045_working_with_repos.html) | undated | 2026-12-23 | high |
| [39] | rest-server `--append-only` | [restic / GitHub](https://github.com/restic/rest-server) | undated | 2026-12-23 | high |
| [40] | borg append-only and its caveats | [BorgBackup Docs](https://borgbackup.readthedocs.io/en/stable/usage/notes.html) | undated | 2026-12-23 | high |
| [41] | Hetzner Storage Box BX11 €3.20/month excl. VAT, 1 TB, snapshots | [Hetzner](https://www.hetzner.com/storage/storage-box/) | undated | 2026-12-23 | high |
| [42] | B2 $6.95/TB, 10 GB always free | [Backblaze](https://www.backblaze.com/cloud-storage/pricing) | undated | 2026-12-23 | high |
| [43] | B2 Object Lock at no extra fee | [Backblaze Docs](https://www.backblaze.com/docs/cloud-storage-object-lock) | 2023-11-22 | 2026-12-23 | high |
| [44] | CISA recommends the 3-2-1 backup rule | [CISA](https://www.cisa.gov/back-business-data) | undated | 2026-12-23 | medium (snippet) |
| [46] | Push-on-commit mirror to Codeberg via Actions | [Codeberg Recommendations](https://codeberg.org/Recommendations/Mirror_to_Codeberg) | undated | 2026-12-23 | medium |

## Staleness map

Computed by `recon_kit.py staleness`. Windows used: pricing 3 months, limits 1 month, policy, reliability and features 6 months.

| Claim | Class | Pub date | Re-check by |
|---|---|---|---|
| Cloudflare Web Analytics on by default [9] | policy | 2025-09 | **already past** (2026-03-01) |
| Let's Encrypt 45-day lifetime [23] | policy | 2025-12 | **already past** (2026-06-01) |
| Workers Builds 3,000 min/month [4] | limits | 2026-10 | **already past** (2026-11-01) |
| GitHub Pages limits [12] | limits | 2026-12 | 2027-01-01 |
| Workers static assets free [2]; Cloudflare Pages vs Workers status [8] | pricing / policy | 2026-11 / 2026-08 | 2027-02-01 |
| Netlify, Hetzner, Backblaze, Storage Box prices [16][26][41][42]; Codeberg TLS [18] | pricing / reliability | 2026-12 / 2026-09 | 2027-03-01 |
| GitLab push mirror on Free [33] | feature | 2026-12 | 2027-06-01 |

**The three past re-check dates are artefacts of old publication dates, not of stale reading.**

- [9] was read live today and confirmed by [10]. The Cloudflare page shows a 2026-07 modification date.
- [23] is a dated announcement whose policy is still in force.
- [4] was read live on 2026-12-23.

**The earliest real re-check is 2027-01-01** (GitHub Pages limits). Re-check prices before any paid option is chosen. As a select-shape report, the whole report should be refreshed before anyone acts on it after **June 2027**.
