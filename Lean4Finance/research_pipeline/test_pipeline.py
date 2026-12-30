import hashlib
import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

from research_pipeline.cli import sitemap_locations
from research_pipeline.parse import parse_document
from research_pipeline.store import Store


class PipelineTests(unittest.TestCase):
    def test_tampered_snapshot_cannot_be_parsed(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "r.html"; p.write_text('<html><body>changed</body></html>')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                parse_document(p, {'id':'R','url':'https://example.org/r'}, {'sha256':'0'*64,'kind':'html'})

    def test_sitemap_does_not_count_image_locations_as_reports(self):
        tree = ET.fromstring('''<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"><url><loc>https://publisher/reports/nvidia/</loc><image:image><image:loc>https://publisher/nvidia.png</image:loc></image:image></url></urlset>''')
        self.assertEqual(sitemap_locations(tree), ["https://publisher/reports/nvidia/"])

    def test_snapshots_are_immutable_and_bad_payload_remains_visible(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Store(directory)
            store.candidate("report", "https://example.org/report.pdf", "Example")
            old = store.snapshot("report", b"%PDF-first")
            new = store.snapshot("report", b"%PDF-second")
            self.assertNotEqual(old["sha256"], new["sha256"])
            self.assertEqual((store.root / old["file"]).read_bytes(), b"%PDF-first")
            store.snapshot("report", b"{}")
            self.assertEqual(store.registry["sources"]["report"]["availability"], "invalid_or_unrecognized_payload")
            self.assertEqual(len(store.registry["sources"]["report"]["snapshots"]), 3)
            store.close()

    def test_html_keeps_nested_text_locations_and_distinguishes_link_meaning(self):
        payload = b'''<!doctype html><html><body><main id="report"><h1>NVDA</h1><p>Revenue <b>100</b> million.</p><a href="#t1">Table 1</a><a href="#">Top</a><table id="t1"><tr><th>Year</th><th>Value</th></tr><tr><td>2025</td><td>100</td></tr></table><script>not report text 999</script><div class="blocker" hidden>Login required</div></main></body></html>'''
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "r.html"; p.write_bytes(payload)
            d = parse_document(p, {"id": "R", "url": "https://example.org/r"}, {"sha256": hashlib.sha256(payload).hexdigest(), "kind": "html"})
            spans = [u for u in d["units"] if u["kind"] == "text_span"]
            self.assertIn("million.", [u["text"] for u in spans])
            self.assertFalse(any("999" in u["text"] for u in spans))
            self.assertEqual(len(d["coverage"]["excluded_nodes"]), 1)
            links = [r for r in d["references"] if r["kind"] == "html_hyperlink"]
            self.assertEqual([r["resolution_status"] for r in links], ["unique_structural_target", "document_top"])
            self.assertTrue(any(i["kind"] == "access_gate_markup_present" for i in d["issues"]))
            self.assertFalse(d["complete_report_formalization"])
            self.assertTrue(all(u["semantic_status"] == "unreviewed" for u in d["units"]))
            again = parse_document(p, {"id": "R", "url": "https://example.org/r"}, {"sha256": hashlib.sha256(payload).hexdigest(), "kind": "html"})
            self.assertEqual(d, again)
            self.assertNotIn('parsed_at', d)

    def test_pdf_keeps_all_pages_words_and_a_table(self):
        from reportlab.pdfgen import canvas
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "r.pdf"
            c = canvas.Canvas(str(p), pagesize=(400, 500))
            c.drawString(30, 460, "NVIDIA test report")
            c.drawString(30, 430, "See Figure 1. Revenue grew 20%.")
            for y in [390, 365, 340]: c.line(30, y, 230, y)
            for x in [30, 130, 230]: c.line(x, 340, x, 390)
            for x,y,text in [(40,373,'Year'),(140,373,'Revenue'),(40,348,'2025'),(140,348,'120')]: c.drawString(x,y,text)
            c.showPage();c.drawString(30,460,'Disclosure on second page.');c.save()
            d = parse_document(p, {"id": "P", "url": "https://example.org/r.pdf"}, {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "kind": "pdf"})
            self.assertEqual(d["coverage"]["pages_total"], 2)
            self.assertEqual(d["coverage"]["extracted_words"], d["coverage"]["assigned_words"])
            cells = [u["text"] for u in d["units"] if u["kind"] == "table_cell_candidate"]
            self.assertIn('120', cells)
            self.assertTrue(any('Disclosure' in u['text'] for u in d['units']))
            self.assertTrue(d["coverage"]["structural_invariants_checked"])


if __name__ == "__main__":
    unittest.main()
