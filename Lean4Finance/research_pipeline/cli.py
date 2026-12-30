import argparse
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.parse import urlparse
import xml.etree.ElementTree as ET
from .parse import parse_document
from .store import Store, PROJECT, DEFAULT_CORPUS, now, write_json

def sitemap_locations(tree):
    """Only sitemap/url entries' direct loc, never image:loc descendants."""
    locations = []
    for entry in tree:
        if entry.tag.split('}')[-1] not in {'sitemap', 'url'}:
            continue
        for child in entry:
            if child.tag.split('}')[-1] == 'loc' and child.text:
                locations.append(child.text.strip())
                break
    return locations

def discover(store, url, proxy, cached=False):
    host = urlparse(url).netloc
    run = {'started_at': now(), 'method': 'publisher_sitemap', 'parser_version': '0.1.1', 'root_url': url, 'matching_rule': 'nvidia or nvda in report URL', 'visited': [], 'candidates': [], 'status': 'running', 'limitation': 'URL-name discovery can miss sector reports and documents not listed by the publisher; not global completeness.'}
    store.registry['discovery_runs'].append(run)
    queue = [url]
    seen = set()
    while queue:
        current = queue.pop(0)
        if current in seen:
            continue
        seen.add(current)
        index_id = 'index-' + hashlib.sha256(current.encode()).hexdigest()[:16]
        store.candidate(index_id, current, host, kind='discovery_index', split='not_applicable')
        snapshot = store.active_snapshot(index_id) if cached and store.registry['sources'][index_id].get('active_sha256') else store.fetch(index_id, proxy=proxy)
        if snapshot is None or snapshot['kind'] != 'xml':
            run['visited'].append({'url': current, 'status': 'failed'})
            store.save()
            continue
        tree = ET.fromstring((store.root / snapshot['file']).read_bytes())
        tag = tree.tag.split('}')[-1]
        locations = sitemap_locations(tree)
        run['visited'].append({'url': current, 'status': 'fetched', 'sha256': snapshot['sha256'], 'locations': len(locations)})
        if tag == 'sitemapindex':
            queue.extend((u for u in locations if urlparse(u).netloc == host and 'reports-sitemap' in u))
        else:
            for report_url in locations:
                if urlparse(report_url).netloc != host or not urlparse(report_url).path.startswith('/reports/') or (not re.search('nvidia|nvda', report_url, re.I)):
                    continue
                source_id = 'psr-' + hashlib.sha256(report_url.encode()).hexdigest()[:12]
                store.candidate(source_id, report_url, 'Phillip Securities Research', discovered_via=current, document_scope='candidate_not_reviewed', exposure='url_metadata_only')
                if source_id not in run['candidates']:
                    run['candidates'].append(source_id)
        store.save()
        if not cached:
            time.sleep(0.5)
    run['finished_at'] = now()
    run['status'] = 'completed_with_gaps' if any((v['status'] == 'failed' for v in run['visited'])) else 'listed_sitemaps_scanned'
    store.save()
    print(json.dumps({'visited_sitemaps': len(run['visited']), 'candidate_reports': len(run['candidates']), 'status': run['status']}))

def parse_source(store, source_id):
    source = store.registry['sources'][source_id]
    if store.registry.get('scope', {}).get('language') == 'en' and source.get('kind') == 'report' and (not str(source.get('language') or '').lower().startswith('en')):
        raise ValueError('Confirm the English language of this report before parsing')
    if store.registry.get('scope', {}).get('subject') == 'nvidia_company' and source.get('kind') == 'report' and source.get('subject_scope') != 'nvidia_company':
        raise ValueError('Confirm the NVIDIA company-research subject before parsing')
    snapshot = store.active_snapshot(source_id)
    started = time.monotonic()
    try:
        data = parse_document(store.root / snapshot['file'], source, snapshot)
        if any((i['kind'] == 'full_pdf_requires_login' for i in data['issues'])):
            source['availability'] = 'public_html_available_full_pdf_requires_login'
            source['document_scope'] = 'public_html_only_full_pdf_not_acquired'
        canonical_bytes = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode()
        canonical_hash = hashlib.sha256(canonical_bytes).hexdigest()
        relative = Path('canonical') / source_id / (canonical_hash + '.json')
        write_json(store.root / relative, data)
        previous = source.get('canonical')
        if previous and previous.get('file') != str(relative):
            source.setdefault('canonical_history', []).append(previous)
            if source.get('structure_certificate'):
                source.setdefault('superseded_structure_certificates', []).append(source.pop('structure_certificate'))
        source['canonical'] = {'file': str(relative), 'source_sha256': snapshot['sha256'], 'canonical_sha256': canonical_hash, 'parsed_at': now(), 'status': 'structural_extraction_complete_semantics_pending', 'units': len(data['units']), 'references': len(data['references']), 'issues': len(data['issues']), 'seconds': round(time.monotonic() - started, 3)}
        source['formalization_status'] = 'structure_extracted_not_lean_certified'
        print(json.dumps({'id': source_id, **source['canonical']}, ensure_ascii=False))
    except Exception as error:
        source['canonical'] = {'status': 'parse_failed', 'error': str(error), 'source_sha256': snapshot['sha256']}
        print(json.dumps({'id': source_id, **source['canonical']}, ensure_ascii=False))
    store.save()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--corpus', type=Path, default=DEFAULT_CORPUS)
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('import-v1')
    d = sub.add_parser('discover-sitemap')
    d.add_argument('url')
    d.add_argument('--proxy', default='http://127.0.0.1:1082')
    d.add_argument('--cached', action='store_true')
    f = sub.add_parser('fetch')
    f.add_argument('ids', nargs='+')
    f.add_argument('--proxy', default='http://127.0.0.1:1082')
    parser = sub.add_parser('parse')
    parser.add_argument('ids', nargs='+')
    sub.add_parser('status')
    args = p.parse_args()
    store = Store(args.corpus)
    if args.command == 'import-v1':
        raise ValueError('Legacy mixed-scope importer was retired')
    elif args.command == 'discover-sitemap':
        discover(store, args.url, args.proxy, args.cached)
    elif args.command == 'fetch':
        for source_id in args.ids:
            snap = store.fetch(source_id, proxy=args.proxy)
            print(json.dumps({'id': source_id, 'snapshot': snap, 'availability': store.registry['sources'][source_id]['availability']}))
    elif args.command == 'parse':
        for source_id in args.ids:
            parse_source(store, source_id)
    else:
        reports = [s for s in store.registry['sources'].values() if s.get('kind', 'report') == 'report']
        print(json.dumps({'scope': store.registry['scope'], 'reports': [{k: s.get(k) for k in ['id', 'url', 'availability', 'canonical', 'formalization_status', 'split']} for s in reports]}, ensure_ascii=False, indent=2))
    store.close()
if __name__ == '__main__':
    main()
