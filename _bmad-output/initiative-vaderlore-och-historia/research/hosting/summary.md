---
title: 'Summary and decision: hosting and backup for Väderlore P1'
ticket: spike-where-should-the-static-site-and-its-backups-run-at-what-cost (id 5)
covers: [RT-13]
related: [NFR-COST-01, NFR-DUR-03, NFR-OPS-01, NFR-PRIV-01, OQ-04, OQ-09]
report: hosting.md
status: signed-off (hosting amended 2026-12-24)
date: 2026-12-23
---

# Summary and decision: hosting and backup for Väderlore P1

> **Amended 2026-12-24: hosting is now C, GitHub Pages.** The builder chose GitHub Pages
> over the own server, at `vader.vejdemo.se`, with the domain verified on the GitHub
> account. The repository `susvej/vader_folktro` was made **public** the same day:
> Pages on a private repo needs GitHub Pro, which would break the 0 kr budget. Cost
> stays 0 kr/month. What this gives up, as the comparison below says:
> - **Headers.** No custom headers. The CSP and referrer policy are `<meta>` tags in
>   each page, and HSTS and frame-ancestors are lost.
> - **Redirects.** No server-side redirects, so a moved IRI only gets a meta-refresh.
> - **Logs.** GitHub (US, under the EU–US Data Privacy Framework) logs visitor IPs, and
>   the owner can't see those logs. The about page says so.
> - **P2.** No shared server for P2's triple store.
>
> **Backup:** the plan still holds, but with a public repo the mirror can be Codeberg
> as well as GitLab. The rest of this page is the original 2026-12-23 decision.

Full evidence, comparison tables and sources: [hosting.md](hosting.md). Claims ledger: [claims.md](claims.md).

> **Amended 2026-12-28 (story 8.1).** The snapshot goes to **Cloudflare R2** (EU), not
> Backblaze B2: the builder already has a Cloudflare account. The mirror is GitLab,
> pushed by GitHub Actions; Codeberg's terms now exclude mostly AI-written projects.
> See README, "Backup and restore".

## Budget (OQ-04)

The builder's answer at the plan gate (2026-12-23) was: *"I can host this on Cloudflare for nothing I think. We also have our own server, vejdemo.se is hosted there."*

This is recorded as a target of **0 kr/month in extra running cost** for hosting plus backup. The domain fee (OQ-09) is separate and not included.

## Comparison at a glance

| Option | Monthly cost | Build from git | Custom domain | Lock-in | Maintenance |
|---|---|---|---|---|---|
| **Hosting** | | | | | |
| A. Own existing server (Caddy + CI rsync) | 0 kr extra | Yes (CI) | Yes, auto-HTTPS | None | Low extra; the builder runs the server |
| B. Cloudflare Workers static assets | 0 kr | Yes (Workers Builds) | Yes, but DNS must move to Cloudflare | Low (DNS custody) | Very low; switch off default Web Analytics |
| C. GitHub Pages | 0 kr | Yes (Actions) | Yes | Low | Very low; no redirects or headers |
| D. Codeberg Pages | 0 kr | Yes | Yes | None | Higher (2026 TLS and outage problems) |
| E. Netlify Free | 0 kr, capped at about 20 deploys/month | Yes | Yes | Low | Medium (credit cap) |
| **Backup** | | | | | |
| 1. Second git remote (mirror) | 0 kr | Automatic on push | — | None | Very low; not a backup on its own |
| 2. restic → Backblaze B2 free tier | 0 kr (≤ 10 GB) | Scheduled job | — | Low (open repo format) | Low |
| 3. restic or git bundle → own server | 0 kr | cron | — | None | Low |
| 4. restic or borg → Hetzner Storage Box | €3.20/month excl. VAT | cron | — | Low | Low |

## Recommended combination

**Hosting: A, the own existing server. Backup: 1 + 2, plus a monthly restore test. Total extra cost: 0 kr/month.**

- **Hosting.** CI (on the git host) builds the site from the Turtle/TriG files and rsyncs it to the server. The deploy key is restricted to the web root. Caddy serves it with automatic HTTPS, clean URLs and redirects, so each saying's IRI opens its page. You get full server logs, no tracking, no third party in the path, and an easy route to P2's triple store on the same server.
- **Backup.** There are three copies on three providers:
  - the primary git host;
  - a private mirror on GitLab (push mirror with "Keep divergent refs");
  - a weekly encrypted restic snapshot in Backblaze B2's free 10 GB.

  A monthly CI job restores from the mirror and from restic, runs `git fsck`, builds the site and smoke-tests URLs. That job is NFR-DUR-03's tested restore.
- **Runner-up:** Cloudflare Workers static assets (0 kr). Choose it if you'd rather not depend on running the server. The domain's DNS moves to Cloudflare, Web Analytics must be switched off, and backup copy 3 then goes to the own server instead of B2.

**The builder's answers (2026-12-23):**

1. **Is the server in the EU?** Yes. It could be moved, but must stay in the EU (see the note below).
2. **Which web server does it run?** Unknown for now. Story 2.5 finds out. Use Caddy if it is free to choose. If the server keeps nginx or Apache, use certbot with its standard automatic renewal; don't schedule renewals by hand, because Let's Encrypt is cutting certificate lifetimes to 45 days.
3. **Will the repository be public?** No, not to start. So the mirror is **GitLab** (push mirror, "Keep divergent refs" on), not Codeberg: Codeberg allows only 100 MB of private content and does not offer private hosting. Keep the GitHub repo and both backups private, and encrypt the restic snapshots in B2.

**Why the server's location matters:** visitors' IP addresses in the server logs count as personal data under GDPR, and Kerstin's name is personal data too (NFR-PRIV-02). On a server inside the EU this is ordinary GDPR handling. On a server outside the EU it becomes a transfer to a third country, which needs extra legal grounds. Moving the server within the EU changes nothing.

## Recorded choice

- Hosting: [ ] A. Own server (recommended; chosen 2026-12-23) · [ ] B. Cloudflare Workers · [x] Other: **C. GitHub Pages, from 2026-12-24**
- Backup: [x] 1 + 2, a private GitLab push mirror + an encrypted restic snapshot in Backblaze B2, with a monthly restore test · [ ] 1 + 3, second git remote + own server · [ ] Other: ______
- Monthly cost of the chosen combination: **0 kr extra** (domain fee separate)

*The builder approved this combination in conversation on 2026-12-23.*

## Owner sign-off

I confirm the choice above against the budget (OQ-04).

**Signed:** Susanne (the builder, in chat) · **Date:** 2026-12-23

**Amendment of 2026-12-24 (GitHub Pages, public repository) approved:** Susanne (the builder, in chat) · **Date:** 2026-12-24
