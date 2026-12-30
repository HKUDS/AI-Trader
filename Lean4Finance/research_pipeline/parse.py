"""Loss-accounted structural extraction. It does not certify source semantics.

PDF words are assigned exactly once to text-line units. Tables and visual objects
are additional geometric views. HTML text nodes retain XPath locations; script,
style and template text is explicitly recorded as excluded executable/style data.
"""
import hashlib
import importlib.metadata
import re
from urllib.parse import urljoin

from .store import now

NUMBER = re.compile(r"(?<![\w])[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s?(?:%|bps|bn|mn|million|billion|trillion|x))?(?![\w])", re.I)
MENTION = re.compile(r"\b(?:figure|fig\.?|table|exhibit|page)\s+\d+\b", re.I)


def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()


def box(obj):
    return [round(float(obj.get(k, 0)), 3) for k in ("x0", "top", "x1", "bottom")]


def role_hint(text):
    if re.search(r"disclaimer|general disclosure|not constitute.*offer|copyright", text, re.I):
        return "disclosure_candidate"
    if re.search(r"\b(?:forecast|expect|estimate|guidance|target price|assum|FY\d+\s*[eF])", text, re.I):
        return "forward_looking_candidate"
    return "unclassified"


class Document:
    def __init__(self, source, snapshot, parser):
        self.source = source
        self.prefix = source["id"] + ":" + snapshot["sha256"][:12]
        self.data = {"schema_version": "0.1", "source_id": source["id"],
                     "source_sha256": snapshot["sha256"], "parser": parser,
                     "unit_id_scope": "canonical document hash plus unit id", "units": [], "references": [],
                     "pages": [], "coverage": {}, "issues": [],
                     "semantic_review": "not_performed_by_parser",
                     "complete_report_formalization": False}
        self.add("document", None, {"url": source["url"]}, source.get("title", source["id"]))

    def add(self, kind, parent, locator, text="", **extra):
        index = len(self.data["units"])
        unit = {"index": index, "id": f"{self.prefix}:u{index:06d}", "kind": kind,
                "parent": parent, "locator": locator, "text": text,
                "text_sha256": text_hash(text), "role_hint": role_hint(text),
                "processing_status": "structurally_extracted",
                "semantic_status": "unreviewed", **extra}
        unit["numeric_candidates"] = [{"text": m.group(), "start": m.start(), "end": m.end()}
                                      for m in NUMBER.finditer(text)]
        self.data["units"].append(unit)
        for match in MENTION.finditer(text):
            self.ref(index, "textual_reference_candidate", {"label": match.group()},
                     "unresolved", text_span=[match.start(), match.end()])
        return index

    def ref(self, source_index, kind, target, status, **extra):
        self.data["references"].append({"id": f"{self.prefix}:r{len(self.data['references']):06d}",
                                         "source_unit": source_index, "kind": kind,
                                         "target": target, "resolution_status": status, **extra})

    def finish(self):
        units = self.data["units"]
        assert all(u["index"] == i and (u["parent"] is None if i == 0 else isinstance(u["parent"], int) and 0 <= u["parent"] < i)
                   for i, u in enumerate(units))
        assert all(0 <= r["source_unit"] < len(units) for r in self.data["references"])
        self.data["coverage"]["units_by_kind"] = {k: sum(u["kind"] == k for u in units) for k in sorted({u["kind"] for u in units})}
        self.data["coverage"]["all_units_have_semantic_status"] = all("semantic_status" in u for u in units)
        self.data["coverage"]["structural_invariants_checked"] = True
        return self.data


def parse_pdf(path, source, snapshot):
    import pdfplumber
    doc = Document(source, snapshot, {"name": "pdfplumber", "version": importlib.metadata.version("pdfplumber"), "pipeline_version": "0.2"})
    extracted_count = assigned_count = tables = visuals = 0
    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, 1):
            page_index = doc.add("page", 0, {"page": page_number}, width=page.width, height=page.height)
            words = page.extract_words(x_tolerance=2, y_tolerance=3, extra_attrs=["size", "fontname"])
            extracted_count += len(words)
            tokens = [{"index": i, "text": w["text"], "bbox": box(w),
                       "font_size": round(w["size"], 3), "font": w["fontname"]} for i, w in enumerate(words)]
            assigned = []
            grouped = []
            for token in sorted(tokens, key=lambda t: (round(t["bbox"][1] / 3), t["bbox"][0])):
                if not grouped or abs(token["bbox"][1] - grouped[-1][0]["bbox"][1]) > 3:
                    grouped.append([token])
                else:
                    grouped[-1].append(token)
            for row in grouped:
                segments = [[]]
                for token in sorted(row, key=lambda t: t["bbox"][0]):
                    if segments[-1] and token["bbox"][0] - segments[-1][-1]["bbox"][2] > 32:
                        segments.append([])
                    segments[-1].append(token)
                for segment in segments:
                    indices = [t["index"] for t in segment]
                    assigned.extend(indices)
                    bbox = [min(t["bbox"][0] for t in segment), min(t["bbox"][1] for t in segment),
                            max(t["bbox"][2] for t in segment), max(t["bbox"][3] for t in segment)]
                    doc.add("text_line", page_index, {"page": page_number, "bbox": bbox},
                            " ".join(t["text"] for t in segment), token_indices=indices,
                            heading_candidate=max(t["font_size"] for t in segment) >= 12)
            assert sorted(assigned) == list(range(len(tokens)))
            assigned_count += len(assigned)

            strategy = "ruled_geometry"
            try:
                page_tables = page.find_tables()
                if not page_tables:
                    strategy = "text_column_proposal"
                    page_tables = page.find_tables({"vertical_strategy": "text", "horizontal_strategy": "lines"})
                for table_number, table in enumerate(page_tables, 1):
                    matrix = table.extract()
                    if not matrix or max(map(len, matrix), default=0) < 2:
                        continue
                    tables += 1
                    table_index = doc.add("table_candidate", page_index,
                                          {"page": page_number, "bbox": list(table.bbox), "table": table_number},
                                          extraction_strategy=strategy, rows=len(matrix),
                                          columns=max(map(len, matrix)), review_required=True)
                    for r, values in enumerate(matrix):
                        for c, value in enumerate(values):
                            cells = table.rows[r].cells if r < len(table.rows) else []
                            bounds = cells[c] if c < len(cells) else None
                            doc.add("table_cell_candidate", table_index,
                                    {"page": page_number, "table": table_number, "row": r, "column": c,
                                     "bbox": list(bounds) if bounds else None}, value or "",
                                    merged_or_missing_geometry=bounds is None, review_required=True)
            except Exception as error:
                doc.data["issues"].append({"page": page_number, "kind": "table_extraction_failed", "detail": str(error)[:500]})

            for object_type in ["image", "rect", "curve", "line"]:
                objects = page.objects.get(object_type, [])
                for ordinal, obj in enumerate(objects):
                    visuals += 1
                    doc.add("visual_object", page_index, {"page": page_number, "bbox": box(obj), "object_type": object_type, "ordinal": ordinal},
                            interpretation_status="not_interpreted", review_required=True)
            for link in page.hyperlinks:
                uri = link.get("uri")
                if uri:
                    doc.ref(page_index, "pdf_hyperlink", {"url": uri}, "external_not_reconciled", bbox=box(link))
            if not tokens:
                doc.data["issues"].append({"page": page_number, "kind": "no_text_layer", "status": "needs_visual_or_ocr_review"})
            doc.data["pages"].append({"number": page_number, "width": page.width, "height": page.height,
                                       "tokens": tokens, "text_layer_status": "extracted" if tokens else "missing"})
        doc.data["coverage"].update({"pages_total": len(pdf.pages), "pages_processed": len(doc.data["pages"]),
                                      "extracted_words": extracted_count, "assigned_words": assigned_count,
                                      "table_candidates": tables, "visual_objects_recorded": visuals,
                                      "coverage_basis": "All extractor-returned words/objects; not proof of OCR, layout interpretation or semantic completeness."})
    return doc.finish()


def parse_html(path, source, snapshot):
    from lxml import etree, html
    raw = path.read_bytes()
    tree = html.fromstring(raw)
    body = tree.find("body")
    if body is None:
        body = tree
    doc = Document(source, snapshot, {"name": "lxml", "version": importlib.metadata.version("lxml"), "pipeline_version": "0.2"})
    root_tree = tree.getroottree()
    id_map = {}
    excluded = []
    elements = text_nodes = 0

    def add_text(value, parent, xpath, scope, visibility):
        nonlocal text_nodes
        if value is None or not value.strip():
            return
        text_nodes += 1
        doc.add("text_span", parent, {"xpath": xpath}, " ".join(value.split()),
                raw_text=value, content_scope=scope, visibility_hint=visibility)

    def walk(element, parent, scope="document_body", inherited_visibility="not_render_checked"):
        nonlocal elements
        if not isinstance(element.tag, str):
            return
        tag = element.tag.lower()
        xpath = root_tree.getpath(element)
        if tag in {"script", "style", "template", "noscript"}:
            excluded.append({"xpath": xpath, "tag": tag, "reason": "executable_style_or_fallback_not_rendered_as_report_text", "characters": len(element.text_content())})
            return
        elements += 1
        if element.get("id") == "report" or tag in {"article", "main"}:
            scope = "report_region_candidate"
        if tag in {"nav", "footer"}:
            scope = "site_chrome"
        visibility = inherited_visibility
        if element.get("hidden") is not None or element.get("aria-hidden") == "true" or re.search(r"display\s*:\s*none", element.get("style", ""), re.I):
            visibility = "explicitly_hidden"
        kind = {"p": "paragraph", "li": "list_item", "table": "table", "tr": "table_row", "td": "table_cell",
                "th": "table_header", "img": "image", "figure": "figure", "figcaption": "caption",
                "a": "link", **{f"h{i}": "heading" for i in range(1, 7)}}.get(tag, "element")
        idx = doc.add(kind, parent, {"xpath": xpath}, tag=tag, content_scope=scope,
                      visibility_hint=visibility, html_id=element.get("id"), classes=element.get("class", ""))
        if element.get("id"):
            id_map.setdefault(element.get("id"), []).append(idx)
        if tag == "img":
            doc.data["units"][idx].update({"src": urljoin(source["url"], element.get("src", "")),
                                           "alt": element.get("alt", ""), "interpretation_status": "not_interpreted"})
        if tag == "a" and element.get("href"):
            href = element.get("href")
            doc.ref(idx, "html_hyperlink", {"url": urljoin(source["url"], href), "raw_href": href},
                    "unresolved_internal" if href.startswith("#") else "external_not_reconciled")
        add_text(element.text, idx, xpath + "/text()[1]", scope, visibility)
        tail_ordinal = 1 if element.text is not None else 0
        for child in element:
            walk(child, idx, scope, visibility)
            if child.tail is not None:
                tail_ordinal += 1
                add_text(child.tail, idx, xpath + f"/text()[{tail_ordinal}]", scope, visibility)

    walk(body, 0)
    for ref in doc.data["references"]:
        if ref["kind"] == "html_hyperlink" and ref["target"]["raw_href"].startswith("#"):
            if ref["target"]["raw_href"] == "#":
                ref["target"]["candidate_units"] = [0]
                ref["resolution_status"] = "document_top"
                continue
            targets = id_map.get(ref["target"]["raw_href"][1:], [])
            ref["target"]["candidate_units"] = targets
            ref["resolution_status"] = "unique_structural_target" if len(targets) == 1 else "ambiguous_or_missing_target"
    gate_signals = [" ".join(e.text_content().split())[:300] for e in tree.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," blocker ")]')]
    if gate_signals:
        doc.data["issues"].append({"kind": "access_gate_markup_present", "signals": gate_signals,
                                    "status": "needs_rendered_access_review", "note": "Presence of gate markup does not establish whether it is displayed. Do not claim full public access or bypass a gate."})
    for element in tree.xpath('//*[@id="protectedtrigger"]'):
        label = " ".join(element.text_content().split())
        if re.search(r"full\s+PDF.*log\s*in", label, re.I):
            doc.data["issues"].append({"kind": "full_pdf_requires_login", "label": label,
                                        "locator": {"xpath": root_tree.getpath(element)},
                                        "status": "public_html_only_full_pdf_not_acquired"})
    doc.data["coverage"].update({"elements_processed": elements, "nonempty_text_nodes": text_nodes,
                                  "excluded_nodes": excluded, "coverage_basis": "Server-delivered DOM text and element structure, not a claim of rendered visibility or complete published PDF access."})
    return doc.finish()


def parse_document(path, source, snapshot):
    if hashlib.sha256(path.read_bytes()).hexdigest() != snapshot["sha256"]:
        raise ValueError("Source snapshot hash mismatch")
    if snapshot["kind"] == "pdf":
        return parse_pdf(path, source, snapshot)
    if snapshot["kind"] == "html":
        return parse_html(path, source, snapshot)
    raise ValueError("Source has no supported report payload: " + snapshot["kind"])
