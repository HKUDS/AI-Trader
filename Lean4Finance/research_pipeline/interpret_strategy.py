"""First reading, opaque technical scenarios, and conditional reference models."""
from datetime import date, timedelta
from fractions import Fraction
import hashlib
import json
import re
from .interpret_phillip import read_source
from .strategy_specs import SPECS
from .store import Store, write_json, PROJECT
SID_OPEN = 'psr-1c896873b1ab'
TABLES = {SID_OPEN: ('9c64c087c7de2a69e97e1391a19b30272107d9b0f026f09a372a6cf8f88b4d2d', ['Counter', 'Sector', 'Ticker', 'Currency', 'Last Price', 'Time Horizon', 'Entry', 'Stop Loss', 'Target', 'Bloomberg Consensus T/P'], ['NVIDIA Corp', 'Technology', 'NVDA', 'USD', '106.07', '1-3 Month', '106.22', '95.07', '120', '119.73'])}

def frac(q):
    q = Fraction(q)
    return {'numerator': q.numerator, 'denominator': q.denominator}

def value(x):
    return Fraction(x['value']['numerator'], x['value']['denominator'])

def build_one(store, spec, check=False):
    sid = spec['id']
    source = store.registry['sources'][sid]
    logical = json.loads((store.root / source['logical']['file']).read_text())
    blocks = logical['blocks']
    doc = read_source(store, {'id': sid, 'note': spec['note'], 'risks': spec['risks'], 'models': []}, return_document=True)
    doc['schema_version'] = '0.4'
    doc['report_type'] = spec['type']
    doc['document_scope'] = 'acquired_public_HTML_with_explicit_image_and_full_PDF_gaps'
    doc['scenarios'] = []
    doc['numeric_models'] = []
    doc['image_table_readings'] = []

    def anchor(quote):
        matches = [b for b in blocks if quote in b['text']]
        if not matches:
            raise ValueError(sid + ' missing exact quote: ' + quote)
        b = matches[0]
        start = b['text'].index(quote)
        return {'block_id': b['id'], 'quote': quote, 'span': [start, start + len(quote)], 'source_sha256': source['active_sha256'], 'logical_sha256': source['logical']['sha256']}
    for name, quote, note in spec['scenarios']:
        doc['scenarios'].append({'id': sid + ':scenario:' + name, 'source_anchor': anchor(quote), 'interpretation': note, 'predicate_status': 'reported_or_opaque_condition_not_proven_market_law', 'empirical_validation': 'not_performed', 'independent_review': 'pending'})
    if spec['horizon']:
        h = spec['horizon']
        published = logical['metadata']['published_candidate']
        day = date.fromisoformat(published)
        doc['horizon'] = {'source_anchor': anchor(h['quote']), 'literal_weeks': h['weeks'], 'role': 'reported_call_validity_duration' if 'valid for' in h['quote'] else 'reported_expected_timeline', 'derived_calendar_dates': [(day + timedelta(weeks=n)).isoformat() for n in h['weeks']], 'convention': 'Calendar-week addition from publication date; inclusivity, timezone and trading-day convention unadjudicated.'}
    else:
        doc['horizon'] = {'status': 'not_inferred_from_other_reports'}

    def text_input(quote, number, unit, scale='1', note=None):
        a = anchor(quote)
        if not re.search('(?<![\\d.])' + re.escape(number) + '(?![\\d.])', quote):
            raise ValueError('Numeric literal absent ' + number)
        expected_scale = '1000' if unit == 'USD_million' and re.search(re.escape(number) + '\\s*bn\\b', quote) else '1'
        if Fraction(scale) != Fraction(expected_scale):
            raise ValueError('Amount scale does not match printed bn/mn convention')
        return {'value': frac(Fraction(number) * Fraction(scale)), 'unit': unit, 'raw_number': number, 'normalization_factor': scale, 'source_anchor': a, 'reading_basis': 'same_agent_source_text', 'note': note, 'truth_status': 'not_certified'}
    assets = {a.get('sha256'): a for a in json.loads((store.root / 'public_assets/index.json').read_text())['assets']}

    def image_input(column, unit):
        sha, headers, row = TABLES[sid]
        asset = assets[sha]
        if hashlib.sha256((store.root / asset['file']).read_bytes()).hexdigest() != sha:
            raise ValueError('Changed image bytes')
        ref = next((r for r in asset['references'] if r['source_id'] == sid))
        number = row[headers.index(column)].rstrip('%')
        return {'value': frac(number), 'unit': unit, 'raw_number': number, 'normalization_factor': '1', 'source_anchor': {'image_sha256': sha, 'image_file': asset['file'], 'canonical_image_unit': ref['canonical_unit_id'], 'column_header': column, 'column_index': headers.index(column), 'row_index': 0, 'printed_value': row[headers.index(column)], 'source_sha256': source['active_sha256'], 'logical_sha256': source['logical']['sha256']}, 'reading_basis': 'primary_agent_visual_reading_with_tool_transcription', 'truth_status': 'not_certified'}
    if sid in TABLES:
        sha, headers, row = TABLES[sid]
        doc['image_table_readings'].append({'image_sha256': sha, 'headers': headers, 'rows': [row], 'review': 'primary_agent_visual_reading_not_independent_gold', 'actual_fill_verified': False})
        if sid == SID_OPEN:
            doc['horizon'] = {'role': 'reported_expected_holding_horizon', 'literal': '1-3 Month', 'source_anchor': {'image_sha256': sha, 'column_header': 'Time Horizon', 'column_index': headers.index('Time Horizon'), 'row_index': 0}, 'execution_window_inferred': False, 'note': 'Literal image-table horizon retained; no order-validity window or actual entry/exit date is inferred.'}

    def model(kind, label, inputs, assumptions, side=None, reported=None):
        v = {k: value(x) for k, x in inputs.items()}
        m = {'id': sid + f":numeric:{len(doc['numeric_models'])}", 'kind': kind, 'label': label, 'inputs': inputs, 'assumptions': assumptions, 'numeric_basis': 'displayed_nominal_values', 'actual_execution_or_market_truth_verified': False}
        if kind == 'return':
            q = 100 * (v['exit'] - v['entry']) / v['entry'] * (1 if side == 'long' else -1)
        elif kind == 'reward_risk':
            q = abs(v['target'] - v['entry']) / abs(v['stop'] - v['entry'])
        elif kind == 'growth':
            q = 100 * (v['current'] / v['previous'] - 1)
        elif kind == 'share':
            q = 100 * v['numerator'] / v['denominator']
        elif kind == 'multiple':
            q = v['numerator'] / v['denominator']
        elif kind == 'difference':
            q = v['first'] - v['second']
        elif kind == 'component_effect':
            q = 100 * (v['new_component'] - v['old_component']) / v['total']
        elif kind == 'compound':
            q = 100 * ((1 + v['first'] / 100) * (1 + v['second'] / 100) - 1)
        elif kind == 'implied_weight':
            q = (v['total'] - v['remainder']) / (v['component'] - v['remainder'])
            m['additional_outputs'] = {'weight_in_unit_interval': 0 <= q <= 1, 'component_contribution_pp': frac(q * v['component']), 'more_than_five_pp_drag': q * v['component'] < -5}
        else:
            raise ValueError(kind)
        m['value'] = frac(q)
        if side:
            m['side'] = side
        if reported is not None:
            m['reported_value'] = reported
            raw = reported['raw_number']
            digits = len(raw.split('.')[1]) if '.' in raw else 0
            half = Fraction(1, 2 * 10 ** digits)
            m['rounding_half_unit'] = frac(half)
            m['nominal_display_match'] = abs(q - value(reported)) <= half
        doc['numeric_models'].append(m)
    plan_assumptions = ['This is a per-share reference price calculation, not a verified execution or account return.', 'Entry and exit values use the same currency/share basis; no cross-date split adjustment is inferred.', 'Fees, borrow/funding costs, dividends and leverage are excluded. A stop level does not establish its execution price.', 'Two targets are separate exit scenarios; no portfolio allocation or combined profit is inferred.']
    if sid == SID_OPEN:
        entry = image_input('Entry', 'USD_per_share')
        stop = image_input('Stop Loss', 'USD_per_share')
        target = image_input('Target', 'USD_per_share')
        model('return', 'Reference long stop outcome', {'entry': entry, 'exit': stop}, plan_assumptions, side='long')
        model('return', 'Reference long target outcome', {'entry': entry, 'exit': target}, plan_assumptions, side='long')
        model('reward_risk', 'Target reward/planned stop risk', {'entry': entry, 'stop': stop, 'target': target}, plan_assumptions, side='long')
        a = text_input('US$15.5 bn valued Mobileye with about US$383 mn in sales at 43x Sales', '15.5', 'USD_million', '1000', 'Approximate acquisition-value basis; not assumed identical to enterprise value.')
        b = text_input('US$15.5 bn valued Mobileye with about US$383 mn in sales at 43x Sales', '383', 'USD_million', note='Approximate sales; annual period/basis unresolved.')
        rep = text_input('at 43x Sales', '43', 'multiple')
        model('multiple', 'Mobileye displayed purchase-value / sales', {'numerator': a, 'denominator': b}, ['Purchase value and sales are used as nominal same-currency inputs.', 'Enterprise-value adjustments and the sales period remain unresolved; not a confirmed source error.'], reported=rep)
    if sid == 'psr-483a679045a0':
        epsq = 'EPS of USD2.05 (up 138% YoY) beating consensus estimates of USD1.66'
        revq = 'Revenue of USD3.21bn (up 65.5% YoY) beating consensus estimates of USD2.91bn'
        epsa = text_input(epsq, '2.05', 'USD_per_share')
        epsb = text_input(epsq, '1.66', 'USD_per_share')
        total = text_input(revq, '3.21', 'USD_million', '1000')
        model('growth', 'EPS beat versus quoted consensus', {'previous': epsb, 'current': epsa}, ['EPS accounting and share basis must match; no primary-release reconciliation completed.'])
        model('growth', 'Revenue beat versus quoted consensus', {'previous': text_input(revq, '2.91', 'USD_million', '1000'), 'current': total}, ['Same 1Q19 revenue definitions assumed.'])
        cq = 'crypto-specific revenue came in at USD289mn, but guided that they expected it to fall to about USD100mn'
        old = text_input(cq, '289', 'USD_million')
        new = text_input(cq, '100', 'USD_million', note='Approximate guidance amount.')
        model('share', 'Crypto-specific share of total sales', {'numerator': old, 'denominator': total}, ['Reported component/total definitions and quarter are assumed aligned.'])
        model('growth', 'Nominal crypto-specific revenue decline', {'previous': old, 'current': new}, ['Approximate future100 is used as a nominal scenario point, not realised revenue.'])
        model('component_effect', 'Isolated total-sales effect', {'old_component': old, 'new_component': new, 'total': total}, ['All other revenues held fixed as an added scenario assumption.', 'Materiality, profits and actual aggregate growth do not follow from this isolated effect.'])
    canonical = json.loads((store.root / source['canonical']['file']).read_text())
    prefixes = [b['source_anchor'].get('xpath', '') for b in blocks]
    doc['source_citations'] = []
    for ref in canonical['references']:
        x = canonical['units'][ref['source_unit']]['locator'].get('xpath', '')
        if any((p and (x == p or x.startswith(p + '/')) for p in prefixes)):
            doc['source_citations'].append({'reference': ref, 'relation': 'cites_only', 'destination_checked': False, 'supports_claim_verified': False})
    doc['full_report_formalization_complete'] = False
    doc['independent_review'] = 'pending'
    payload = (json.dumps(doc, ensure_ascii=False, indent=2) + '\n').encode()
    sha = hashlib.sha256(payload).hexdigest()
    rel = f'interpretations/{sid}/{sha}.json'
    idx = {'source_id': sid, 'file': rel, 'sha256': sha, 'report_type': spec['type'], 'passages': len(doc['passages']), 'clauses': len(doc['clause_candidates']), 'models': len(doc['numeric_models']), 'scenarios': len(doc['scenarios']), 'blocks': len(doc['block_dispositions']), 'image_tables': len(doc['image_table_readings']), 'independent_review': 'pending', 'full_report_complete': False}
    if check:
        if (store.root / rel).read_bytes() != payload or json.loads((store.root / 'interpretations' / sid / 'index.json').read_text()) != idx:
            raise ValueError('Strategy reading reconstruction mismatch')
    else:
        write_json(store.root / rel, doc)
        write_json(store.root / 'interpretations' / sid / 'index.json', idx)
        source['split'] = 'development'
        source['exposure'] = 'used_for_strategy_first_reading'
        store.save()
    return idx

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    s = Store()
    try:
        records = [build_one(s, x, args.check) for x in SPECS]
        index = {'records': records, 'source_count': len(records), 'specification_sha256': hashlib.sha256((PROJECT / 'research_pipeline/strategy_specs.py').read_bytes()).hexdigest(), 'scope': 'Two NVIDIA company-focused public notes; business and earnings analysis with original trade context, no independent semantic acceptance'}
        path = s.root / 'strategy_reading_index.json'
        if args.check:
            if json.loads(path.read_text()) != index:
                raise ValueError('Strategy population mismatch')
        else:
            write_json(path, index)
        print(json.dumps({k: sum((r[k] for r in records)) for k in ['passages', 'clauses', 'models', 'scenarios', 'blocks', 'image_tables']}))
    finally:
        s.close()
if __name__ == '__main__':
    main()
