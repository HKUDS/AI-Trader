"""Shared native PDF location primitives for company-report readers."""
from fractions import Fraction
import hashlib
import json
import re
import unicodedata
from .store import Store, write_json

def normalize_with_map(text):
    out = []
    positions = []
    for i, char in enumerate(text):
        chars = unicodedata.normalize('NFKC', char).casefold().replace('’', "'").replace('−', '-')
        for c in chars:
            if not c.isspace():
                out.append(c)
                positions.append(i)
    return (''.join(out), positions)

def native_region(canonical, page, bbox):
    pg = canonical['pages'][page - 1]
    selected = []
    for word in pg['tokens']:
        b = word['bbox']
        x = (b[0] + b[2]) / 2
        y = (b[1] + b[3]) / 2
        if bbox[0] <= x <= bbox[2] and bbox[1] <= y <= bbox[3]:
            selected.append(word)
    rows = []
    for word in sorted(selected, key=lambda w: (round(w['bbox'][1] / 3), w['bbox'][0])):
        if not rows or abs(word['bbox'][1] - rows[-1][0]['bbox'][1]) > 3:
            rows.append([word])
        else:
            rows[-1].append(word)
    ordered = [w for row in rows for w in sorted(row, key=lambda w: w['bbox'][0])]
    spans = []
    offset = 0
    for w in ordered:
        spans.append({'token_index': w['index'], 'span': [offset, offset + len(w['text'])], 'bbox': w['bbox']})
        offset += len(w['text']) + 1
    return {'text': ' '.join((w['text'] for w in ordered)), 'token_indices': [w['index'] for w in ordered], 'token_text_map': spans}

def anchor(region, quote):
    normal, mapping = normalize_with_map(region['text'])
    needle, _ = normalize_with_map(quote)
    start = normal.find(needle)
    if start < 0:
        raise ValueError('Missing normalized quote in ' + region['id'] + ': ' + quote)
    a, b = (mapping[start], mapping[start + len(needle) - 1] + 1)
    covered = [t for t in region.get('token_text_map', []) if t['span'][0] < b and t['span'][1] > a]
    bbox = [min((t['bbox'][0] for t in covered)), min((t['bbox'][1] for t in covered)), max((t['bbox'][2] for t in covered)), max((t['bbox'][3] for t in covered))] if covered else None
    return {'region_id': region['id'], 'source_quote': quote, 'raw_excerpt': region['text'][a:b], 'span': [a, b], 'page': region['page'], 'token_indices': [t['token_index'] for t in covered], 'bbox': bbox, 'matching_convention': 'Whitespace/NFKC/case/curly-apostrophe normalization only; no word or number substitution.'}

def q(v):
    f = Fraction(v)
    return {'numerator': f.numerator, 'denominator': f.denominator}
