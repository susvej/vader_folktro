"""Story 3.4 I/O matrix for merge.py's append mode, on a tiny run folder.

Run from the run folder:
    uv run --no-project --with rapidfuzz --with numpy --with pytest python -I -m pytest scripts/test_merge.py
"""
import json, pathlib, shutil, subprocess, sys

import pytest

MERGE = pathlib.Path(__file__).with_name("merge.py")
OUTPUTS = ("sayings.jsonl", "unique-sayings.jsonl", "counts.md", "day-coverage.csv")

# A and B stay apart (ratio 83 < 84); C matches both (91, 93), so it bridges them.
A = "om tranan flyger lagt over sjon blir det regn i morgon biti"
B = "om tranan skriker hogt over myren blir det regn i morgon biti"
C = "om tranan flyger hogt over myren blir det regn i morgon biti"
OTHER = "när svalorna flyga lågt så blir det snart oväder och åska"


def row(text, gloss, page):
    return {"source": "test-source", "page": page, "label": "", "record": "", "place": "", "year": None,
            "text": text, "lang": "sv", "origin": "", "translation": "", "gloss": gloss, "theme": "rain",
            "feast": "", "month": None, "day": None, "season": "", "precision": "none", "observable": True,
            "figurative": False, "strand": "saying", "note": ""}


def write_digest(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf8")


def merge(root, *args):
    return subprocess.run([sys.executable, "-I", str(MERGE), str(root), *args], capture_output=True, text=True)


def read(root):
    return [json.loads(l) for l in (root / "sayings.jsonl").read_text(encoding="utf8").splitlines() if l.strip()]


def snapshot(root):
    return {n: (root / n).read_bytes() for n in OUTPUTS}


@pytest.fixture
def run(tmp_path):
    dig = tmp_path / "digests"
    dig.mkdir()
    write_digest(dig / "extract-b-base.jsonl", [row(A, "low crane brings rain", 1),
                                                row(B, "screaming crane over the bog", 2),
                                                row(OTHER, "swallows fly low before thunder", 3)])
    (dig / "events.jsonl").write_text("", encoding="utf8")
    r = merge(tmp_path, "--fresh")
    assert r.returncode == 0, r.stderr
    return tmp_path


def test_append_with_no_new_digests_is_byte_identical(run):
    before = snapshot(run)
    r = merge(run)
    assert r.returncode == 0, r.stderr
    assert snapshot(run) == before


def test_edited_stored_digest_stops_the_merge_and_writes_nothing(run):
    before = snapshot(run)
    p = run / "digests" / "extract-b-base.jsonl"
    p.write_text(p.read_text(encoding="utf8").replace("tranan flyger lagt", "tranan flög lågt"), encoding="utf8")
    r = merge(run)
    assert r.returncode == 2 and "extract-b-base.jsonl" in r.stderr
    assert snapshot(run) == before


def test_new_row_joins_a_stored_group_without_renumbering(run):
    stored = read(run)
    # sorts before the stored digest by name: ids must still follow the stored ones
    write_digest(run / "digests" / "extract-a-new.jsonl", [row(A, "low crane brings rain", 9)])
    r = merge(run)
    assert r.returncode == 0, r.stderr
    rows = read(run)
    assert rows[:len(stored)] == stored
    new = rows[len(stored)]
    assert new["id"] == f"a{len(stored):05d}"
    a = next(s for s in stored if s["text"] == A)
    assert (new["variant_id"], new["unique_id"], new["motif_id"]) == (a["variant_id"], a["unique_id"], a["motif_id"])
    group = [x for x in rows if x["unique_id"] == a["unique_id"]]
    assert min(x["id"] for x in group) == a["id"]  # the group's lowest row id is unchanged


def test_bridging_row_joins_the_lower_group_and_stored_groups_stay_apart(run):
    stored = read(run)
    a = next(s for s in stored if s["text"] == A)
    b = next(s for s in stored if s["text"] == B)
    assert a["unique_id"] != b["unique_id"]
    write_digest(run / "digests" / "extract-c-new.jsonl", [row(C, "low crane over the bog brings rain", 9)])
    r = merge(run)
    assert r.returncode == 0, r.stderr
    rows = read(run)
    assert rows[:len(stored)] == stored  # A and B keep their own ids
    new = rows[-1]
    assert new["text"] == C and new["unique_id"] == a["unique_id"]  # A is the lower stored row


# Unique id first: C is near-identical in text to stored B (same fresh variant), but D's gloss
# links B's and A's glosses at motif level, so the fresh unique group holds A (lower) and B.
GA = "cuckoo calls from bare birch cold summer follows"
GB = "cuckoo calls from bare aspen cold winter follows"   # token_sort 81 with GA: A and B stay apart
GD = "cuckoo calls from bare birch cold winter follows"   # 92 with GA, 90 with GB: D bridges them
TA = "när göken gal på bar björk blir sommaren kall och blåsig"
TB = "om göken gal från bar asp kommer en sträng vinter efteråt"
TC = "om göken gal från bar asp kommer en sträng vinter efter åt"
TD = "gökens rop i kala träd spår kyla både sommar som vinter"


def test_unique_decided_first_row_in_a_higher_variant_joins_the_lower_unique(tmp_path):
    dig = tmp_path / "digests"
    dig.mkdir()
    write_digest(dig / "extract-b-base.jsonl", [row(TA, GA, 1), row(TB, GB, 2)])
    (dig / "events.jsonl").write_text("", encoding="utf8")
    assert merge(tmp_path, "--fresh").returncode == 0
    stored = read(tmp_path)
    a = next(s for s in stored if s["text"] == TA)
    b = next(s for s in stored if s["text"] == TB)
    assert a["unique_id"] != b["unique_id"] and a["motif_id"] != b["motif_id"]
    write_digest(dig / "extract-c-new.jsonl", [row(TC, GB, 9), row(TD, GD, 10)])
    r = merge(tmp_path)
    assert r.returncode == 0, r.stderr
    rows = read(tmp_path)
    assert rows[:len(stored)] == stored  # A and B keep their stored ids
    c = next(x for x in rows if x["text"] == TC)
    assert c["unique_id"] == a["unique_id"] and c["motif_id"] == a["motif_id"]
    assert c["variant_id"] != b["variant_id"]  # B's variant lies in B's unique saying, not A's
    assert c["variant_id"] not in {s["variant_id"] for s in stored}
