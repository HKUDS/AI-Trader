"""Recount the released NVDA-20 labels. No models, PDF access or code execution."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parent
ARMS = "abc"
ISSUES = frozenset("EKGHD")
ACCEPTED = ISSUES | {"V"}


def read_csv(name):
    with (BASE / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load():
    manifest = read_csv("manifest.csv")
    runs = json.loads((BASE / "runs.json").read_text(encoding="utf-8"))
    ids = {item["ID"] for item in manifest}
    require(len(ids) == len(manifest) == len(runs) == 20, "Invalid cohort")
    require(len({x["SHA256"] for x in manifest}) == 20, "Duplicate PDF")
    require(ids == {x["id"] for x in runs}, "Run ID mismatch")
    rows = defaultdict(list)
    seen = set()
    for r in read_csv("labels.csv"):
        key = r["report"], r["id"]
        require(key not in seen and r["report"] in ids, f"Invalid label {key}")
        require(r["arm"] in set(ARMS) and r["grade"] in ACCEPTED | {"F", "U"}, key)
        require(all(r[x] in ("0", "1") for x in ("named", "focus", "material")), key)
        rows[r["report"]].append(r)
        seen.add(key)
    for doc in runs:
        k = doc["id"]
        doc["items"] = rows[k]
        require({r["arm"] for r in rows[k]} == set(ARMS), f"Missing arm {k}")
        for entry in doc["lean"]:
            file = BASE / entry["path"]
            require(file.resolve().is_relative_to(BASE), f"Unexpected path {file}")
            require(hashlib.sha256(file.read_bytes()).hexdigest() == entry["sha256"], file)
        final = doc["lean"][-1]
        require(final["checked"] == doc["runs"]["c"]["ok"], k)
        require(not final["checked"] or not final["untrusted"], k)
        for r in rows[k]:
            r["accepted"] = r["grade"] in ACCEPTED
            r["economic"] = r["material"] == "1" and r["accepted"]
            r["important"] = r["economic"] and r["grade"] in ISSUES
            r["focus"] = r["focus"] == "1" and r["accepted"]
            r["unique"] = r["important"] and not any(
                v["arm"] != r["arm"] and v["grade"] in ACCEPTED and v["cluster"] == r["cluster"]
                for v in rows[k]
            )
            r["broad"] = (r["arm"] == "c" and r["important"] and final["checked"]
                          and r["support"] == "general" and r["named"] == "1")
            r["deeper"] = r["broad"] and r["gain"] == "range"
            r["strict"] = r["deeper"] and r["unique"] and r["overlap"] == "neither"
            r["extra"] = r["deeper"] and not r["strict"]
    return runs


def count(doc, arm, field):
    return len({r["cluster"] for r in doc["items"] if r["arm"] == arm and r[field]})


def metrics(docs, arm):
    runs = [d["runs"][arm] for d in docs]
    data = [r for d in docs for r in d["items"] if r["arm"] == arm]
    result = dict(n=len(docs), rows=len(data), ratings=dict(Counter(r["grade"] for r in data)),
                  accepted=sum(r["accepted"] for r in data))
    for field in ("initial", "ok", "revision"):
        result[field] = sum(x[field] for x in runs)
    for field in ("important", "economic", "focus", "unique", "broad", "deeper", "strict", "extra"):
        counts = [count(d, arm, field) for d in docs]
        result[field] = sum(counts)
        result[field + "_docs"] = sum(n > 0 for n in counts)
    for field in ("seconds", "input", "cached", "output"):
        values = [r["metrics"][field] for r in runs]
        result[field + "_median"] = median(values)
        result[field + "_total"] = sum(values)
    if arm == "c":
        result["theorems"] = sum(len(x["theorems"]) for d in docs
                                 for x in d["lean"][-1:] if x["checked"])
        result["levels"] = dict(Counter(r["support"] or "missing" for r in data))
        result["importantLevels"] = dict(Counter(r["support"] or "missing" for r in data if r["important"]))
    return result


def main():
    docs = load()
    observed = {a: metrics(docs, a) for a in ARMS}
    summary = json.loads((BASE / "summary.json").read_text(encoding="utf-8"))
    for arm, vals in observed.items():
        require(vals == summary["metrics"][arm], f"Metrics differ for {arm}")
        print(arm.upper(), {k: vals[k] for k in ("rows", "important", "focus_docs", "ok", "unique", "strict")})
    for x, y in ("ba", "cb", "ca"):
        diff = [count(d, x, "important") - count(d, y, "important") for d in docs]
        result = [sum(n > 0 for n in diff), diff.count(0), sum(n < 0 for n in diff)]
        require(result == summary["pairs"][f"{x}-{y}"], f"Pair mismatch {x}-{y}")
        print(f"{x.upper()} vs {y.upper()} (more / same / fewer)", result)
    print("Source hashes, per-arm metrics and paired counts match the published snapshot.")


if __name__ == "__main__":
    main()
