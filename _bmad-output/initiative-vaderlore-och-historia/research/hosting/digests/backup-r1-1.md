# Digest backup-r1-1: Off-site backup for a small git-only project

- Round: 1, researcher 1 (backup)
- Accessed: 2026-12-23 (all sources)
- Method: web only, this session. 13 sources read or searched. No project files were read.
- Decision served: choose an automated, off-site, open-format, low-maintenance backup at about 0 kr/month for a git repository of text files under 1 GB. The owner also has their own Linux server.

## Findings

Confidence: **high** means read directly in the official doc or pricing page. **medium** means an official page was found but is old or indirect, or the claim comes from search-result snippets. **low** means it comes from a third party or is inferred.

### A. Git mirroring as backup

| # | Claim | Source URL | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| A1 | GitLab push mirroring is available on the **Free** tier (GitLab.com, Self-Managed, Dedicated). It updates within 5 minutes of a push, or within 1 minute if only protected branches are mirrored. | https://docs.gitlab.com/user/project/repository/mirror/push/ | GitLab | undated (living doc) | high | feature / pricing |
| A2 | By default a GitLab push mirror **overwrites diverged refs** with the upstream, so a force-push or history rewrite propagates. Merged-and-deleted branches are also removed from the mirror. The option **"Keep divergent refs"** skips diverged refs and marks the update as failed. After creation it can be changed only through the API. | same | GitLab | undated | high (option) / medium (force-push behaviour inferred from "overwrites diverged refs") | feature |
| A3 | Codeberg FAQ: pull mirrors from other hosts "were problematic" and consumed "a vast amount of resources". The FAQ recommends **manual mirrors** (several remotes plus `git push --mirror`) instead. | https://docs.codeberg.org/getting-started/faq/ | Codeberg e.V. | undated (living doc) | high | policy |
| A4 | Codeberg **disabled creation of new (pull) mirrors** on codeberg.org on 11 March 2020. Existing mirrors keep syncing. The post said Codeberg might later allow them case by case. Whether this is still fully in force in Dec 2026 is unverified. The current FAQ still discourages pull mirrors and points to push. | https://blog.codeberg.org/mirror-repos-easily-created-consuming-resources-forever.html | Codeberg blog | 2020-03-11 | medium (old) | policy |
| A5 | Codeberg allows up to **100 MB of private content** for free-software contributors, and says it may be "unhappy" about media or commercial backups. Request resources before going past **750 MiB of git storage**. "Codeberg does not offer private hosting services." A public FOSS repo of under 1 GB fits. A private backup-only repo is borderline. | https://docs.codeberg.org/getting-started/faq/ | Codeberg e.V. | undated | high | policy |
| A6 | Several GitHub Actions mirror to Codeberg or any forge on push (roostorg/mirror, cssnr/mirror-repository-action, gitmeout). Codeberg's community "Mirror_to_Codeberg" page describes a push-on-commit Action. A plain workflow step that runs `git push --mirror` over SSH also works. Maintenance status of these Actions was not checked. | https://github.com/roostorg/mirror ; https://codeberg.org/Recommendations/Mirror_to_Codeberg ; https://davidbalishyan.github.io/blog/git/automation/2026/02/08/mirroring-github-codeberg.html | various (community) | 2026-02-08 (blog); others undated | medium | ops |
| A7 | `git bundle create backup.bundle --all` packs all refs and their reachable commits into **one file**: a packfile plus a ref header in Git's open format. It does **not** include the working tree, index, stash, config or hooks. To restore, run `git clone backup.bundle dir`. Incremental bundles are possible (e.g. `last..master`). | https://git-scm.com/docs/git-bundle | Git project | undated (current docs) | high | feature |
| A8 | `git bundle verify` checks the bundle format and that prerequisite commits exist, and exits nonzero if the bundle is invalid. The doc describes **no fsck-level object check**. For full verification, clone the bundle and run `git fsck --full` (that second step is standard practice, inferred and not stated on the page). Git docs advise git tooling (bundle/clone), not `cp -r`, for backups, because copying a live repo can corrupt it. | same | Git project | undated | high (verify) / medium (fsck step) | feature / ops |

**What a second git remote does NOT protect against (synthesis of A2, A7):** a mirror holds whatever the source holds. A `git push --mirror` or a default GitLab push mirror copies **force-pushes, history rewrites and branch deletions**, so a mistake becomes permanent on every remote within minutes. It also does not cover what lives outside git on the host (issues, CI config held by the host, secrets) or loss of the account. Copies that are versioned or append-only (dated bundles, restic/borg snapshots, storage snapshots) protect against this. A plain mirror does not. Confidence: medium, reasoned from the docs.

### B. Encrypted snapshot tools and targets

| # | Claim | Source URL | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| B1 | restic backends include local, **SFTP**, **REST server**, S3 and S3-compatible, **Backblaze B2**, Azure, GCS, Swift, and anything through **rclone**. Many targets with the same repo format means low lock-in. | https://restic.readthedocs.io/en/stable/030_preparing_a_new_repo.html | restic project | undated (stable docs) | high | feature |
| B2 | restic docs: "the recommended way to utilize Backblaze B2 is by using its **S3-compatible API**" rather than the native B2 backend, because of error handling. | same | restic project | undated | high | ops |
| B3 | The restic repo format is described in a public design document linked from the docs (open-source, documented format). The docs don't use the word "open standard". | same | restic project | undated | medium | feature |
| B4 | `restic check` by default verifies structure, **not** that pack files on disk are unmodified. `--read-data` reads all packs (bandwidth cost). `--read-data-subset n/t`, `x%` or `nS` spreads the full read over several runs. The docs recommend running check regularly and repairing on errors. | https://restic.readthedocs.io/en/stable/045_working_with_repos.html | restic project | undated | high | ops |
| B5 | restic **rest-server `--append-only`** "allows creation of new backups but prevents deletion and modification of existing backups". It is meant for when the backed-up machine is compromised. It installs via Docker (`restic/rest-server`), systemd units or a Go build. `--private-repos` isolates users. | https://github.com/restic/rest-server | restic project | undated | high | feature |
| B6 | **borg append-only** (`borg config repo append_only 1`, or `borg serve --append-only` in authorized_keys) stops a compromised client from destroying committed data. Prune and delete only tag data, and `compact` does nothing. A transactions log allows rollback. Caveat: any later non-append-only write (an admin prune or compact) permanently removes the tagged data. Run `borg check --verify-data` before compacting. Other tools such as `rm` bypass it, so only `borg serve` access should be allowed. | https://borgbackup.readthedocs.io/en/stable/usage/notes.html | BorgBackup project | undated (stable docs) | high | feature |
| B7 | **Hetzner Storage Box BX11**: **1 TB for €3.20/month excl. VAT** (€0.0051/h). It supports BorgBackup, restic, SFTP, rsync over SSH, WebDAV and SMB. 10 manual plus 10 automatic snapshots. Unlimited traffic. The page shows no effective date (© 2026). VAT depends on country (Swedish 25% would make it about €4.00, which is my calculation). | https://www.hetzner.com/storage/storage-box/ | Hetzner Online | undated (© 2026) | high | pricing |
| B8 | Storage Box snapshots can be manual or automatic (10/20/30/40 slots by tier) and are stored on the box itself. SFTP/SCP on port 22 and SSH on port 23 (port 23 needs OpenSSH-format keys). Up to 10 simultaneous connections. The docs **do not state** whether snapshots are protected from a client that holds the credentials. | https://docs.hetzner.com/storage/storage-box/general | Hetzner Online | undated | high (features) / unknown (immutability) | feature |
| B9 | **Backblaze B2**: from **$6.95/TB/month**, byte-hour billing, **first 10 GB always free**. Free egress up to 3× average monthly storage, then $0.01/GB. No minimum file size or duration fees. A repo under 1 GB therefore costs **$0/month** inside the free 10 GB. Note: a credit card is likely required at signup (unverified). | https://www.backblaze.com/cloud-storage/pricing | Backblaze | undated (read 2026-12-23) | high | pricing |
| B10 | **B2 Object Lock**: no extra fee. Governance mode (can be overridden with the right key capability) or compliance mode (no one can shorten it). Once enabled on a bucket it cannot be turned off. Available through the S3-compatible API. The page doesn't cover restic or rclone. | https://www.backblaze.com/docs/cloud-storage-object-lock | Backblaze | 2023-11-22 | high (B2) / low (restic interplay) | feature |

### C. "Tested restore" guidance

| # | Claim | Source URL | Publisher | pub_date | Conf. | Class |
|---|---|---|---|---|---|---|
| C1 | CISA's backup guidance for business and government lists **"Follow the 3-2-1 backup rule"** as a core step (3 copies, 2 media types, 1 off-site). The full text of the CISA pages was not read. The definition comes from secondary sources, which credit Peter Krogh (2005). | https://www.cisa.gov/back-business-data ; https://www.uschamber.com/co/run/technology/3-2-1-backup-rule | CISA; US Chamber of Commerce | undated | medium | policy |
| C2 | Secondary sources describe a **3-2-1-1-0** variant: plus 1 immutable or air-gapped copy and 0 errors on verification. | https://www.commvault.com/learn/3-2-1-backup-rule (search snippet) | Commvault (vendor) | undated | low | policy |
| C3 | restic's own guidance on regular `check` plus `--read-data-subset` (B4) is the closest authoritative "verify" step found. No official source with a "monthly restore drill" recipe was found. | see B4 | restic | undated | high (B4) / n/a | ops |

**A minimal restore test (proposal, synthesised and not taken from any one source):** a monthly scheduled job, e.g. a cron job on the owner's server or a scheduled CI workflow, that does the following:
1. `git clone --mirror <backup remote>` **or** `git clone <latest>.bundle`, then `git fsck --full`.
2. For a restic repo: `restic check --read-data-subset=1/4` (rotate n each month, so the whole repo is read every 4 months), then `restic restore latest --target /tmp/r` and diff against a fresh clone.
3. Build the site from the restored tree, and fail the job if the build or a URL smoke test fails.
4. Alert on failure (CI e-mail or a cron MAILTO).

### Option summary for the decision table

| Option | Monthly cost | Automation | Open format? | Lock-in | Maintenance | Restore |
|---|---|---|---|---|---|---|
| Second git remote (Codeberg or GitLab push mirror, or a GitHub Action running `git push --mirror`) | 0 kr | GitLab built-in push mirror (Free), or an Action, or a 2-remote push from the laptop | yes (git) | none (any git host) | very low | `git clone` |
| Dated `git bundle` files on own server and/or object storage | 0 kr (own server) | cron: `git bundle create $(date).bundle --all` | yes (git pack + header) | none | low (prune old files) | `git bundle verify`, then `git clone`, then `git fsck` |
| restic to own server via rest-server `--append-only` | 0 kr | cron or systemd timer | yes (documented repo format, OSS tool) | low (restic repo can be copied to any backend) | low to medium (password and key custody, prune policy) | `restic restore latest` |
| restic or borg to Hetzner Storage Box BX11 | ≈ €3.20 excl. VAT (≈ €4 with 25% VAT) | cron | yes | low | low | restore + check |
| restic to Backblaze B2 (S3 API) | $0 under 10 GB | cron | yes | low | low | restore + check; Object Lock is optional |

## Leads (for round 2 or synthesis)
- Possibly the strongest 0 kr combination: the git host as primary, **plus** a push mirror to a second forge (covers host loss), **plus** dated bundles or restic snapshots on the owner's own server, append-only if possible (covers force-push or deletion). Add B2's free 10 GB as an optional third copy.
- Check whether the owner's server already runs backups (e.g. vejdemo.se). If that server is in the same place as the laptop, it is not off-site for the laptop, but it is off-site from the git host.
- restic plus B2 Object Lock interplay (restic prune vs locked objects) is unverified and needs a search.
- Codeberg private-repo policy for a backup-only mirror. Public repos are fine for open data.
- GitHub Actions minutes for scheduled jobs on public repos (believed to be free, not verified this run).

## What I could not find / not verified
- An official 2026 confirmation of whether Codeberg now allows new pull mirrors (the only explicit freeze statement is from 2020).
- Whether Hetzner Storage Box snapshots are immutable from the client side.
- Exact effective dates for the Hetzner and B2 prices (both pages are undated. They were read live on 2026-12-23, so they are current as of today).
- The full text of CISA's 3-2-1 guidance (only titles and snippets).
- Whether B2 signup needs a credit card for free-tier-only use.
- An authoritative "restore drill" frequency recommendation.
