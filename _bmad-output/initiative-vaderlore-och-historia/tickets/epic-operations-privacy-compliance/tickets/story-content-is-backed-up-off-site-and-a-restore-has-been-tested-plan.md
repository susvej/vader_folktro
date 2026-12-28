---
title: 'Content is backed up off-site and a restore has been tested'
type: feature
ticket: '1'
created: '2026-12-28'
status: done
route: full
risk: high
review: none
---

## What was built

- A push mirror to a private GitLab project, never forced (GitHub Actions pushes).
- An encrypted restic snapshot in Cloudflare R2 (EU) with bucket lock rules, after each
  push to `main` and on Mondays. R2 replaced Backblaze B2 on 2026-12-28.
- A monthly restore test with a healthchecks.io alarm.
- Restore and setup steps in README, "Backup and restore".

## Verification, 2026-12-28

- **Restore on a clean machine:** the restore test passed on a fresh GitHub runner
  (run 52361462143); all 12,552 files matched the live site.
- **Unreachable backup target:** with `RESTIC_REPOSITORY` pointed at a missing bucket,
  the test failed and reported the failure to healthchecks.io (run 52366027538).
- **Protected mirror:** GitLab accepted a new branch and tag with all of them protected.

## Not verified

- The owner has not followed the README restore steps by hand.
- The bucket lock rules were set up by the owner and not checked from the repository.
- The ticket's note asks for one more restore rehearsal before the launch gate.
