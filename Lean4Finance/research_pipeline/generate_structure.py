"""Bind canonical JSON to generated Lean structure instances, not semantic claims."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from .store import Store, DEFAULT_CORPUS, PROJECT, write_json

KINDS = {"document":"document", "page":"page", "text_line":"textLine",
         "table_candidate":"tableCandidate", "table_cell_candidate":"tableCellCandidate",
         "visual_object":"visualObject", "text_span":"textSpan", "paragraph":"paragraph",
         "list_item":"listItem", "table":"table", "table_row":"tableRow", "table_cell":"tableCell",
         "table_header":"tableHeader", "image":"image", "figure":"figure", "caption":"caption",
         "link":"link", "heading":"heading", "element":"element"}


def eligible_sources(store):
    return [s['id'] for s in store.registry['sources'].values()
            if s.get('kind') == 'report' and s.get('canonical')
            and s['canonical'].get('status') == 'structural_extraction_complete_semantics_pending']


def generate(store, ids, check=False):
    folder = PROJECT / "ReportCorpus" / "Nvidia"
    assert folder.parent.name.casefold() != store.root.parent.name.casefold()
    folder.mkdir(parents=True, exist_ok=True)
    records = []
    for source_id in ids:
        source = store.registry["sources"][source_id]
        canonical = store.root / source["canonical"]["file"]
        raw = canonical.read_bytes(); d = json.loads(raw)
        assert d["source_sha256"] == source["active_sha256"]
        source_file = store.root / store.active_snapshot(source_id)["file"]
        assert hashlib.sha256(source_file.read_bytes()).hexdigest() == d["source_sha256"]
        module = "S" + hashlib.sha256(source_id.encode()).hexdigest()[:16]
        namespace = "ReportCorpus.Nvidia." + module
        lines = ["module", "public import ResearchCore", "", "@[expose] public section",
                 "set_option maxRecDepth 100000", "set_option maxHeartbeats 4000000", "",
                 "namespace " + namespace, "open ResearchCore", "",
                 'def sourceId : String := ' + json.dumps(source_id),
                 'def sourceHash : String := "' + d["source_sha256"] + '"',
                 'def canonicalHash : String := "' + hashlib.sha256(raw).hexdigest() + '"',
                 'def pageCount : Nat := ' + str(d["coverage"].get("pages_total", 0)),
                 'def units : List UnitSummary := [']
        for index, u in enumerate(d["units"]):
            assert u["index"] == index and u["kind"] in KINDS
            parent = "none" if u["parent"] is None else "some " + str(u["parent"])
            page = u["locator"].get("page", 0)
            assert isinstance(page, int) and page >= 0
            lines.append(f"  ⟨.{KINDS[u['kind']]}, {parent}, {page}⟩" + ("," if index + 1 < len(d["units"]) else ""))
        lines += ["]", "", "def refs : List ReferenceSummary := ["]
        for index, ref in enumerate(d["references"]):
            targets = ref["target"].get("candidate_units", [])
            assert all(isinstance(t, int) and 0 <= t < len(d["units"]) for t in targets)
            lines.append(f"  ⟨{ref['source_unit']}, [{', '.join(map(str, targets))}]⟩" + ("," if index+1<len(d["references"]) else ""))
        lines += ["]", "", "theorem units_checked : checkUnits pageCount units = true := by decide",
                  "theorem units_well_formed : UnitsWellFormed pageCount units :=",
                  "  checkUnits_sound pageCount units units_checked", "",
                  "theorem references_checked : checkReferences units.length refs = true := by decide",
                  "theorem reference_indices_well_formed : ReferencesWellFormed units.length refs :=",
                  "  checkReferences_sound units.length refs references_checked", "",
                  "end " + namespace, ""]
        path = folder / (module + ".lean")
        generated = "\n".join(lines)
        if check:
            assert path.read_text() == generated, f"Generated structure differs: {source_id}"
        else:
            path.write_text(generated)
        records.append({"source_id": source_id, "module": namespace, "file": str(path.relative_to(PROJECT)),
                        "canonical_sha256": hashlib.sha256(raw).hexdigest(),
                        "source_sha256": d["source_sha256"], "unit_count": len(d["units"]),
                        "reference_count": len(d["references"]),
                        "guarantees": ["root/parent ordering", "page index range", "recorded reference endpoint index range"],
                        "does_not_certify": ["PDF/HTML semantic fidelity", "external citation validity or support", "financial claims", "unresolved textual references"],
                        "certificate_kind": "encoded_structure", "generated": True})
    imports = "module\n" + "\n".join("public import " + r["module"] for r in records) + "\n"
    if check:
        assert (PROJECT / "ReportCorpus.lean").read_text() == imports
        manifest = json.loads((store.root / "structure_manifest.json").read_text())
        assert manifest['records'] == records
    else:
        write_json(store.root / "structure_manifest.json", {"records": records, "status": "generated", "verification_result": "verification/structure_result.json"})
        (PROJECT / "ReportCorpus.lean").write_text(imports)
    print(json.dumps({"documents": len(records), "units": sum(r["unit_count"] for r in records), "status": "bridge_checked" if check else "generated_not_compiled"}))


if __name__ == "__main__":
    p = argparse.ArgumentParser();p.add_argument("ids", nargs="*");p.add_argument("--all", action="store_true");p.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS);p.add_argument("--check", action="store_true")
    a = p.parse_args();s = Store(a.corpus)
    if bool(a.ids) == a.all:p.error('Provide source IDs or --all, exclusively')
    try:generate(s, eligible_sources(s) if a.all else a.ids, a.check)
    finally:s.close()
