# Väderfolktro & väderhistoria: the knowledge graph and site

The site's Swedish name is **Väderfolktro & väderhistoria**: in Swedish, "folktro"
replaces "lore". Code names (the `vaderlore` package, the `vaderlore-*` commands) and
IRIs keep "vaderlore". The repository is `susvej/vader_folktro` on GitHub (public).

The content of the site is an RDF knowledge graph kept as **Turtle files in this
repository**. The files under `graph/` are the only content store: there is no
database, triple store or SPARQL endpoint in phase 1, and the site (story 2.5) is
generated from these files at build time.

## Layout

| Path | What it holds |
|---|---|
| `graph/ontology/vaderlore.ttl` | Classes and properties: `:Saying`, `:Source`, `:Attestation`, `:Verdict`, `:TestMethod`, `:WeatherRelatedEvent`, `:ClimatePeriod`, `:ClimateContext` and their properties |
| `graph/schemes/verdicts.ttl` | SKOS schemes: the four verdict values, the bases, the tiers T1–T3 and the four testability classes |
| `graph/schemes/events.ttl` | SKOS schemes: date precision (day, month, season, year), evidence types and calendars |
| `graph/shapes/shapes.ttl` | SHACL shapes the build check validates against (configuration, not content) |
| `graph/sayings/` | One file per saying, together with its attestations and verdicts |
| `graph/events/` | One file per weather-related event, together with its climate contexts |
| `graph/climate/` | One file per climate period (the Little Ice Age) |
| `graph/sources/` | One file per source, together with the agent behind the work |
| `graph/agents/agents.ttl` | Agents who made or checked content: translators, the site (`agent:vaderlore`, owner of our verdicts) and the builder (`agent:susanne`, who spot-checks tiers) |
| `src/vaderlore/` | The loader (`graph.py`), the build check (`check.py`) and the site builder (`site.py`, `site.css`) |
| `.github/workflows/site.yml` | CI: tests, check, build and deploy to GitHub Pages |
| `.github/workflows/backup.yml`, `restore-test.yml`, `tools/backup/` | Off-site backup and the monthly restore test (see "Backup and restore") |
| `tests/` | Tests and small fixture graphs |

## Setup

Requires [uv](https://docs.astral.sh/uv/). It installs Python 3.12 and the
dependencies (rdflib, pySHACL, pytest):

```sh
uv sync
```

## Run the check

```sh
uv run vaderlore-check
```

It prints `OK` with node counts and exits 0, or prints one `FAIL` line per problem,
naming the node, and exits 1. It checks:

- the SHACL shapes in `graph/shapes/`: every saying has one `:hasID`, its text, a
  primary source, at least one topic, a licence and provenance; every attestation has
  its source, locator, year, original wording and, when the original is not Swedish,
  a Swedish translation with who translated it; every source has a title, the copy
  consulted, a licence and the agent behind it; every saying has exactly one
  testability class; every verdict has a value from the four-value scale, a basis, an
  attribution and a date, and its conditions are Swedish text; a verdict whose basis is
  an external source also has its source, tier, tier reason, date accessed and
  cites-data flag, or rests (`prov:wasDerivedFrom`) on an external verdict that has
  them; and every tier names who proposed it or the person (`prov:Person`) who
  confirmed it; every event has a name, at most one text (Swedish, `@sv`), one date, exactly one precision, at most one calendar,
  one or more evidence types from the scheme, at least one topic and at least one
  source; and every climate context on an event or saying has its period and a cited
  source (a failure names the event or saying);
- that every `:hasID` is unique across the graph;
- that every text literal carries a language tag (`"..."@sv`, `"..."@en`). Typed
  values such as `"1917"^^xsd:gYear`, EDTF dates and IRIs are exempt, and so is
  `graph/shapes/`;
- that every event date is valid EDTF and its form fits its precision;
- that no event before 1722 has the evidence type instrumental (a range or decade counts
  from its start year).

Run the tests with `uv run pytest -q`.

## Adding content

1. **Source.** If the source is new, add `graph/sources/<slug>.ttl` with `:hasTitle`,
   `:hasEdition`, `:hasPublicationYear`, `dct:language`, `prov:wasAttributedTo` (an
   agent, typed `prov:Agent`), `dct:source` (the online copy you checked),
   `:accessedOn` and `dct:license`. Check the licence of the specific edition and scan.
2. **Saying.** Add `graph/sayings/<id>.ttl`. The file name, the `:hasID` value and the
   IRI `saying:<id>` use the same slug, typed `xsd:token`. Give the wording in
   `:hasText` with its language tag, at least one `:hasTopic` (a short English text
   `@en`; use the same text as other sayings and events on the same topic), the
   `:hasPrimarySource`, `prov:wasDerivedFrom` its attestation and `dct:license`.
3. **Attestation.** In the same file, add `attestation:<id>-<source>` with `:attests`,
   `:hasSource` and `prov:wasDerivedFrom` (both to the source), `:locator`,
   `:attestedDate` (`xsd:gYear`), `:originalText` copied **verbatim** with its language
   tag, and `dct:license`. If the original is not Swedish, add `:swedishText "..."@sv`
   and `:translatedBy` (and `:translationCheckedBy` once someone has checked it).
4. **Variants.** Link variants with `:variantOf` in one direction only. It is
   symmetric: the loader returns the link both ways.
5. Copy the existing red-sky files (`graph/sayings/the-sky-is-red-matt-16.ttl` and
   `graph/sayings/himmelen-ar-rod-matt-16.ttl`) as templates.
6. Run `uv run vaderlore-check` and fix what it names.

## Adding a verdict

A verdict is its own node, `verdict:<saying-id>-<whose>`, in the saying's file, linked
from the saying with `:hasTruthVerdict`. A saying can have several: ours, SMHI's,
Kerstin's. The red-sky files are the template.

1. **Every verdict** has `:hasVerdictValue` (`value:stammer`, `value:stammer-delvis`,
   `value:stammer-inte` or `value:kan-ej-avgoras`), `:hasBasis` (`basis:own-test`,
   `basis:external-source` or `basis:observation`), `prov:wasAttributedTo` the agent whose
   verdict it is (`agent:vaderlore` for ours) and `dct:date` (`xsd:date`). Add zero or
   more `:hasCondition "..."@sv`, one literal per condition, such as
   `"vid västliga vindar"@sv , "på mellanbreddgrader"@sv`. A condition must be supported
   by a source.
2. **An external verdict** (SMHI's, the Library of Congress's) has basis
   `basis:external-source` and is attributed to the publisher. It also gives
   `:verdictSource` (a `:Source` in `graph/sources/`, with its licence and publisher;
   a web page with no open licence gets
   `<http://rightsstatements.org/vocab/CNE/1.0/>`), `:hasTier` (`tier:t1`–`tier:t3`),
   `:tierReason` (`@sv` and/or `@en`: who stands behind the source and what kind of work
   it is), `:tierProposedBy` (who proposed the tier, often `agent:claude`) and/or
   `:tierConfirmedBy` (a person, typed `prov:Person`, never an AI agent), `:accessedOn` (`xsd:date`)
   and `:citesData` (`true` if the source cites data, `false` if it only asserts). Link and paraphrase
   the source; never copy its text. A tier needs at least one of `:tierProposedBy` and
   `:tierConfirmedBy`, and is never decided from the URL alone. Confirming is an optional
   spot-check: the builder does not confirm every tier, and adds `:tierConfirmedBy` only
   to tiers that have been checked.
3. **Our verdict resting on an external verdict** also has basis `basis:external-source`,
   but instead of repeating those fields it gives `prov:wasDerivedFrom` the external
   verdict, so the tier assessment is kept in one place. The check accepts a verdict
   with external basis when it has either all the fields or `prov:wasDerivedFrom` a
   complete external verdict.
4. **On the saying**, set exactly one `:hasTestabilityClass` (`testability:historical-data`,
   `testability:observation`, `testability:prior-work` or `testability:not-testable`).
   Only once the saying has been tested, add `:literalClaim` (Ordagrant) and `:testableClaim`
   (Testbart), each one Swedish text `@sv`. A minimal test description is a
   `:TestMethod` with `:hasDescription "..."@sv`, linked with `:hasPossibleTestMethod`.
5. Run `uv run vaderlore-check` and fix what it names.

The values are SKOS concepts in `graph/schemes/verdicts.ttl`. The shapes list the
allowed concepts with `sh:in`, so a new concept goes into both files (a test checks
that they agree).

## Adding an event

A weather-related event is `event:<slug>` in `graph/events/<slug>.ttl`.
`graph/events/1658-crossing-of-the-belts.ttl` is the template. Take the facts from the
signed-off seed sheet (`research/history-seeds/seed-sheet.md`), not from memory.

1. **Sources.** Add each source to `graph/sources/` as for a saying (title, the copy
   consulted, licence, the agent behind it). A source with no open licence gets a
   rightsstatements.org IRI: `<http://rightsstatements.org/vocab/CNE/1.0/>` when its rights
   were not evaluated, `<http://rightsstatements.org/vocab/InC/1.0/>` when it states that
   reuse is restricted. Put the proposed tier and its reason in the file's header comment.
2. **The event.** Give it `rdfs:label` (Swedish and English), `:hasText` (see below),
   `dct:source` (each source it rests on) and at least one `:hasTopic`: a short English text `@en`, the same text
   sayings on that topic use, so that the event and the sayings reach each other.
3. **The date.** `:hasDate` is an EDTF literal typed `edtf:EDTF`
   (`@prefix edtf: <http://id.loc.gov/datatypes/edtf/>`), always in the **Gregorian**
   calendar, so it can be matched against today's date. Set exactly one
   `:hasDatePrecision`; the date's form must fit it:

   | Precision | Form | Example |
   |---|---|---|
   | `precision:day` | `YYYY-MM-DD` | `"1658-02-09"^^edtf:EDTF` |
   | `precision:month` | `YYYY-MM` | `"1867-05"^^edtf:EDTF` |
   | `precision:season` | `YYYY-21` spring, `-22` summer, `-23` autumn, `-24` winter | `"1658-24"^^edtf:EDTF` |
   | `precision:year` | `YYYY` | `"1722"^^edtf:EDTF` |
   | `precision:years` | `YYYY/YYYY`, first year before the last | `"1867/1869"^^edtf:EDTF` |
   | `precision:decade` | `YYYX` | `"175X"^^edtf:EDTF` (the 1750s) |

   A winter that spans two years takes the year of its January: December 1657 to
   February 1658 is `"1658-24"^^edtf:EDTF`.

   A range of whole years such as 1867–69 is `"1867/1869"^^edtf:EDTF` with
   `precision:years`; the site shows "1867–1869". A decade is `"175X"^^edtf:EDTF` with
   `precision:decade`; the site shows "1750-talet". The pre-1722 rule (step 5) uses the
   start year.
4. **The calendar.** `:hasCalendar` (at most one) is the calendar the sources use:
   `calendar:julian`, `calendar:gregorian` or `calendar:swedish-1700-1712`. Omit it when
   the sources do not state the calendar; do not guess one. Sweden was Julian until 1753
   (with its own calendar in 1700–12); Denmark and Norway were Gregorian from 1700. Convert
   the date to Gregorian for `:hasDate` and give the date as the sources state it in
   `:sourceDate "30 januari 1658 (g.s.)"@sv`.
5. **Evidence.** One or more `:hasEvidenceType`: `evidence:instrumental`,
   `evidence:documentary` (documentary or chronicle) or `evidence:proxy` (proxy or
   reconstruction). Never instrumental before 1722: the Uppsala series starts then.
6. **Climate context (only with a source).** To link the event (or a saying) to a climate
   period in `graph/climate/`, add a `:ClimateContext` node and link it with
   `:hasClimateContext`. It needs `:climatePeriod`, at least one `:citedSource` (the source
   that makes the link) and, ideally, `:uncertainty "..."@sv`. Without a source, there is
   no climate link: "none" is the right default. Never link a period directly.
7. **The text.** `:hasText "..."@sv`, at most one per event, is the short factual story the
   event page shows first (FR-HIS-01, NFR-UX-01). Write it in Swedish, in your own words,
   history-book style: third person, past tense, no invented scenes, dialogue or drama,
   and no moral at the end. Keep it to about 100 words (a test fails above 110). Every
   claim must rest on a source in `dct:source`, following the seed sheet's verdict and
   framing; copy nothing from a source. Attribute figures ("enligt SMHI"), and where
   sources disagree on a date or a toll, give both. Name a climate period only when the
   event carries it as a climate context with a cited source.
8. Run `uv run vaderlore-check` and fix what it names.

The page lists the sayings that share a topic with the event, or says that none exists
yet, and then the other events on the same topics.

The precision, evidence and calendar values are SKOS concepts in
`graph/schemes/events.ttl`, listed in the shapes with `sh:in`; a new concept goes into
both files.

**Every content change is a git commit.** The repository is the master copy of the
content; a change that is not committed does not exist.

## The IRI base

The site's base is `https://vader.vejdemo.se/` (OQ-09, decided 2026-12-24). It is set
in one place, `[tool.vaderlore] base-iri` in `pyproject.toml`. The Turtle files keep
the placeholder base `https://example.org/vaderlore/`, and the loader rewrites every
IRI under the placeholder to the configured base when the graph is loaded. A saying's
IRI is `https://vader.vejdemo.se/saying/<id>`, and that is also its page address.

## Build the site

```sh
uv run vaderlore-site            # writes site/
uv run vaderlore-site --out DIR  # or another directory
```

The builder loads the graph and runs the same check as `vaderlore-check`; if the graph
fails, it prints the problems, exits 1 and writes nothing. Otherwise it writes plain
HTML with four scripts of its own and no third-party resources:

| Path | Page |
|---|---|
| `index.html` | Start page: Dagens ordspråk with a guess and a reveal, and the day's history item. Holds every scheduled day and 90 fallback sayings, all hidden |
| `today.js` | Shows the block for the visitor's own date; stores and sends nothing |
| `weather.js` | Shows today's weather beside the same date in earlier years, under "Dagens väder"; reads only this site's `vader/` files and hides when they are missing or over six hours old |
| `vader/MM-DD.json` | The history of each date for Stockholm and Uppsala (`vader/idag.json`, today's weather, is written by `uv run vaderlore-weather`, not by the build) |
| `alla/index.html` | Links to every saying, with a filter panel: topic, month, day, day name, source, language and free text in the wording and translation. Month and day cover only sayings with a calendar day. Translations show under their wording |
| `historia/index.html` | Every event on one timeline, oldest first, with filters (`events.js`) for free text, month and year. A season event matches its months; a year or range event is hidden while a month is chosen |
| `filter.js` | Shows the panel and hides the lines that do not match; without it the whole list shows. Stores and sends nothing |
| `saying/<id>/index.html` | One page per saying, at the path of its IRI: text, language, topics, source and licence, verdicts, attestations, climate context, variants, same-topic links |
| `event/<id>/index.html` | One page per event: Swedish name, date with precision and the calendar of the sources, evidence types, sources and licences, climate context |
| `om-sajten/index.html` | Om sajten (`about.py`): the dedication, numbers and graphs from the graph, bird sayings with paintings (`om/`, also shown on each of those sayings' own pages). A saying that names a saint, a particular plant or an animal also shows a picture of it (`graph/images/sayings.ttl`, written by `tools/saying-pictures/apply.py`), how the site was made and tested, and SMHI's *Kuriosa om väder* as precedent |
| `kallor/index.html` | Källor: every source and dataset with its licence |
| `404.html`, `site.css` | The not-found page and the one stylesheet |

Every page is `lang="sv"` and links to the corrections address,
`[tool.vaderlore] corrections-email` in `pyproject.toml`. The same commit always gives
byte-identical output (no timestamps, sorted lists). The output directory is replaced
on each build; the builder refuses to replace a non-empty directory that it did not
build (it marks its own with `.vaderlore-site`). Licence IRIs get Swedish labels from
`LICENCE_LABELS` in `site.py`; an unknown licence is shown as its IRI, so add a label
when a new licence appears.

To look at the site locally: `uv run python -m http.server -d site 8000` and open
<http://localhost:8000/>.

## Deploy

The site is served by GitHub Pages at <https://vader.vejdemo.se/> (changed from the
own server on 2026-12-24; see `research/hosting/summary.md`). GitHub Actions
(`.github/workflows/site.yml`) runs on every push: install, `pytest`,
`vaderlore-check`, `vaderlore-site --out site`, and prints a fingerprint of the built
tree. On `main` (push, manual run and every hour) it then fetches today's weather from
SMHI (`uv run vaderlore-weather`, settings in `weather.toml`; a failure never blocks the
deploy), uploads `site/` and deploys it to Pages. No secrets are needed. GitHub may delay
hourly runs and stops them after 60 days without activity in the repository.

GitHub Pages sends no custom headers and does no server-side redirects. So the
Content-Security-Policy and referrer policy are `<meta>` tags in every page, and a moved
IRI can only get a meta-refresh page. Pages answers `/saying/<id>` with a 301 to
`/saying/<id>/`, which then serves `index.html`.

One-time setup (the builder does this; it needs access to DNS and GitHub):

1. **Verify the domain** (GitHub → your settings → Pages → Add a domain). Add the TXT
   record GitHub shows, `_github-pages-challenge-susvej.vader` in the `vejdemo.se`
   zone, and keep it there.
2. **DNS.** `CNAME` record `vader` → `susvej.github.io.`
3. **Pages source.** Repository → Settings → Pages → Build and deployment → Source:
   **GitHub Actions**.
4. **Custom domain.** Same page: enter `vader.vejdemo.se`, save, wait for the DNS
   check, then tick **Enforce HTTPS** once the certificate is issued.
5. **First deploy.** Push to `main`, or run the workflow by hand (Actions → site → Run
   workflow). Then open <https://vader.vejdemo.se/saying/himmelen-ar-rod-matt-16> on a
   phone and a desktop.

The earlier own-server setup (Caddyfile, nginx notes, rsync deploy script) is in the git
history at commit `6d1288c`, under `deploy/`.

## Backup and restore

The repository is the master copy of everything. The site is built from it, so a backup
of the repository is a backup of the site.

| Copy | Where | Made | What it protects against |
|---|---|---|---|
| Primary | GitHub, `susvej/vader_folktro` | | |
| Mirror | A private GitLab project (plain git) | Every push, and Mondays | Losing GitHub. It never forces or deletes, so it keeps what GitHub loses |
| Snapshot | Cloudflare R2 (EU), encrypted with [restic](https://restic.net) | Every push to `main`, and Mondays | Losing both git hosts, or a damaged history. Earlier snapshots are kept |
| Restore test | GitHub Actions, `restore-test.yml` | The 3rd of each month | Backups that cannot be restored |

The restore test restores the latest snapshot on a fresh machine, clones the mirror,
runs `git fsck` on both, builds the site from the snapshot and compares every file with
the live site. healthchecks.io sends an email if it fails or does not run.

Not backed up, because it can be fetched or made again: the page images in
`corpus/.cache/`, the embeddings file, the GitHub settings and DNS records (see
"Deploy") and the keys and secrets (see "One-time setup" below).

**The restic password** is in the owner's password manager and on a printed sheet at
home. Without it the R2 copy cannot be read, and nobody can reset it. GitHub holds it
as a secret, which cannot be read back.

### Restore from the GitLab mirror

This needs only [git](https://git-scm.com/downloads) and your GitLab login.

1. In the GitLab project, choose **Code** and copy the **HTTPS** address.
2. In a terminal: `git clone <address> vader_folktro`
3. Go to "Build the restored site" below.

### Restore from the Cloudflare snapshot

This needs [git](https://git-scm.com/downloads),
[restic](https://github.com/restic/restic/releases) (on Windows, unzip it and rename the
program to `restic.exe`), the restic password, and your Cloudflare login.

1. In Cloudflare, open **Storage & databases** > **R2** > **Overview**, choose the backup
   bucket, then **Settings**. Note the **S3 API** address. It ends in the bucket's name.
2. Back on the R2 overview, under **Account Details**, choose **Manage** next to **API
   Tokens** and create a token with the permission **Object Read only** for that bucket.
   Copy the **Access Key ID** and **Secret Access Key**.
3. Open PowerShell in an empty folder and type these lines, with your own values. Type
   them yourself; do not send the key or password to anyone.

   ```powershell
   $env:AWS_ACCESS_KEY_ID = "<Access Key ID>"
   $env:AWS_SECRET_ACCESS_KEY = "<Secret Access Key>"
   $env:AWS_DEFAULT_REGION = "auto"
   $env:RESTIC_REPOSITORY = "s3:<the S3 API address>"
   .\restic.exe --no-lock snapshots
   .\restic.exe --no-lock restore latest --target restored
   git clone restored/repo.git vader_folktro
   ```

   restic asks for the password. `--no-lock` is needed because the key can only read.
   To go further back, use an ID from `snapshots` instead of `latest`.

### Build the restored site

Install [uv](https://docs.astral.sh/uv/), then:

```sh
cd vader_folktro
uv sync --locked
uv run vaderlore-check
uv run vaderlore-site --out site
```

`site/` is the whole website, plain files that any web host can serve. To publish it on
GitHub Pages again, push the folder `vader_folktro` to a new GitHub repository and
follow "Deploy".

### When a backup job fails

- **"the mirror did not take every ref"**: a branch or tag was rewritten on GitHub. The
  new version is saved in GitLab under `diverged/`. If the rewrite was meant, delete the
  old branch in GitLab (**Code** > **Branches**); the next run copies the new one. If it
  was not meant, the old version in GitLab is your way back.
- **The restore test**: open the run under **Actions** on GitHub; the last `==` line
  says which step failed. "files do not match" right after a push usually means the
  deploy had not finished: run the test again.

### One-time setup

Do these once, or again if an account is replaced. The names must be exactly as written.
In GitHub, "variables" and "secrets" are under the repository's **Settings** >
**Secrets and variables** > **Actions**.

**A. The restic password**

1. In your password manager, make a new entry "Väderfolktro restic password" with a
   generated password of at least 24 characters.
2. Print it, or write it on paper, and keep the sheet at home with other important
   papers.
3. In GitHub, **New repository secret**: name `RESTIC_PASSWORD`, value the password.

**B. Cloudflare R2**

1. Sign in at <https://dash.cloudflare.com>. Open **Storage & databases** > **R2** >
   **Overview**. The first time, go through the checkout that adds the R2 subscription.
   The first 10 GB are free.
2. **Create bucket**. Name it `vaderfolktro-backup`. Under **Location** choose **Specify
   jurisdiction** and **European Union (EU)**; this cannot be changed later. Keep the
   **Standard** storage class and create the bucket.
3. Open the bucket > **Settings** and copy the **S3 API** address. It looks like
   `https://<account id>.eu.r2.cloudflarestorage.com/vaderfolktro-backup`.
4. In GitHub, on the **Variables** tab, **New repository variable**: name
   `RESTIC_REPOSITORY`, value `s3:` followed by that address, with nothing between.
5. Lock the backup files, so that the GitHub key cannot delete or overwrite them. In the
   bucket's **Settings**, find **Bucket lock rules** and use **Add rule** five times. Give
   each the retention **indefinitely**:

   | Rule name | Prefix |
   |---|---|
   | `data` | `data/` |
   | `index` | `index/` |
   | `keys` | `keys/` |
   | `snapshots` | `snapshots/` |
   | `config` | `config` |

   Do **not** add a rule for `locks/` or one without a prefix: restic must be able to
   delete its temporary lock files. Then **Save changes**.
6. Back on the R2 overview, under **Account Details**, choose **Manage** next to **API
   Tokens** > **Create Account API token**. Name `vaderfolktro-backup`, permission
   **Object Read & Write** (not an Admin one, which could remove the locks), limited to
   the bucket `vaderfolktro-backup`, no expiry. Create it.
7. The page shows the values once. In GitHub, add the secrets `R2_ACCESS_KEY_ID` (the
   **Access Key ID**) and `R2_SECRET_ACCESS_KEY` (the **Secret Access Key**). The
   "Token value" is not needed.

**C. GitLab**

1. Sign up at <https://gitlab.com/users/sign_up>. Turn on two-factor sign-in.
2. **Create new** (the plus, top) > **New project/repository** > **Create blank
   project**. Name `vader_folktro`, visibility **Private**, and **untick "Initialize
   repository with a README"**.
3. On the project page choose **Code** and copy the **SSH** address
   (`git@gitlab.com:<you>/vader_folktro.git`). In GitHub, add the variable
   `GITLAB_SSH_URL` with that value.
4. Make a key for GitHub. In PowerShell, in your home folder:

   ```powershell
   ssh-keygen -t ed25519 -C github-backup -f vader-mirror-key
   ```

   Press Enter twice for no passphrase. You get `vader-mirror-key` (private) and
   `vader-mirror-key.pub` (public).
5. In GitLab: the project > **Settings** > **Repository** > **Deploy keys** > **Add new
   key**. Title `github-backup`, paste the content of `vader-mirror-key.pub`, tick
   **Grant write permissions to this key**, and add it.
6. In GitHub: add the secret `GITLAB_DEPLOY_KEY` with the whole content of
   `vader-mirror-key`, including the BEGIN and END lines (open it in Notepad).
7. Delete both files: `Remove-Item vader-mirror-key, vader-mirror-key.pub`

**D. After the first mirror run** (the branches must exist first)

1. GitLab project > **Settings** > **Repository** > **Branch rules** > **Add branch
   rule**: pattern `*`, **Create wildcard**, **Create branch rule**. In the rule, set
   **Allowed to push and merge** to include the deploy key `github-backup`, and leave
   **Allowed to force push** off.
2. Same page, **Protected tags** > **Add new**: tag `*`, **Allowed to create**: the
   deploy key `github-backup`, **Protect**.

**E. The alarm**

1. Sign up at <https://healthchecks.io> (free) with the email address that should get
   the alarm.
2. **Add Check**. Name `vaderfolktro restore test`, **Period** 31 days, **Grace Time**
   3 days.
3. Copy the check's ping URL and add it in GitHub as the secret `HC_PING_URL`.

## Weather data pipeline

The long weather series feed the site and the verdicts through one pipeline (story 5.1).
Raw series stay files, described in the graph with DCAT; the graph stores only the
derived results that a verdict or a page uses, each a `sosa:Observation` with PROV-O
provenance to the run, the script and the dataset (spike 2.1).

| Path | What it holds |
|---|---|
| `data/raw/` | The raw series files as downloaded: Uppsala temperature, Stockholm temperature, Uppsala precipitation (station 97520) |
| `graph/datasets/` | Hand-written DCAT descriptions of the raw series (publisher, licence, landing page, credit line, processing statement, and a distribution with download URL, download date, version, local path and SHA-256), plus the places and publishers |
| `src/vaderlore/series.py` | Strict parsers for the three file formats |
| `src/vaderlore/pipeline.py` | The pipeline: checks, computes and writes |
| `data/derived/` | Generated: one CSV per series with the mean per calendar day of every variable (366 rows) |
| `graph/results/calendar-day-means.ttl` | Generated: the run, the script, the procedure, DCAT descriptions of the derived CSVs, and one derived result per series |

### Run it

```sh
uv run vaderlore-pipeline
uv run vaderlore-check
```

The pipeline reads each raw file from the `:localPath` of its distribution, checks it
against the SHA-256 there, parses it strictly and computes calendar-day means (missing
values left out; 29 February over leap years only; means to 2 decimals). Only if every
input passes, and the graph with the new results passes the check, does it write the
derived CSVs and `graph/results/calendar-day-means.ttl`. On any failure it prints
`FAIL` with the file and line, exits 1 and writes nothing.

The results in the graph are, one per series:

- `result:uppsala-temperature-observed-mean-0202`: Uppsala, 2 February, observed;
- `result:stockholm-temperature-raw-mean-0202`: Stockholm, 2 February, raw;
- `result:uppsala-precipitation-97520-mean-0727`: Uppsala, 27 July (Sjusovardagen).

Their IRIs are stable across reruns, so a verdict can point to them with
`:supportedBy`. Each rerun writes a new run node, `run:calendar-day-means-<UTC time>`,
recording the distributions used (with version, download date and checksum), the script
version and git commit, and the time. **Commit the code before you run the pipeline**:
if `src/vaderlore/` has uncommitted changes, the run records
`:uncommittedChanges true` and the pipeline prints a warning. A rerun on the same raw
files gives byte-identical CSVs.

To add a result to the graph, change the series registry (`SERIES` in
`src/vaderlore/pipeline.py`). To refresh a raw file, follow `data/README.md`, which also
gives the credit lines for each series.
