#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate a two-file claim/evidence ledger.

Files:
  claims.csv    claim_id,claim_text,claim_kind,strength,evidence_ids,figure,section,status,note
  evidence.csv  evidence_id,evidence_type,path_or_source,what_it_shows,claim_ids

Exit code 0 when no errors (warnings allowed unless --strict), 1 otherwise.

Stdlib only. Python 3.8+.
"""
import argparse
import csv
import json
import os
import re
import sys

CLAIM_COLS = ["claim_id", "claim_text", "claim_kind", "strength",
              "evidence_ids", "figure", "section", "status", "note"]
EVID_COLS = ["evidence_id", "evidence_type", "path_or_source",
             "what_it_shows", "claim_ids"]

KINDS = {"observation", "comparison", "mechanism", "extrapolation", "method"}
STRENGTHS = {"established", "supported", "suggested", "speculative"}
STATUSES = {"verified", "unverified", "author_input_needed"}
EVID_TYPES = {"data", "figure", "code", "derived", "literature",
              "derivation", "author_note"}


def read_csv(path, required):
    if not os.path.exists(path):
        return None, [f"{path}: file not found"]
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, restkey="_extra", restval=""))
        fields = [k for k in (rows[0].keys() if rows else []) if k != "_extra"]
    missing = [c for c in required if c not in fields]
    if missing:
        return rows, [f"{os.path.basename(path)}: missing columns {missing}"]
    clean = []
    for r in rows:
        item = {k: (v or "").strip() for k, v in r.items()
                if k != "_extra" and isinstance(v, str)}
        if r.get("_extra"):
            item["_extra"] = ",".join(str(x) for x in r["_extra"])
        clean.append(item)
    return clean, []


def _tokens(value):
    return {t.strip() for t in re.split(r"[;,]", value or "") if t.strip()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claims", default="paper/claim-ledger.csv")
    ap.add_argument("--evidence", default="research/evidence-registry.csv")
    ap.add_argument("--root", default=".", help="base dir for resolving evidence paths")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    claims, errs = read_csv(a.claims, CLAIM_COLS)
    evid, errs2 = read_csv(a.evidence, EVID_COLS)
    errs += errs2
    warns, infos = [], []

    if claims is None or evid is None:
        for e in errs:
            print("ERROR " + e)
        sys.exit(1)

    ev = {r["evidence_id"]: r for r in evid}
    cl = {r["claim_id"]: r for r in claims}

    for r in claims + evid:
        if r.get("_extra"):
            warns.append(f"{r.get('claim_id') or r.get('evidence_id')}: extra field(s) {r['_extra']!r} "
                         "(a comma inside an unquoted field?)")

    for name, rows, key in (("claims", claims, "claim_id"), ("evidence", evid, "evidence_id")):
        seen = set()
        for r in rows:
            i = r[key]
            if not i:
                errs.append(f"{name}: empty {key}")
            elif i in seen:
                errs.append(f"{name}: duplicate {key} {i}")
            seen.add(i)
            if i and not i.replace("-", "").replace("_", "").isalnum():
                warns.append(f"{name}: non-alphanumeric id {i!r}")

    used = set()
    for r in claims:
        cid = r["claim_id"]
        kind, strength, status = r["claim_kind"], r["strength"], r["status"]
        if kind not in KINDS:
            errs.append(f"{cid}: claim_kind {kind!r} not in {sorted(KINDS)}")
        if strength not in STRENGTHS:
            errs.append(f"{cid}: strength {strength!r} not in {sorted(STRENGTHS)}")
            strength = "speculative"
        if status not in STATUSES:
            errs.append(f"{cid}: status {status!r} not in {sorted(STATUSES)}")
        ids = [x.strip() for x in r["evidence_ids"].replace(";", ",").split(",") if x.strip()]
        if not ids:
            errs.append(f"{cid}: no evidence id (every claim needs at least one)")
        for e in ids:
            used.add(e)
            if e not in ev:
                errs.append(f"{cid}: evidence {e} is not defined in {os.path.basename(a.evidence)}")

        if strength == "established" and kind == "mechanism":
            warns.append(
                f"{cid}: strength=established on a mechanism claim. Classical MD usually "
                "supports an association, not a mechanism; use supported/suggested or add "
                "free-energy / electronic-structure / control-variable evidence.")
        if strength == "established" and status != "verified":
            warns.append(f"{cid}: strength=established but status={status}")
        if status == "author_input_needed":
            warns.append(f"{cid}: still author_input_needed; do not let it into the draft unmarked")
        if strength == "speculative" and r["section"].lower() in {"results", "result", "结论", "conclusion"}:
            warns.append(f"{cid}: speculative claim placed in Results/Conclusion")

    for r in evid:
        eid = r["evidence_id"]
        t = r["evidence_type"]
        if t not in EVID_TYPES:
            errs.append(f"{eid}: evidence_type {t!r} not in {sorted(EVID_TYPES)}")
        src = r["path_or_source"]
        if not src:
            warns.append(f"{eid}: empty path_or_source")
        elif t in {"data", "figure", "code"}:
            p = src if os.path.isabs(src) else os.path.join(a.root, src)
            if src.startswith("external:"):
                pass
            elif not any(ch in src for ch in "*?["):
                if not os.path.exists(p):
                    warns.append(f"{eid}: path does not exist: {src}")
        if eid not in used:
            infos.append(f"{eid}: evidence never referenced by a claim")

    # claim_ids in evidence must agree with evidence_ids in claims (soft check)
    for r in evid:
        declared = {x.strip() for x in r["claim_ids"].replace(";", ",").split(",") if x.strip()}
        actual = {c["claim_id"] for c in claims
                  if r["evidence_id"] in _tokens(c["evidence_ids"])}
        if declared and declared != actual:
            warns.append(f"{r['evidence_id']}: claim_ids {sorted(declared)} "
                         f"!= back-references {sorted(actual)}")

    summary = {
        "claims": len(claims),
        "evidence": len(evid),
        "by_strength": {s: sum(1 for c in claims if c["strength"] == s) for s in sorted(STRENGTHS)},
        "by_kind": {k: sum(1 for c in claims if c["claim_kind"] == k) for k in sorted(KINDS)},
        "by_status": {s: sum(1 for c in claims if c["status"] == s) for s in sorted(STATUSES)},
        "errors": errs, "warnings": warns, "info": infos,
    }

    if a.json:
        print(json.dumps(summary, ensure_ascii=False, indent=1))
    else:
        if not a.quiet:
            for e in errs:
                print("ERROR " + e)
            for w in warns:
                print("WARN  " + w)
            for i in infos:
                print("INFO  " + i)
        print(f"\nclaims={len(claims)} evidence={len(evid)} "
              f"errors={len(errs)} warnings={len(warns)}")
        print("strength: " + ", ".join(f"{k}={v}" for k, v in summary["by_strength"].items()))
        print("status:   " + ", ".join(f"{k}={v}" for k, v in summary["by_status"].items()))

    sys.exit(1 if errs or (a.strict and warns) else 0)


if __name__ == "__main__":
    main()
