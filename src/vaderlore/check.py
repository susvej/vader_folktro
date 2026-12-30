"""Build check for the knowledge graph: ``uv run vaderlore-check``.

Runs the SHACL shapes in ``graph/shapes/`` plus scripted rules that SHACL
cannot state without listing every property or parsing a literal:

* every ``:hasID`` is unique across the graph (FR-KG-02);
* every literal in the content carries a language tag (NFR-LANG-02), unless its
  datatype is on an explicit allowlist of non-text types (dates, times, years,
  numbers, booleans, xsd:anyURI) or is xsd:token, the approved type of ``:hasID``.
  ``graph/shapes/`` is exempt: it is validator configuration, not content.
  EDTF dates (``edtf:EDTF``) are on the allowlist;
* every event date is valid EDTF and its form fits the event's precision
  (FR-HIS-02): day ``YYYY-MM-DD``, month ``YYYY-MM``, season ``YYYY-21`` to
  ``YYYY-24``, year ``YYYY``, a range of years ``YYYY/YYYY`` (start before end) and
  a decade ``YYYX`` (story 6.2);
* no event before 1722 carries the evidence type instrumental (FR-HIS-06): the
  Uppsala series, the first instrumental series, starts in 1722. A range or decade
  counts from its start year;
* every "spread everywhere, yet not true" story (story 4.5, FR-CNT-08) still holds: its
  motif is not a parent motif, each marked saying is still in it, the tested saying is
  marked and carries our verdict Stämmer inte, no marked saying has another verdict of
  ours, and the marked sayings are in at least three languages;
* a stored month of the schedule has one slot for each of its dates, and no variant
  group appears twice in a year (story 7.2).

It also fails on any file under ``graph/`` that is not Turtle (``.ttl``), since such
a file would never be loaded or checked (``.md`` notes are allowed).

Prints one line per failing node and exits 1; prints "OK" with node counts and
exits 0 when the graph passes.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, XSD, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCAT, OWL, PROV
from rdflib.term import Node

from vaderlore.graph import (GRAPH_DIR, LoadedGraph, assessed_by_motif, assessed_mates, is_parent_motif, load,
                             verdicts_of, vocab)
from vaderlore.testmethods import own_test

SH = Namespace("http://www.w3.org/ns/shacl#")
SOSA = Namespace("http://www.w3.org/ns/sosa/")  # derived results (story 5.1)

# The datatype of EDTF literals (Library of Congress), used by :hasDate (story 2.4).
EDTF = URIRef("http://id.loc.gov/datatypes/edtf/EDTF")

# The first year with an instrumental series: the Uppsala series starts in 1722 (FR-HIS-06).
FIRST_INSTRUMENTAL_YEAR = 1722

# Datatypes whose literals are not text in a language and so need no language tag.
NON_TEXT_DATATYPES = frozenset(
    XSD[name]
    for name in (
        "date", "dateTime", "dateTimeStamp", "time", "duration",
        "dayTimeDuration", "yearMonthDuration",
        "gYear", "gYearMonth", "gMonth", "gMonthDay", "gDay",
        "decimal", "integer", "nonNegativeInteger", "positiveInteger",
        "nonPositiveInteger", "negativeInteger", "long", "int", "short", "byte",
        "unsignedLong", "unsignedInt", "unsignedShort", "unsignedByte",
        "float", "double", "boolean", "anyURI",
        "token",  # the approved type of :hasID (modelling review, 2026-12-24)
        "hexBinary",  # SHA-256 checksums of data files (story 5.1)
    )
) | {EDTF}  # event dates (story 2.4)

# The EDTF forms the precision scheme allows, by the local name of the precision concept.
# "years" is an EDTF interval of whole years (start before end) and "decade" an EDTF
# decade with an unspecified last digit, such as 175X (story 6.2). A date outside these
# forms (other intervals, uncertainty marks, sub-year groupings other than the four
# seasons) is not supported and fails the check.
# A year before year 1 has a minus sign and counts astronomically: 480 BC is -0479.
_EDTF_FORMS = {
    "day": re.compile(r"^(-?[0-9]{4})-([0-9]{2})-([0-9]{2})$"),
    "month": re.compile(r"^(-?[0-9]{4})-([0-9]{2})$"),
    "season": re.compile(r"^(-?[0-9]{4})-(2[1-4])$"),
    "year": re.compile(r"^(-?[0-9]{4})$"),
    "years": re.compile(r"^(-?[0-9]{4})/(-?[0-9]{4})$"),
    "decade": re.compile(r"^([0-9]{3})X$"),
}
# How a form is named in a failure message.
_FORM_NAMES = {
    "day": "a day", "month": "a month", "season": "a season", "year": "a year",
    "years": "a range of years", "decade": "a decade",
}
_FORM_TEXT = "YYYY-MM-DD, YYYY-MM, YYYY-21..24 (season), YYYY, YYYY/YYYY (years) or YYYX (decade)"


@dataclass(frozen=True, order=True)
class Problem:
    node: str
    rule: str
    message: str

    def __str__(self) -> str:
        return f"FAIL {self.node} [{self.rule}] {self.message}"


def _name(graph: Graph, node: Node) -> str:
    try:
        return node.n3(graph.namespace_manager)
    except Exception:  # pragma: no cover - blank nodes etc.
        return str(node)


def shacl_problems(data: Graph, shapes: Graph) -> list[Problem]:
    conforms, results, _ = validate(
        data, shacl_graph=shapes, inference="none", allow_warnings=False, advanced=False
    )
    if conforms:
        return []
    def describe(result: Node) -> str:
        path = results.value(result, SH.resultPath)
        message = results.value(result, SH.resultMessage)
        text = str(message) if message is not None else "SHACL constraint violated"
        if path is not None:
            text = f"{_name(data, path)}: {text}"
        return text

    # A result nested under another with sh:detail (from sh:node, such as a climate
    # context checked from its event or saying) is folded into its parent's message, so
    # the failure names the node that carries the link and still says what is missing.
    nested = set(results.objects(None, SH.detail))
    problems = []
    for result in results.subjects(RDF.type, SH.ValidationResult):
        if result in nested:
            continue
        text = describe(result)
        details = sorted(
            f"{_name(data, results.value(d, SH.focusNode))} {describe(d)}"
            for d in results.objects(result, SH.detail)
        )
        if details:
            text += " [" + "; ".join(details) + "]"
        problems.append(Problem(_name(data, results.value(result, SH.focusNode)), "shacl", text))
    return problems


def duplicate_id_problems(data: Graph, base: str | None = None) -> list[Problem]:
    by_id: dict[str, set[Node]] = defaultdict(set)
    for node, value in data.subject_objects(vocab(base).hasID):
        by_id[str(value)].add(node)
    problems = []
    for value, nodes in sorted(by_id.items()):
        if len(nodes) > 1:
            names = sorted(_name(data, n) for n in nodes)
            for name in names:
                others = ", ".join(n for n in names if n != name)
                problems.append(
                    Problem(name, "unique-id", f':hasID "{value}" is also used by {others}')
                )
    return problems


def language_tag_problems(data: Graph) -> list[Problem]:
    problems = set()
    for s, p, o in data:
        if isinstance(o, Literal) and o.language is None and o.datatype not in NON_TEXT_DATATYPES:
            problems.add(
                Problem(
                    _name(data, s),
                    "language-tag",
                    f'{_name(data, p)} "{o}" has no language tag',
                )
            )
    return sorted(problems)


def edtf_form(value: str) -> str | None:
    """The precision an EDTF date's form expresses (day, month, season, year, years or
    decade), or ``None`` when it is not a valid date in one of those forms. Checks that
    the month and day exist, so ``1658-02-30`` and ``1658-13`` are not valid, and that a
    range of years starts before it ends, so ``1869/1867`` and ``1867/1867`` are not."""
    for form, pattern in _EDTF_FORMS.items():
        match = pattern.fullmatch(value)
        if not match:
            continue
        if form == "decade":
            return form
        year = int(match.group(1))
        if form == "years":
            return form if year < int(match.group(2)) else None
        if form == "day":
            try:
                # The Gregorian calendar repeats every 400 years; date() takes no year < 1.
                date(2000 + year % 400, int(match.group(2)), int(match.group(3)))
            except ValueError:
                return None
        elif form == "month" and not 1 <= int(match.group(2)) <= 12:
            continue  # 21-24 are seasons, matched next; 13-20 and 25+ fall through to None
        return form
    return None


def event_date_problems(data: Graph, base: str | None = None) -> list[Problem]:
    """Every event date is valid EDTF and its form fits the event's single precision
    (FR-HIS-02). A missing date or precision, or two, is left to the SHACL shapes."""
    v = vocab(base)
    precision_ns = str(v) + "precision/"
    problems = []
    for event in sorted(set(data.subjects(RDF.type, v.WeatherRelatedEvent))):
        dates = list(data.objects(event, v.hasDate))
        precisions = list(data.objects(event, v.hasDatePrecision))
        if len(dates) != 1:
            continue
        value = str(dates[0])
        form = edtf_form(value)
        if form is None:
            problems.append(Problem(
                _name(data, event), "edtf-date",
                f':hasDate "{value}" is not a valid EDTF date of the form {_FORM_TEXT} (FR-HIS-02)',
            ))
            continue
        if len(precisions) != 1 or not str(precisions[0]).startswith(precision_ns):
            continue
        precision = str(precisions[0])[len(precision_ns):]
        if precision in _EDTF_FORMS and precision != form:
            problems.append(Problem(
                _name(data, event), "edtf-date",
                f':hasDate "{value}" has the form of {_FORM_NAMES[form]}, but :hasDatePrecision is '
                f"{precision} (FR-HIS-02)",
            ))
    return problems


def event_year(value: str) -> int | None:
    """The (start) year of an EDTF date in a supported form, or ``None``: the first year
    of a range, and the first year of a decade (``175X`` is 1750)."""
    form = edtf_form(value)
    if form is None:
        return None
    if form == "decade":
        return int(value[:3]) * 10
    return int(_EDTF_FORMS[form].fullmatch(value).group(1))


def instrumental_problems(data: Graph, base: str | None = None) -> list[Problem]:
    """No event before 1722 has the evidence type instrumental (FR-HIS-06)."""
    v = vocab(base)
    instrumental = URIRef(str(v) + "evidence-type/instrumental")
    problems = []
    for event in sorted(set(data.subjects(v.hasEvidenceType, instrumental))):
        for value in data.objects(event, v.hasDate):
            year = event_year(str(value))
            if year is not None and year < FIRST_INSTRUMENTAL_YEAR:
                problems.append(Problem(
                    _name(data, event), "pre-1722-instrumental",
                    f":hasEvidenceType instrumental on an event dated {value}: there is no "
                    f"instrumental series before {FIRST_INSTRUMENTAL_YEAR} (FR-HIS-06)",
                ))
    return problems


def story_problems(data: Graph, base: str | None = None) -> list[Problem]:
    """Every mark still rests on what it claims (FR-CNT-08, INV-1). Missing or doubled
    properties are left to the SHACL shapes."""
    v = vocab(base)
    ns = str(v)
    ours_agent = URIRef(ns + "agent/vaderlore")
    untrue = URIRef(ns + "verdict-value/stammer-inte")

    def our_values(saying: Node) -> set[Node]:
        return {value for verdict in verdicts_of(data, saying, base)
                if (verdict, PROV.wasAttributedTo, ours_agent) in data
                for value in data.objects(verdict, v.hasVerdictValue)}

    problems = []
    for story in sorted(set(data.subjects(RDF.type, v.WidespreadStory))):
        def fail(message: str) -> None:
            problems.append(Problem(_name(data, story), "widespread-story", message))

        motif = data.value(story, v.storyMotif)
        tested = data.value(story, v.testedSaying)
        members = sorted(data.objects(story, v.storyMember), key=str)
        if motif is None or tested is None or not members:
            continue
        if is_parent_motif(motif):
            fail(f"{_name(data, motif)} is a parent motif; a verdict does not carry over it (FR-CNT-08)")
        languages = set()
        for saying in members:
            if (saying, v.hasMotif, motif) not in data:
                fail(f"{_name(data, saying)} is marked but no longer in {_name(data, motif)}")
            if our_values(saying) - {untrue}:
                fail(f"{_name(data, saying)} is marked but has another verdict of ours than Stämmer inte")
            languages |= {t.language.split("-")[0] for t in data.objects(saying, v.hasText)
                          if isinstance(t, Literal) and t.language}
        if tested not in members:
            fail(f"the tested saying {_name(data, tested)} is not among the marked sayings")
        if our_values(tested) != {untrue}:
            fail(f"the tested saying {_name(data, tested)} does not carry our verdict Stämmer inte (INV-1)")
        if len(languages) < 3:
            fail(f"the marked sayings are in {len(languages)} languages, need at least 3 (FR-CNT-08)")
    return problems


def schedule_problems(data: Graph, base: str) -> list[Problem]:
    """A stored month has one slot for each of its dates (NFR-OPS-01), and no variant group,
    a saying's motifs or the saying itself, appears twice in a year (FR-CNT-10)."""
    v = vocab(base)
    by_date: dict[str, list] = defaultdict(list)
    for slot in data.subjects(RDF.type, v.ScheduleSlot):
        for value in data.objects(slot, v.scheduledOn):
            by_date[str(value)].append(slot)
    problems = []
    months: set[tuple[int, int]] = set()
    groups: dict[tuple[int, URIRef], set[str]] = defaultdict(set)
    for on, slots in sorted(by_date.items()):
        try:
            day = date.fromisoformat(on)
        except ValueError:
            continue  # the shapes report it
        year = day.year
        months.add((year, day.month))
        if len(slots) > 1:
            names = " and ".join(sorted(_name(data, s) for s in slots))
            problems.append(Problem(f"schedule {on}", "schedule-days", f"several slots for one date: {names}"))
        for slot in slots:
            for saying in data.objects(slot, v.scheduledSaying):
                for group in set(data.objects(saying, v.hasMotif)) or {saying}:
                    groups[year, group].add(_name(data, slot))
    for year, month in sorted(months):
        day, missing = date(year, month, 1), []
        while day.month == month:
            if day.isoformat() not in by_date:
                missing.append(day.isoformat())
            day += timedelta(days=1)
        if missing:
            problems.append(Problem(f"schedule {year}-{month:02}", "schedule-days",
                                    f"{len(missing)} date(s) have no slot: {', '.join(missing[:10])}"
                                    f"{' …' if len(missing) > 10 else ''}"))
    for (year, group), slots in groups.items():
        if len(slots) > 1:
            names = " and ".join(sorted(slots))
            problems.append(Problem(f"schedule {year}", "schedule-group",
                                    f"variant group {_name(data, group)} is used twice, in {names}"))
    return problems


def outcome_problems(data: Graph, base: str) -> list[Problem]:
    """Every saying has a verdict, one reached through a variant, or a recorded no-prior-work
    outcome, and no record stays once work is known (story 4.6). Applies to graphs whose
    ontology declares :noPriorWorkAsOf, so that partial test graphs are not judged."""
    v = vocab(base)
    if (v.noPriorWorkAsOf, RDF.type, OWL.DatatypeProperty) not in data:
        return []
    by_motif = assessed_by_motif(data, base)
    problems = []
    for saying in set(data.subjects(RDF.type, v.Saying)):
        worked = bool(verdicts_of(data, saying, base)) or bool(assessed_mates(data, saying, by_motif, base))
        recorded = (saying, v.noPriorWorkAsOf, None) in data
        if not worked and not recorded:
            problems.append(Problem(_name(data, saying), "no-outcome",
                                    "no verdict, none through a variant and no :noPriorWorkAsOf; "
                                    "run vaderlore-outcomes (FR-TST-01)"))
        elif worked and recorded:
            problems.append(Problem(_name(data, saying), "stale-outcome",
                                    ":noPriorWorkAsOf on a saying that is assessed, of its own or through a "
                                    "variant; run vaderlore-outcomes (FR-TST-01)"))
    return problems


def method_problems(data: Graph, base: str) -> list[Problem]:
    """Each class-1 saying without our own test has a test recipe, each class-2 saying an
    observation protocol, and no other saying has either (story 4.2). Applies to graphs whose
    ontology declares :hasChildFeasibility, so that partial test graphs are not judged."""
    v = vocab(base)
    if (v.hasChildFeasibility, RDF.type, OWL.DatatypeProperty) not in data:
        return []
    wanted = {URIRef(base + "testability/historical-data"): v.TestRecipe,
              URIRef(base + "testability/observation"): v.ObservationProtocol}
    problems = []
    for saying in set(data.subjects(RDF.type, v.Saying)):
        kind = wanted.get(data.value(saying, v.hasTestabilityClass))
        has = {k for m in data.objects(saying, v.hasPossibleTestMethod) for k in wanted.values()
               if (m, RDF.type, k) in data}
        tested = kind == v.TestRecipe and own_test(data, saying, base)  # a recipe is then optional
        if kind is not None and not tested and kind not in has:
            problems.append(Problem(_name(data, saying), "no-method",
                                    f"no {str(kind)[len(base):]}; run vaderlore-testmethods (FR-TST-08)"))
        if has - {kind}:
            problems.append(Problem(_name(data, saying), "wrong-method",
                                    "a method that does not fit its testability class; "
                                    "run vaderlore-testmethods (FR-TST-08)"))
    return problems


def file_problems(loaded: LoadedGraph) -> list[Problem]:
    return [
        Problem(str(path), "turtle-only", "only .ttl files are loaded; this file is never checked")
        for path in loaded.unsupported
    ]


def check_graph(loaded: LoadedGraph) -> list[Problem]:
    """All problems in a loaded graph, sorted by node."""
    if len(loaded.shapes) == 0:
        return [Problem("(shapes)", "shapes", "no SHACL shapes found")]
    problems = (
        file_problems(loaded)
        + shacl_problems(loaded.data, loaded.shapes)
        + duplicate_id_problems(loaded.data, loaded.base)
        + language_tag_problems(loaded.data)
        + event_date_problems(loaded.data, loaded.base)
        + instrumental_problems(loaded.data, loaded.base)
        + story_problems(loaded.data, loaded.base)
        + schedule_problems(loaded.data, loaded.base)
        + outcome_problems(loaded.data, loaded.base)
        + method_problems(loaded.data, loaded.base)
    )
    return sorted(set(problems))


def check(graph_dir: Path | str = GRAPH_DIR, shapes_dir: Path | str | None = None) -> list[Problem]:
    return check_graph(load(graph_dir, shapes_dir))


def counts(loaded: LoadedGraph) -> dict[str, int]:
    v = vocab(loaded.base)
    return {
        "sayings": len(set(loaded.data.subjects(RDF.type, v.Saying))),
        "attestations": len(set(loaded.data.subjects(RDF.type, v.Attestation))),
        "sources": len(set(loaded.data.subjects(RDF.type, v.Source))),
        "verdicts": len(set(loaded.data.subjects(RDF.type, v.Verdict))),
        "events": len(set(loaded.data.subjects(RDF.type, v.WeatherRelatedEvent))),
        "climate periods": len(set(loaded.data.subjects(RDF.type, v.ClimatePeriod))),
        "datasets": len(set(loaded.data.subjects(RDF.type, DCAT.Dataset))),
        "derived results": len(set(loaded.data.subjects(RDF.type, SOSA.Observation))),
        "triples": len(loaded.data),
    }


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-check", description=__doc__.splitlines()[0])
    parser.add_argument("graph_dir", nargs="?", default=str(GRAPH_DIR), help="graph directory (default: graph/)")
    parser.add_argument("--shapes", default=None, help="shapes directory (default: GRAPH_DIR/shapes)")
    args = parser.parse_args(argv)

    try:
        loaded = load(args.graph_dir, args.shapes)
    except Exception as exc:  # unreadable Turtle is a failed check, not a crash
        print(f"FAIL could not load the graph: {exc}")
        return 1
    if len(loaded.shapes) == 0:
        print("FAIL no SHACL shapes found")
        return 1

    problems = check_graph(loaded)
    if problems:
        for problem in problems:
            print(problem)
        print(f"{len(problems)} problem(s) on {len({p.node for p in problems})} node(s)")
        return 1

    c = counts(loaded)
    print(
        f"OK: {c['sayings']} sayings, {c['attestations']} attestations, "
        f"{c['sources']} sources, {c['verdicts']} verdicts, {c['events']} events, "
        f"{c['climate periods']} climate periods, {c['datasets']} datasets, "
        f"{c['derived results']} derived results, {c['triples']} triples ({len(loaded.files)} files)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
