# Väderfolktro & väderhistoria: the knowledge graph and site

The site's Swedish name is **Väderfolktro & väderhistoria**: in Swedish, "folktro"
replaces "lore". Code names (the `vaderlore` package, the `vaderlore-*` commands) and
IRIs keep "vaderlore". The repository is `susvej/vader_folktro` on GitHub (private).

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
| `deploy/` | `deploy.sh` (rsync to the server), `Caddyfile`, and `NGINX.md` for nginx or Apache |
| `.github/workflows/site.yml` | CI: tests, check, build and deploy |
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
  confirmed it; every event has a name, one date, exactly one precision, at most one calendar,
  one or more evidence types from the scheme, at least one topic and at least one
  source; and every climate context on an event or saying has its period and a cited
  source (a failure names the event or saying);
- that every `:hasID` is unique across the graph;
- that every text literal carries a language tag (`"..."@sv`, `"..."@en`). Typed
  values such as `"1917"^^xsd:gYear`, EDTF dates and IRIs are exempt, and so is
  `graph/shapes/`;
- that every event date is valid EDTF and its form fits its precision;
- that no event before 1722 has the evidence type instrumental.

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
2. **The event.** Give it `rdfs:label` (Swedish and English), `dct:source` (each source
   it rests on) and at least one `:hasTopic`: a short English text `@en`, the same text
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

   A winter that spans two years takes the year of its January: December 1657 to
   February 1658 is `"1658-24"^^edtf:EDTF`.

   Ranges such as 1867–69 are not supported yet: date the event by its start or its
   central year, and say so in `:sourceDate`.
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
7. Run `uv run vaderlore-check` and fix what it names.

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
HTML with no scripts and no third-party resources:

| Path | Page |
|---|---|
| `index.html` | Home: links to every saying and event |
| `saying/<id>/index.html` | One page per saying, at the path of its IRI: text, language, topics, source and licence, verdicts, attestations, climate context, variants, same-topic links |
| `event/<id>/index.html` | One page per event: Swedish name, date with precision and the calendar of the sources, evidence types, sources and licences, climate context |
| `om-sajten/index.html` | Om sajten / Källor: every source with its licence, and SMHI's *Kuriosa om väder* as precedent |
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

The site runs on the builder's own server in the EU (spike 1.5, option A). GitHub
Actions (`.github/workflows/site.yml`) runs on every push: install, `pytest`,
`vaderlore-check`, `vaderlore-site --out site`, and prints a fingerprint of the built
tree. On `main` (push or manual run) it then deploys with `deploy/deploy.sh`, which
rsyncs `site/` with `--delete` to the web root over SSH. If any deploy secret is
missing, the deploy step is skipped and the run still passes.

One-time setup (the builder does this; it needs access to the server, DNS and GitHub):

1. **DNS.** Add a record for `vader.vejdemo.se` pointing at the server (an `A`/`AAAA`
   record, or a `CNAME` to the server's host name).
2. **Web root.** On the server: `sudo mkdir -p /var/www/vader.vejdemo.se` and give it to
   a deploy user, e.g. `sudo adduser --disabled-password deploy-vader` and
   `sudo chown deploy-vader: /var/www/vader.vejdemo.se`.
3. **Web server.** With Caddy, add `deploy/Caddyfile` to the server's Caddyfile and
   reload; Caddy gets the certificate itself. With nginx or Apache, follow
   `deploy/NGINX.md` (certbot with its standard automatic renewal).
4. **Deploy key, restricted to the web root.** Make a key pair with no passphrase:
   `ssh-keygen -t ed25519 -N "" -C vader-deploy -f vader-deploy`. On the server, add the
   public key to `~deploy-vader/.ssh/authorized_keys` as one line:

   ```
   command="rrsync /var/www/vader.vejdemo.se",restrict ssh-ed25519 AAAA... vader-deploy
   ```

   `rrsync` ships with rsync 3.2.4 and later as `/usr/bin/rrsync`. On older Debian or
   Ubuntu it is only in `/usr/share/doc/rsync/scripts/rrsync.gz` and is not on the
   PATH: install it with
   `gunzip -c /usr/share/doc/rsync/scripts/rrsync.gz | sudo tee /usr/local/bin/rrsync >/dev/null && sudo chmod 755 /usr/local/bin/rrsync`,
   or write its full path in `command="/usr/local/bin/rrsync …"`. With it the key can only run rsync inside the web root, and paths are
   relative to it, so `DEPLOY_PATH` is `.`.
5. **GitHub secrets** (repository `susvej/vader_folktro`, Settings → Secrets and
   variables → Actions), or with `gh secret set NAME`:

   | Secret | Value |
   |---|---|
   | `DEPLOY_HOST` | the server's host name |
   | `DEPLOY_USER` | `deploy-vader` |
   | `DEPLOY_PATH` | `.` (with rrsync), otherwise `/var/www/vader.vejdemo.se` |
   | `DEPLOY_SSH_KEY` | the private key file `vader-deploy` |
   | `DEPLOY_KNOWN_HOSTS` | the output of `ssh-keyscan -t ed25519 <host>`, checked against the server's own key |
   | `DEPLOY_PORT` | optional, if SSH is not on port 22 |

6. **First deploy.** Push to `main`, or run the workflow by hand (Actions → site → Run
   workflow). Then open <https://vader.vejdemo.se/saying/himmelen-ar-rod-matt-16> on a
   phone and a desktop.

To deploy from your own machine instead, set the same variables in the shell and run
`bash deploy/deploy.sh site`.
