# Digest selfhost-r1-1: self-hosting on own server, cheap EU fallback, Cloudflare hybrid

- Researcher: subagent selfhost-r1-1 (round 1)
- Date: 2026-12-23. All sources were accessed 2026-12-23.
- Method: web only, 16 tool calls, 13 sources read or searched. No project files were read.
- Scope: (1) deploying from git to an existing Linux server, and its maintenance; (2) a cheap EU VPS or object storage as fallback; (3) Cloudflare free plan in front of the own server.

## Findings

### 1. Self-hosting on the existing server

| # | Claim | Source URL | Publisher | Pub date | Conf. | Class |
|---|---|---|---|---|---|---|
| 1.1 | Caddy serves every site over HTTPS by default. It gets certificates for public domains from Let's Encrypt or ZeroSSL, redirects HTTP to HTTPS, and "keeps all managed certificates renewed" in the background. | https://caddyserver.com/docs/automatic-https | Caddy project | undated (live docs) | high | feature |
| 1.2 | Caddy's requirements: A/AAAA records point to the server, ports 80 and 443 are reachable, the data directory is writable and persistent, and the domain is in the config. The DNS challenge is an alternative that needs no open ports. | https://caddyserver.com/docs/automatic-https | Caddy project | undated | high | ops |
| 1.3 | If renewal fails, Caddy retries, switches challenge type, then falls back from Let's Encrypt to ZeroSSL. After that it backs off exponentially (at most 1 day between attempts) for up to 30 days. So a short CA outage needs no human action. | https://caddyserver.com/docs/automatic-https | Caddy project | undated | high | ops |
| 1.4 | Caddy `try_files` rewrites to the first file that exists, e.g. `try_files {path} {path}/ =404`. Adding `{path}.html` for extensionless clean URLs is my extrapolation from the documented syntax; the page has no such example. | https://caddyserver.com/docs/caddyfile/directives/try_files | Caddy project | undated | high (syntax) / medium (clean-URL pattern) | feature |
| 1.5 | Let's Encrypt is cutting the maximum certificate lifetime from 90 to 45 days by February 2028, and authorization reuse to 7 hours. A hard-coded 60-day renewal will no longer be enough. Clients should renew at about two thirds of the lifetime or use ARI. Consequence: hand-rolled certbot cron setups need checking. Caddy-style managed renewal (1.1) is the low-maintenance path. | https://letsencrypt.org/2025/12/02/from-90-to-45.html ; https://letsencrypt.org/docs/cert-lifetimes/ | Let's Encrypt (ISRG) | 2025-12-02; docs updated 2026-07 (per search snippet) | high | ops |
| 1.6 | On Debian, unattended-upgrades is enabled with `sudo dpkg-reconfigure unattended-upgrades`. The default configuration installs security updates only. Local config goes in `/etc/apt/apt.conf.d/52unattended-upgrades-local`. Logs are in `/var/log/unattended-upgrades/` and `/var/log/dpkg.log`. Reboots are not covered; `needrestart` identifies services that must restart. | https://wiki.debian.org/UnattendedUpgrades | Debian Wiki | undated (live wiki) | high | ops |
| 1.7 | rrsync locks an SSH key to rsync into one directory: `command="rrsync DIR"` in `authorized_keys`, with `-ro` and `-no-del` variants. It allows one directory per key and refuses `--copy-links` by default. Caveat: login bashrc runs before the forced command, so use a dedicated, unshared home and a simple shell such as dash. | https://manpages.debian.org/unstable/rsync/rrsync.1.en.html | Debian manpages (rsync upstream) | undated | high | security |
| 1.8 | Adding `no-pty,no-port-forwarding` options to the same key line is common hardening. I did not verify it in a source this run. | (none retrieved) | — | — | low | security |

The pattern that follows from 1.1–1.7: CI (GitHub Actions or Forgejo Actions) builds the site, then rsyncs it over SSH with a key locked by rrsync to the web root. Caddy serves the files with automatic HTTPS, and unattended-upgrades handles security patches. I did not retrieve a CI-vendor doc for the build-and-rsync step itself; see Leads.

Maintenance burden on a server the owner already runs: the extra work is one Caddy or nginx vhost, a DNS record, a deploy user and key, and a CI workflow. OS patching, uptime and monitoring are already the owner's job for the existing site, so the marginal effort is small. The total effort is not small: the owner carries uptime, patching and reboots. This is an inference from 1.3 and 1.6, not a sourced figure.

### 2. Cheap EU fallback

| # | Claim | Source URL | Publisher | Pub date | Conf. | Class |
|---|---|---|---|---|---|---|
| 2.1 | Hetzner Cloud page today: cheapest *available* plan is "Regular Performance (shared)" from **€5.49/month excl. VAT**. "Cost-Optimized" (€5.99) is marked "currently not available". Traffic is "generous" (no figure shown); IPv4 price not shown on that page. | https://www.hetzner.com/cloud/ | Hetzner | live page | high (price as shown) / low (traffic, IPv4) | pricing |
| 2.2 | Hetzner raised prices on 2026-04-01 for new orders *and existing* products (cloud, dedicated, storage). Reports put cloud increases at roughly 30–43%. | https://www.tomshardware.com/tech-industry/hetzner-to-raise-prices-by-up-to-37-percent-from-april-1 ; https://heise.de/-11185981 | Tom's Hardware; heise | 2026-02/03 | medium (percentages vary between outlets) | pricing |
| 2.3 | A second round took effect on 2026-06-15 at 08:00 CEST for new orders and rescales. Existing servers are exempt. The average increase was 99% at German locations. heise says IPv4 pricing did not change. | https://heise.de/-11333037 | heise online | 2026-06-15 | high | pricing |
| 2.4 | Hetzner Object Storage is S3-compatible, in FSN1, NBG1 and HEL1. Its FAQ says public URLs suit "smaller-scale use cases" and recommends a CDN in front. Neither the FAQ nor search results mention a static-website mode, custom domains or HTTPS on custom domains. Treat it as **not supported** until shown otherwise. Objects under 64 KB are billed as 64 KB. | https://docs.hetzner.com/storage/object-storage/faq/general/ ; https://docs.hetzner.com/storage/object-storage | Hetzner Docs | undated | medium | feature |
| 2.5 | Bunny Storage: Standard (HDD) **$0.01/GB/month** per region, Edge (SSD) $0.02/GB. EU regions include Stockholm, Frankfurt, London, Madrid and Prague. **$1/month minimum**. Traffic from storage to Bunny CDN is free. 14-day free trial, no permanent free tier. | https://bunny.net/pricing/storage/ | bunny.net | undated (© 2026) | high | pricing |
| 2.6 | Bunny CDN Standard network: **$0.01/GB** in Europe and North America. **$1/month minimum**. The pricing page does not mention free SSL on custom hostnames. | https://bunny.net/pricing/cdn/ | bunny.net | undated | high (price) / unverified (SSL) | pricing |
| 2.7 | Scaleway bucket-website docs returned HTTP 403. Its support for index documents, custom domains and HTTPS is unverified. OVHcloud's comparable docs say its website endpoints do not support HTTPS by default, which suggests S3 website modes often need a CDN for HTTPS on a custom domain. | https://docs.ovhcloud.com/en/guides/storage-and-backup/object-storage/s3-website | OVHcloud | undated | low (Scaleway) / medium (pattern) | feature |

Implied cost for a hobby site of under 1 GB and low traffic on Bunny storage plus CDN: about **$1–2/month**, because the minimums dominate. This is my calculation from 2.5 and 2.6.

### 3. Cloudflare free plan in front of the own server

| # | Claim | Source URL | Publisher | Pub date | Conf. | Class |
|---|---|---|---|---|---|---|
| 3.1 | In Full (strict) mode, Cloudflare validates the origin certificate. It must be valid, have a matching SAN, and be from a publicly trusted CA or the Cloudflare Origin CA. Otherwise visitors get a 526 error. The page diagrams two separately encrypted legs, visitor to Cloudflare and Cloudflare to origin. So Cloudflare terminates the visitor's TLS and can see the plaintext; this is inferred from the diagram, not stated. | https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/ | Cloudflare Docs | undated | high (requirements) / medium (termination wording) | security |
| 3.2 | When proxied, origin logs show a Cloudflare IP by default. The real IP is in `CF-Connecting-IP`. To restore it in nginx, use `set_real_ip_from` for each Cloudflare range plus `real_ip_header CF-Connecting-IP`. That range list "needs to be updated regularly", which adds a small maintenance item. Restored IPs are not authenticated; use Authenticated Origin Pulls or Cloudflare Tunnel if access depends on them. | https://developers.cloudflare.com/support/troubleshooting/restoring-visitor-ips/restoring-original-visitor-ips/ | Cloudflare Docs | undated | high | ops |

Trade-off: the proxy hides the origin IP and caches content. In exchange, a US provider sits in the request path and decrypts traffic, the origin's own logs become less useful unless IPs are restored, and the setup gets another moving part. I did not verify free-plan pricing, cache rules or the data-location statement this run.

## Summary per option

| Option | Monthly cost | Build from git | Custom domain + HTTPS | Lock-in / exit | Maintenance | EU location | Server logs |
|---|---|---|---|---|---|---|---|
| A. Own existing server, CI + rsync, Caddy | 0 kr marginal | Yes, via CI (Actions) or a post-receive hook | Yes, automatic with Caddy and Let's Encrypt | None (plain files plus rsync) | Low marginal, but the owner already carries OS, uptime and reboots | Wherever the server is (not verified) | Full, owner-controlled |
| B. Hetzner Cloud smallest VPS | from €5.49 excl. VAT (2.1) | Same as A | Same as A | None | Same as A, plus a new box to run | DE/FI | Full |
| C. Bunny Storage + CDN | ~$1–2 (minimums) | Via CI upload | Likely; SSL not verified | Low (static files) | Very low | EU storage regions; CDN is global | Bunny's logs, not raw (not verified) |
| D. A + Cloudflare proxy (free) | 0 kr (not verified) | Same as A | Yes (edge cert plus origin cert, Full strict) | Low (DNS sits at Cloudflare) | A + IP-range upkeep | Origin in EU, edge global, US company | Need real-IP restore |
| (Hetzner Object Storage) | — | — | Not evidenced | — | — | DE/FI | — |

## Leads

- Fetch the Hetzner price list in the Console or docs (the old price-adjustment URL now returns 404) for the exact Regular Performance SKU name, its IPv4 surcharge and VAT-inclusive price.
- Verify Bunny's free SSL on custom hostnames and whether it serves `index.html` from subdirectories (bunny docs: "Pull Zone > General"/"Edge Rules").
- Scaleway "Edge Services" docs, for HTTPS on a custom domain for bucket websites, and its price.
- Check GitHub Actions or Forgejo Actions docs, plus an established rsync-deploy action, for storing the deploy key as a secret and pinning `known_hosts`.
- Caddy `file_server` index behavior and the `redir` directive, to confirm that redirects for moved IRIs are a one-line rule.
- Cloudflare free-plan terms, and whether Cloudflare Pages or the proxy is the better fit; the parallel researcher presumably covers this.

## Could not find / unverified

- Exact Hetzner traffic allowance and IPv4 price for the €5.49 plan.
- Whether Hetzner Object Storage has any static-website, custom-domain or HTTPS mode. Nothing turned up, so it is treated as absent.
- Scaleway bucket website capabilities (docs returned 403).
- Primary-source wording that Cloudflare decrypts traffic at the edge. It is inferred from the diagram.
- A sourced estimate of hours per month for self-hosting maintenance. None is authoritative; the maintenance rating above is inference.
