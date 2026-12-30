"""Native and OCR views stay separate, with explicit interpretation and missing evidence."""
import hashlib, json
from fractions import Fraction
from .store import Store, write_json
from .interpret_pdf_bundle import native_region, anchor, normalize_with_map, q
from .interpret_dbs26 import fraction
from .remaining_dbs_specs import NOV, NOV_PAGES, NOV_CLAIMS

def read_checked(root, meta, key='sha256'):
    raw = (root / meta['file']).read_bytes()
    if hashlib.sha256(raw).hexdigest() != meta[key]:
        raise ValueError('Changed input ' + meta['file'])
    return json.loads(raw)

def build(s, sid, check=False):
    if sid != NOV: raise ValueError("Only the NVIDIA company report is in scope")
    src = s.registry['sources'][sid]
    snap = s.active_snapshot(sid)
    if hashlib.sha256((s.root / snap['file']).read_bytes()).hexdigest() != snap['sha256']:
        raise ValueError('Source drift')
    can = read_checked(s.root, src['canonical'], 'canonical_sha256')
    logical = read_checked(s.root, src['logical'])
    pages = NOV_PAGES
    regions = []
    ocr_pages = {}
    ocr_meta = {}

    def region(name, page, bbox):
        content = native_region(can, page, bbox)
        method = 'canonical_native_words'
        r = {'id': sid + ':region:' + name, 'name': name, 'page': page, 'bbox': bbox, 'method': method, **content}
        regions.append(r)
        return r
    region('main', 1, [38, 105, 352, 540])
    region('sidebar', 1, [360, 145, 571, 380])
    region('date', 1, [500, 75, 570, 90])
    region('headline', 1, [38, 65, 500, 105])
    for n in range(2, 8):
        region(f'p{n}', n, [38, 80, 570, 744])
    by = {r['name']: r for r in regions}

    def locate(r, quote):
        a = anchor(r, quote)
        return a
    claims = []
    for key, rname, quote, role, note in NOV_CLAIMS:
        claims.append({'id': sid + ':claim:' + key, 'role': role, 'anchor': locate(by[rname], quote), 'interpretation_note': note, 'independent_semantic_review': 'pending', 'truth_status': 'not_certified'})
    cells = []
    tables = []
    computations = []
    timing = []
    open_models = []
    p2 = [b for b in logical['blocks'] if b['source_anchor']['page'] == 2]

    def at(y):
        return sorted([b for b in p2 if abs(b['source_anchor']['bbox'][1] - y) < 0.7], key=lambda b: b['source_anchor']['bbox'][0])
    financial = [('Sales', 'revenue', 'USD_million'), ('% y/y', 'revenue_growth', 'percent'), ('Gross Profit', 'gross_profit', 'USD_million'), ('% y/y', 'gross_profit_growth', 'percent'), ('EBITDA', 'ebitda', 'USD_million'), ('% y/y', 'ebitda_growth', 'percent'), ('Net Profit', 'net_profit', 'USD_million'), ('% y/y', 'net_profit_growth', 'percent'), ('FCF', 'free_cash_flow', 'USD_million'), ('% y/y', 'free_cash_flow_growth', 'percent'), ('CAPEX', 'capital_expenditure', 'USD_million'), ('% y/y', 'capital_expenditure_growth', 'percent'), ('EBITDA Margin (%)', 'ebitda_margin', 'percent'), ('Net Margin (%)', 'net_margin', 'percent'), ('ROA (%)', 'roa', 'percent'), ('ROE (%)', 'roe', 'percent'), ('Tax Rate (%)', 'tax_rate', 'percent')]
    valuation = [('P/E (x)', 'price_earnings', 'multiple'), ('P/B (x)', 'price_book', 'multiple'), ('Dividend Yield (%)', 'dividend_yield', 'percent'), ('EV/EBITDA (x)', 'ev_ebitda', 'multiple'), ('FCF Yield (%)', 'fcf_yield', 'percent')]
    credit = [('Debt / Equity (%)', 'debt_equity', 'percent'), ('Net Debt / Equity (x)', 'net_debt_equity', 'multiple'), ('Debt / Assets (%)', 'debt_assets', 'percent'), ('Net Debt / Assets (x)', 'net_debt_assets', 'multiple'), ('EBITDA / Int Exp (%)', 'ebitda_interest', 'percent_as_printed_definition_pending'), ('ST Debt / Total Debt (x)', 'short_total_debt', 'multiple'), ('Debt / EBITDA (x)', 'debt_ebitda', 'multiple'), ('[Cash + CFO] / ST Debt (%)', 'liquidity_ratio', 'percent_as_printed_definition_pending'), ('Receivables Days', 'receivable_days', 'days'), ('Days Payable', 'payable_days', 'days'), ('Inventory Days', 'inventory_days', 'days')]
    for name, hy, ys, defs in [('financial', 120.32, [132.33 + i * 12.004 for i in range(12)] + [287.77 + i * 12.004 for i in range(5)], financial), ('valuation', 397.61, [409.61 + i * 12.004 for i in range(5)], valuation), ('credit', 519.45, [531.45 + i * 12.004 for i in range(11)], credit)]:
        heads = at(hy)
        if [b['text'] for b in heads] != ['FY Jan', 'FY2024(A)', 'FY2025(A)', 'FY2026(A)', 'FY2027(F)', 'FY2028(F)']:
            raise ValueError('Header geometry mismatch')
        rows = []
        for y, (label, metric, unit) in zip(ys, defs):
            row = at(y)
            if len(row) != 6 or row[0]['text'] != label:
                raise ValueError('Table row mismatch ' + metric + str([b['text'] for b in row]))
            ids = []
            for j, b in enumerate(row[1:]):
                year = 2024 + j
                cid = sid + f':cell:{metric}:{year}'
                ids.append(cid)
                cells.append({'id': cid, 'metric': metric, 'unit': unit, 'raw_value': b['text'], 'value': fraction(b['text']), 'period': heads[j + 1]['text'], 'fiscal_header': 'FY Jan', 'role': 'reported_forecast' if year >= 2027 else 'source_reported_historical', 'accounting_basis': 'source_label_only_pending', 'anchor': {'page': 2, 'value_block': b['id'], 'row_block': row[0]['id'], 'column_block': heads[j + 1]['id'], 'fiscal_header_block': heads[0]['id'], 'bbox': b['source_anchor']['bbox'], 'method': 'canonical_native_text_with_Ghostscript_page_review'}})
            rows.append({'label': label, 'metric': metric, 'cells': ids})
        tables.append({'id': name, 'page': 2, 'rows': rows, 'raw_fiscal_header': 'FY Jan', 'independent_review': 'pending'})
    lookup = {(c['metric'], c['period'][2:6]): c for c in cells}

    def calc(key, kind, inputs, shown):
        vals = [Fraction(v['value']['numerator'], v['value']['denominator']) for v in inputs]
        answer = 100 * (vals[1] / vals[0] - 1) if kind == 'growth' else 100 * vals[1] / vals[0]
        reported = Fraction(shown['value']['numerator'], shown['value']['denominator'])
        computations.append({'id': sid + ':calc:' + key, 'kind': kind, 'input_ids': [x['id'] for x in inputs], 'reported_cell': shown['id'], 'value': q(answer), 'displayed': q(reported), 'nominal_match': abs(answer - reported) <= Fraction(1, 20), 'display_tolerance': q('0.05'), 'assumptions': ['Same row definitions and stated fiscal periods.', 'Displayed amounts treated as nominal inputs; hidden precision and accounting basis remain unresolved.'], 'kernel_proof_status': 'pending', 'independent_semantic_review': 'pending'})
    for metric in ['revenue', 'gross_profit', 'ebitda', 'net_profit', 'free_cash_flow', 'capital_expenditure']:
        for year in range(2025, 2029):
            calc(metric + '_' + str(year), 'growth', [lookup[metric, str(year - 1)], lookup[metric, str(year)]], lookup[metric + '_growth', str(year)])
    for metric, ratio in [('ebitda', 'ebitda_margin'), ('net_profit', 'net_margin')]:
        for year in range(2024, 2029):
            calc(ratio + '_' + str(year), 'share', [lookup['revenue', str(year)], lookup[metric, str(year)]], lookup[ratio, str(year)])
    timing = [{'kind': 'header_date', 'date': '2026-11-18', 'claim': sid + ':claim:header_date'}, {'kind': 'price_date', 'date': '2026-11-20', 'claim': sid + ':claim:price_date', 'available_on_header_date': 'not_established'}]
    open_models = [{'id': sid + ':open:target_PE', 'expression': 'target = CY27F EPS ×13', 'available_claims': [sid + ':claim:buy', sid + ':claim:pe_basis'], 'missing_inputs': ['Independent CY27F EPS and share/accounting basis.'], 'inverse_diagnostic': '200/13 is an implied EPS, not independently reconstructed target evidence.', 'period_warning': 'FY Jan2027F is not automatically CY27F.'}]
    edges = [{'kind': 'reports', 'from': c['anchor']['region_id'], 'to': c['id'], 'deductive': False, 'semantic_review': 'pending'} for c in claims]
    for c in cells:
        origin = c['anchor'].get('region_id', c['anchor'].get('value_block'))
        edges.append({'kind': 'locates', 'from': origin, 'to': c['id']})
    for calc in computations:
        for parent in calc['input_ids']:
            edges.append({'kind': 'calculation_input', 'from': parent, 'to': calc['id']})
    supports = [('capacity', 'guidance130'), ('structural_demand', 'buy'), ('rubin_revenue', 'buy'), ('backlog', 'guidance130')]
    qualifiers = [('conversion_condition', 'guidance130'), ('execution_condition', 'buy'), ('neocloud_risk', 'buy'), ('competition', 'buy')]
    for kind, pairs in [('supports_candidate', supports), ('qualifies_candidate', qualifiers)]:
        for a, b in pairs:
            edges.append({'kind': kind, 'from': sid + ':claim:' + a, 'to': sid + ':claim:' + b, 'deductive': False, 'independent_semantic_review': 'pending'})
    render_index = json.loads((s.root / 'page_renders/index.json').read_text())
    visuals = [r for r in render_index['records'] if r['source_id'] == NOV and '/gs-page-' in r['file']]
    for r in visuals:
        filename = r['file']
        digest = r['sha256']
        if hashlib.sha256((s.root / filename).read_bytes()).hexdigest() != digest:
            raise ValueError('Visual reading basis changed')
    result = {'schema_version': '0.1', 'source_id': sid, 'source_sha256': snap['sha256'], 'canonical_sha256': src['canonical']['canonical_sha256'], 'logical_sha256': src['logical']['sha256'], 'title': src['title'], 'page_inventory': [{'page': n, 'title': t, 'scope': scope, 'independent_review': 'pending'} for n, (t, scope) in pages.items()], 'regions': regions, 'claims': claims, 'tables': tables, 'cells': cells, 'computations': computations, 'open_models': open_models, 'edges': edges, 'timing': timing, 'block_dispositions': [{'block_id': b['id'], 'page': b['source_anchor']['page'], 'scope': pages[b['source_anchor']['page']][1], 'status': 'retained; first reading separate; not complete semantic acceptance'} for b in logical['blocks']], 'source_references': can['references'], 'ocr_manifest': src.get('active_pdf_ocr'), 'visual_reading_inputs': visuals, 'independent_semantic_review': 'pending', 'full_report_complete': False, 'open_issues': ['Damaged PDFium raster was replaced for reading by Ghostscript; native source retained.', 'Header18Nov and price20Nov availability conflict remains unresolved.', 'CY27F valuation basis differs from FY Jan table labels.', 'Accounting definitions and some printed percentage/multiple units remain unresolved.', 'Unlabelled price-chart points are not inferred.'], 'heldout': False}
    raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
    sha = hashlib.sha256(raw).hexdigest()
    rel = f'interpretations/{sid}/{sha}.json'
    index = {'source_id': sid, 'file': rel, 'sha256': sha, 'pages': len(pages), 'claims': len(claims), 'cells': len(cells), 'computations': len(computations), 'blocks': len(logical['blocks']), 'independent_review': 'pending', 'full_report_complete': False}
    if check:
        if (s.root / rel).read_bytes() != raw or json.loads((s.root / 'interpretations' / sid / 'index.json').read_text()) != index:
            raise ValueError('Frozen remaining-DBS reading drift')
    else:
        write_json(s.root / rel, result)
        write_json(s.root / 'interpretations' / sid / 'index.json', index)
    return index

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    s = Store()
    try:
        records = [build(s, sid, a.check) for sid in [NOV]]
        index = {'records': records, 'scope': 'NVIDIA company PDF first-reading inventory; independent semantic review pending.'}
        dest = s.root / 'remaining_dbs_reading_index.json'
        if a.check:
            if json.loads(dest.read_text()) != index:
                raise ValueError('Population drift')
        else:
            write_json(dest, index)
        print({k: sum((r[k] for r in records)) for k in ['pages', 'claims', 'cells', 'computations', 'blocks']})
    finally:
        s.close()
if __name__ == '__main__':
    main()
