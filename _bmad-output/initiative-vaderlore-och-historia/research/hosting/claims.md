---
topic: Static-site hosting and off-site backup for Väderlore P1
type: technical
decision: Pick one hosting + backup combination for P1 (spike 5, RT-13)
preset: standard
created: 2026-12-23T17:40
---

- (decision) Plan approved: technical/select, standard preset, 3 researchers breadth-first (static hosts; own server + object storage; backup tools/targets). Hard gates: build from git, custom domain+HTTPS, stable clean URLs/redirects, no analytics required, open formats/easy exit, within budget. Weights: cost 30, maintenance 30, lock-in 25, EU/GDPR 15.
- (decision) Folder bound to research/hosting per user instruction (overrides run_folder_pattern).
- (assumption) Budget (OQ-04): user said Cloudflare is likely free and they already run their own server hosting vejdemo.se; read as target ~0 kr/month marginal cost. Own server added as hosting candidate and backup target.
- (assumption) Repo has no git remote yet; a git host (GitHub/Codeberg/GitLab) must be chosen as part of the combination.
- (source) hosts-r1-1: Cloudflare docs/blog, GitHub docs, Netlify docs, Codeberg docs/issues, webhosting.today, statichost.eu (15 fetches)
- (source) selfhost-r1-1: Caddy, Let's Encrypt, Debian wiki/manpages, Hetzner, heise, Tom's Hardware, bunny.net, Cloudflare docs (13 sources)
- (source) backup-r1-1: GitLab, Codeberg, git-scm, restic, borg, Hetzner, Backblaze, CISA (13 sources)
- (source) lead spot-check: Cloudflare analytics default (HN), CF apex DNS (NameSilo), GitHub Pages headers/redirects (GitHub Community, opensource.com)
- (claim) ref=[2] status=verified class=pricing pub=2026-11 — Cloudflare Workers static asset requests are free and unlimited
- (claim) ref=[4] status=unverified class=limits pub=2026-10 — Workers Builds Free gives 3,000 build minutes/month
- (claim) ref=[7] status=verified class=feature pub=2026-12 — Workers custom domain requires an active Cloudflare zone (DNS on Cloudflare)
- (claim) ref=[6] status=verified class=feature pub=2026-12 — Pages apex domain must be a Cloudflare zone; subdomain CNAME allowed
- (claim) ref=[8] status=unverified class=policy pub=2026-08 — Cloudflare calls Workers its primary platform; Pages to Workers migration guide; no Pages EOL date
- (claim) ref=[9] status=verified class=policy pub=2025-09 — Cloudflare Web Analytics enabled by default on free domains since 2025-10-15, opt-out possible
- (claim) ref=[12] status=unverified class=limits pub=2026-12 — GitHub Pages 1 GB site, 100 GB/month soft bandwidth, not for online business
- (claim) ref=[14] status=verified class=feature pub=2026-12 — GitHub Pages supports no custom headers and no server-side redirects
- (claim) ref=[16] status=unverified class=pricing pub=2026-12 — Netlify Free 300 credits/month; 15 per production deploy, 20 per GB
- (claim) ref=[18] status=unverified class=reliability pub=2026-09 — Codeberg custom-domain TLS cert issuance failures reported Apr-Sep 2026
- (claim) ref=[21] status=unverified class=feature pub=2026-12 — Caddy auto-HTTPS with renewal fallback LE->ZeroSSL and 30-day retry
- (claim) ref=[23] status=unverified class=policy pub=2025-12 — Let's Encrypt cert lifetime 90->45 days by Feb 2028
- (claim) ref=[26] status=unverified class=pricing pub=2026-12 — Hetzner Cloud cheapest orderable plan EUR 5.49/month excl. VAT
- (claim) ref=[27] status=verified class=pricing pub=2026-06 — Hetzner raised prices 2026-04-01 and again 2026-06-15 (new orders, ~99% avg DE)
- (claim) ref=[29] status=unverified class=pricing pub=2026-12 — Bunny storage and CDN USD 0.01/GB each with USD 1/month minimum
- (claim) ref=[33] status=unverified class=feature pub=2026-12 — GitLab push mirroring is Free; default overwrites diverged refs; Keep divergent refs option
- (claim) ref=[34] status=unverified class=policy pub=2026-12 — Codeberg discourages pull mirrors and allows 100 MB private content
- (claim) ref=[41] status=unverified class=pricing pub=2026-12 — Hetzner Storage Box BX11 1 TB EUR 3.20/month excl. VAT
- (claim) ref=[42] status=unverified class=pricing pub=2026-12 — Backblaze B2 USD 6.95/TB, first 10 GB always free
- (claim) ref=[39] status=unverified class=feature pub=2026-12 — restic rest-server --append-only blocks deletion/modification of existing backups
- (decision) Recommendation: host on own existing server (Caddy + CI rsync), backup = second git remote + restic to B2 free tier + monthly restore CI job; 0 kr/month. Runner-up Cloudflare Workers static assets. Builder decides in summary.md.
- (event) Report hosting.md and summary.md written; mechanical citation check passed; semantic citation check, HTML briefing and doc_standards review pass not run this session (offered to user).
- (decision) Builder (2026-12-23): server is in the EU (movable, must stay in EU); web server unknown (story 2.5); repo private at start -> mirror on GitLab, not Codeberg. Builder approved recommended combination: own server + GitLab private push mirror + restic to B2 + monthly restore test, 0 kr extra. Signature line left for builder.
- (decision) Owner sign-off given in chat 2026-12-23; summary.md status set to signed-off
