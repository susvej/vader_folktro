"""Check that a merge kept every stored row of sayings.jsonl (story 3.4).

    uv run --no-project python -I scripts/check_stable.py <old sayings.jsonl> <new sayings.jsonl>

Passes (exit 0) when every row of the old file is in the new file, in its place, byte for
byte (line endings aside), and every row after them has an id above the old maximum that
no stored row uses. Also reports how many new rows joined stored unique sayings and how
many new unique sayings, variants and motifs the new rows opened.
"""
import json, sys


def lines(path):
    with open(path, encoding="utf8") as f:
        return [l.rstrip("\r\n") for l in f if l.strip()]


def main(old_path, new_path):
    old, new = lines(old_path), lines(new_path)
    problems = []
    changed = sum(1 for a, b in zip(old, new) if a != b)
    if changed:
        problems.append(f"{changed} stored row(s) changed")
    if len(new) < len(old):
        problems.append(f"{len(old) - len(new)} stored row(s) missing")
    old_rows = [json.loads(l) for l in old]
    added = [json.loads(l) for l in new[len(old):]]
    num = lambda s: int(s[1:])
    max_id = max((num(r["id"]) for r in old_rows), default=-1)
    stored_ids = {r["id"] for r in old_rows}
    seen = set()
    for r in added:
        if r["id"] in stored_ids:
            problems.append(f"new row reuses stored id {r['id']}")
        elif num(r["id"]) <= max_id:
            problems.append(f"new row id {r['id']} is not above a{max_id:05d}")
        if r["id"] in seen:
            problems.append(f"new id {r['id']} used twice")
        seen.add(r["id"])
    ids = [num(r["id"]) for r in added]
    if ids != sorted(ids) or (ids and ids != list(range(max_id + 1, max_id + 1 + len(ids)))):
        problems.append("new row ids are not contiguous after the stored maximum")

    s_uid = {r["unique_id"] for r in old_rows if r.get("unique_id")}
    s_var = {r["variant_id"] for r in old_rows if r.get("variant_id")}
    s_mot = {r["motif_id"] for r in old_rows if r.get("motif_id")}
    joined = sum(1 for r in added if r.get("unique_id") in s_uid)
    new_u = {r["unique_id"] for r in added if r.get("unique_id") and r["unique_id"] not in s_uid}
    new_v = {r["variant_id"] for r in added if r.get("variant_id") and r["variant_id"] not in s_var}
    new_m = {r["motif_id"] for r in added if r.get("motif_id") and r["motif_id"] not in s_mot}
    # a new id must lie above the stored maximum of its own space
    for name, new_ids, stored_set in (("unique_id", new_u, s_uid), ("variant_id", new_v, s_var), ("motif_id", new_m, s_mot)):
        top = max((num(x) for x in stored_set), default=-1)
        low = [x for x in new_ids if num(x) <= top]
        if low:
            problems.append(f"new {name}(s) at or below the stored maximum: {sorted(low)[:5]}")
    # nesting: one unique per variant, one motif per unique, across old and new rows
    for a, b in (("variant_id", "unique_id"), ("unique_id", "motif_id")):
        m = {}
        for r in old_rows + added:
            if r.get(a):
                m.setdefault(r[a], set()).add(r[b])
        split = [k for k, v in m.items() if len(v) > 1]
        if split:
            problems.append(f"{len(split)} {a}(s) map to more than one {b}, e.g. {split[:3]}")

    print(f"stored rows: {len(old)}, unchanged: {len(old) - changed if len(new) >= len(old) else 'n/a'}; "
          f"new rows: {len(added)} (ids a{max_id + 1:05d}…); joined stored unique sayings: {joined}; "
          f"new unique sayings: {len(new_u)}, new variants: {len(new_v)}, new motifs: {len(new_m)}")
    for p in problems:
        print("PROBLEM:", p)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
