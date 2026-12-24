---
title: 'The graph is published as a static Swedish site, live'
type: feature
ticket: '5'
created: '2026-12-24'
status: done
baseline_revision: 'b585d94234d9cc552a748189d5d776e1c2151abe'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/hosting/summary.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-WEB-03, FR-WEB-08, FR-WEB-09, NFR-LIC-01, NFR-LANG-01, NFR-ACC-01, NFR-ACC-02, NFR-PRIV-01, NFR-COST-01, NFR-DUR-01; INV-2, INV-4, INV-5, INV-6, INV-7

**Problem:** The graph passes its check but nothing renders it, so no saying or event can be seen by anyone, and the riskiest path (graph to public page) is unproven.

**Approach:** A small deterministic Python site builder reads the checked graph and writes plain static HTML: one page per saying and per event at the path of its IRI, an Om sajten / Källor page, all in Swedish with no scripts. It is deployed to the builder's own EU server (spike 1.5, option A) by CI from a private GitHub repository.

## Boundaries & Constraints

**Always:** INV-2: every source shown carries its licence. INV-4, INV-5, INV-6, INV-7 as in the initiative. Pages are built only from the graph files (FR-KG-01); the build refuses to run on a graph that fails `vaderlore-check`. Interface texts in Swedish; content shown in its tagged language. No JavaScript, no external fonts, CSS or images from third parties (NFR-PRIV-01). Same input gives byte-identical output (no timestamps, sorted order).

**Decisions (builder, 2026-12-24):**
- OQ-09: the IRI base is `https://vader.vejdemo.se/` (set in `pyproject.toml`), so a saying's IRI and page is `https://vader.vejdemo.se/saying/<id>`.
- Corrections address on every page: `susanne+vader@vejdemo.se`.
- Going live: a private GitHub repository (account susvej) with a GitHub Actions workflow that runs the tests and the check, builds the site and rsyncs it over SSH to the web root on the own server. The builder adds the deploy key and secrets on the server and in GitHub, and creates the DNS record for vader.vejdemo.se; pushing to GitHub is approved.

**Never:** No Dagens ordspråk, schedule, browsing, filters or search (epic-website-experience). No event story texts (epic 6 story 2). No triple store or SPARQL. No analytics, cookies or tracking. No changes to the ontology, shapes or check rules.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-WEB-03 | Saying page | Seed saying `himmelen-ar-rod-matt-16` | `saying/himmelen-ar-rod-matt-16/index.html` at the path of its IRI | No error expected |
| FR-WEB-03 | Event page | Event `1658-crossing-of-the-belts` | `event/1658-crossing-of-the-belts/index.html` | No error expected |
| NFR-LIC-01 | Credit shown | Any saying or event page | Shows its source(s) and licence(s), linked | No error expected |
| FR-WEB-08 | Källor lists all | A new source is added to a fixture graph and the site rebuilt | It appears on `om-sajten/index.html` with its licence; SMHI's Kuriosa om väder is acknowledged | No error expected |
| FR-WEB-09 | Corrections link | Every generated page | Contains the corrections `mailto:` link | No error expected |
| NFR-PRIV-01 | No trackers | Every generated page | No `<script>`, no third-party URLs in `src`/`href` of loaded resources | No error expected |
| NFR-LANG-01 | Swedish | Every generated page | `<html lang="sv">`; interface strings Swedish | No error expected |
| NFR-DUR-01 | Rebuildable | Two builds of the same commit (one from a fresh clone) | Byte-identical output trees | No error expected |
| FR-KG-01 | Bad graph | Graph failing the check | Build exits non-zero, writes nothing | Non-zero exit, problems printed |

</frozen-after-approval>

## Code Map

- `src/vaderlore/graph.py` -- reuse `load()`, `vocab()`, `configured_base()`, `variants_of`, `verdicts_of`, `sharing_topic`; do not change.
- `src/vaderlore/check.py` -- reuse `check_graph(loaded)` as the build gate; do not change rules.
- `pyproject.toml` -- set `[tool.vaderlore] base-iri = "https://vader.vejdemo.se/"` (graph files keep the `https://example.org/vaderlore/` placeholder; `load()` rebases it); add script `vaderlore-site`. Page paths are the IRI minus the base (`saying/<id>`, `event/<id>`). Check that existing tests still pass with the real base.
- `graph/sources/*.ttl` -- sources carry `:hasTitle`, `dct:license` (CC/PD/rightsstatements.org IRIs), `prov:wasAttributedTo`; sayings use `:hasPrimarySource`, events `dct:source`.
- `tests/fixtures/valid/` -- reuse as the site-build fixture; `tests/test_check.py` shows the `run()`/fixture pattern.
- `README.md` -- add "Build the site" and "Deploy" sections (secrets, deploy key restricted to the web root, DNS record, server setup).
- Not in the repo: corpus/, tools/, .claude/, _bmad/, skills-lock.json are untracked and belong to other work; never add them.

## Tasks & Acceptance

**Execution:**
- [x] `src/vaderlore/site.py` -- builder: load, gate on `check_graph`, render saying, event, home and `om-sajten` pages with stdlib `html` escaping into `site/` (or `--out`); Swedish licence labels for known licence IRIs, else the IRI -- FR-WEB-03/08/09, NFR-LIC-01
- [x] `src/vaderlore/site.css` (inlined or copied) -- one small responsive stylesheet, no external assets -- NFR-ACC-02
- [x] `pyproject.toml`, `.gitignore` -- `vaderlore-site` script; ignore `site/` -- NFR-DUR-01
- [x] `tests/test_site.py` -- one test per matrix row, plus determinism (two builds into temp dirs compared byte for byte)
- [x] `deploy/` -- `Caddyfile` for vader.vejdemo.se (static root, `index.html`, no logs beyond default), plus `deploy/NGINX.md` notes for nginx/Apache with certbot automatic renewal; `deploy/deploy.sh` (rsync `--delete` of `site/` to `$DEPLOY_USER@$DEPLOY_HOST:$DEPLOY_PATH` with `$DEPLOY_SSH_KEY`) -- NFR-COST-01
- [x] `.github/workflows/site.yml` -- on push to main and manual dispatch: setup uv, `uv run pytest -q`, `uv run vaderlore-check`, `uv run vaderlore-site --out site`, deploy via `deploy/deploy.sh` using repository secrets `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_PATH`, `DEPLOY_SSH_KEY`, `DEPLOY_KNOWN_HOSTS`; skip the deploy step when secrets are absent -- NFR-DUR-01, NFR-COST-01
- [x] `README.md` -- build and deploy sections

**Acceptance Criteria:**
- Verify case: WHEN a seed saying's IRI is opened on a phone and on a desktop, the site shall serve its Swedish page with source, licence and the corrections link, and no login prompt.

## Design Notes

- Each page is `<path>/index.html`, so any static server serves the clean IRI path without rewrite rules.
- Saying page: text with language, topics, primary source + licence, attestations (locator, original, Swedish), verdicts (value, basis, conditions), variants and topic-sharing items as links. Event page: Swedish label, date with precision and calendar (`sourceDate`), evidence types, sources + licences, climate context with cited source and uncertainty.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all tests pass
- `uv run vaderlore-site --out site` -- expected: exit 0, pages written
- Build twice from a fresh clone and `diff -r` -- expected: no differences

**Manual checks:**
- Open the deployed seed saying IRI on phone and desktop; inspect network requests: no third-party or tracking requests.

## Implementation Notes

- 2026-12-24: hosting moved to GitHub Pages at vader.vejdemo.se in commit 31c0bc3 (another session; amendment in research/hosting/summary.md, approved by the builder 2026-12-24). The own-server deploy files from 6d1288c were removed there.
- 2026-12-24: verify case confirmed by the builder: the seed saying's IRI opens on phone and desktop with source, licence and the corrections link, no login, and no requests outside vader.vejdemo.se.

## Review Triage Log

| # | Finding | Verdict | Route | Evidence |
|---|---------|---------|-------|----------|
| 1 | SMHI Kuriosa precedent hardcoded, shown without licence | medium | patch | String constants in `about_page()`; test skips it; INV-2/FR-KG-01. Moved into the graph as a `:Source`. |
| 2 | Home page lists every saying and event (browsing is out) | false | reject | A flat list of the few pages is a minimal home, not the browsing feature (ways of browsing by topic/date etc., OQ-11). |
| 3 | Workflow triggers on every branch | false | reject | Deploy still gated to main with all secrets; build-only CI on branches causes no bad outcome. |
| 4 | Deploy secrets in job-level env; actions pinned by tag | medium | patch | Private key visible to `uv sync`/pytest/build; scoped to gate and deploy steps. Tag pinning: common practice, rejected as low. |
| 5 | README rrsync path fails on older Debian/Ubuntu | low | patch | `command="rrsync …"` needs PATH; direct doc correction. |
| 6 | NGINX.md claims parity but lacks HSTS | low | patch | Caddyfile sets HSTS, nginx/Apache do not; direct doc correction. |
| 7 | `len(sources) == 8` breaks CI on a new source | medium | patch | CI runs pytest before deploy; count removed. |
| 8 | "No lore" test fails on legitimate content | medium | patch | English titles such as "folklore" would block deploys; restricted to interface text. |
| 9 | Duplicate language names on home page | low | patch | `home_page()` lacks the set used in `saying_page()`. |
| 10 | agents.ttl comment outdated | low | patch | Says working title until OQ-09; OQ-09 decided. |
| 11 | Plan checkboxes not ticked | — | reject | Plan file only, no code defect; ticked at completion. |
| 12 | Verify (live) not met | — | reject | Not a code defect: going live waits on the builder's DNS, server and secrets steps. |
