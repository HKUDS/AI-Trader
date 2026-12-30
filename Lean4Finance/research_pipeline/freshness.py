"""Do not display old certificates as current after source/segmentation changes."""
import hashlib
import json

def reading_is_current(store, index, _seen=None):
    try:
        raw = (store.root / index['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest() != index['sha256']:
            return False
        d = json.loads(raw)
        s = store.registry['sources'][d['source_id']]
        seen = set() if _seen is None else set(_seen)
        if d['source_id'] in seen:
            return False
        seen.add(d['source_id'])
        if d['source_sha256'] != s.get('active_sha256') or d['logical_sha256'] != s.get('logical', {}).get('sha256'):
            return False
        logical = (store.root / s['logical']['file']).read_bytes()
        if hashlib.sha256(logical).hexdigest() != d['logical_sha256']:
            return False
        canonical = s['canonical']
        logical_doc = json.loads(logical)
        if logical_doc['canonical_sha256'] != canonical['canonical_sha256']:
            return False
        if hashlib.sha256((store.root / canonical['file']).read_bytes()).hexdigest() != canonical['canonical_sha256']:
            return False
        snapshot = store.active_snapshot(d['source_id'])
        if hashlib.sha256((store.root / snapshot['file']).read_bytes()).hexdigest() != d['source_sha256']:
            return False
        if d.get('mirror_of'):
            peer = d['mirror_of']
            pi = json.loads((store.root / 'interpretations' / peer['source_id'] / 'index.json').read_text())
            if pi['sha256'] != peer['reading_sha256'] or not reading_is_current(store, pi, seen):
                return False
        return True
    except (KeyError, FileNotFoundError, ValueError, StopIteration, TypeError):
        return False

def batch_is_current(store, index):
    return bool(index and index.get('records') and all((reading_is_current(store, r) for r in index['records'])))

def argument_certificate_is_current(store, result):
    from .argument_graphs import generate
    from .store import PROJECT
    try:
        if not result:
            return False
        generate(store, True)
        if hashlib.sha256((store.root / 'argument_graph_manifest.json').read_bytes()).hexdigest() != result['manifest_sha256']:
            return False
        return all((hashlib.sha256((PROJECT / name).read_bytes()).hexdigest() == h for name, h in result['core_hashes'].items()))
    except (KeyError, OSError, ValueError, StopIteration, TypeError):
        return False
