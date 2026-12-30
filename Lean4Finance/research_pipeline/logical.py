"""Report-body blocks and first-pass statement candidates with exact provenance.

Candidates are not independent semantic reviews. Layout/role heuristics never
upgrade a source quotation into a fact, support relation, or proved derivation.
"""
from collections import defaultdict
from datetime import datetime
import hashlib
import json
import re
import unicodedata
from urllib.parse import urljoin, urlparse

from .store import Store, write_json, now

DATE = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b")
NUM = re.compile(r"(?<![\w])(?:US\$|USD|S\$|SGD|\$)?\s*[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s*(?:%|bps|bn|mn|million|billion|trillion|x))?(?![\w])", re.I)
PERIOD = re.compile(r"\b(?:[1-4]Q\s?\d{2,4}[eF]?|FY\s?\d{2,4}[eF]?|CY\s?\d{2,4}[eF]?|\d{1,2}M\d{2,4}|TTM|LTM)\b", re.I)
ROLE_PATTERNS = {
    'forecast': r'\b(?:forecast|expect|estimate|project|FY\d+[eF]|will|target price|price target)\b',
    'guidance': r'\b(?:guidance|guided|guides|management expects|management forecasts)\b',
    'assumption': r'\b(?:assum|assuming|if |scenario|base case|bull case|bear case|WACC|terminal growth)',
    'valuation': r'\b(?:DCF|P/E|P/B|PE |P/BV|EV/EBITDA|target price|price target|valuation)\b',
    'historical_report': r'\b(?:reported|posted|achieved|was|were|grew|increased|declined|generated|rose|fell)\b',
    'causal_hypothesis': r'\b(?:driven by|due to|because|attributed to|benefit from|underpinned|translate|tailwind|headwind)\b',
    'recommendation': r'\b(?:BUY|SELL|HOLD|ACCUMULATE|Outperform|Underperform|recommendation|rating)\b',
    'risk': r'\b(?:risk|uncertain|competition|competitive|pressure|threat|downside)\b',
    'definition': r'\b(?:defined as|consists of|comprises|contains|made up of|is calculated)\b',
}


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def normalize_title(value):
    value = unicodedata.normalize('NFKC', value).lower()
    value = re.sub(r'\bnvidia\s+(?:corporation|corp\.?)\b', 'nvidia', value)
    return re.sub(r'[^a-z0-9]+', ' ', value).strip()


def normalized_publisher(value):
    if 'dbs' in value.lower():return 'dbs'
    if 'phillip' in value.lower():return 'phillip'
    if 'bocom' in value.lower():return 'bocom'
    return normalize_title(value)


def roles(text):
    if re.search(r'Important Information|GENERAL DISCLOSURE|DISCLAIMER|not constitute.*offer|no liability', text, re.I):
        return ['disclosure']
    return [name for name, pattern in ROLE_PATTERNS.items() if re.search(pattern, text, re.I)] or ['unclassified']


def statements(text):
    starts = [0] + [m.end() for m in re.finditer(r'(?<=[.!?;])\s+(?=[A-Z+])', text)]
    for start,end in zip(starts,starts[1:]+[len(text)]):
        while start<end and text[start].isspace():start+=1
        while end>start and text[end-1].isspace():end-=1
        if end>start:yield start,end,text[start:end]


def enrich_block(block):
    block['text_sha256']=digest(block['text'])
    block['role_candidates']=['disclosure'] if block.get('section_category')=='disclosure' else roles(block['text'])
    block['semantic_review']='not_reviewed'
    block['statement_candidates']=[]
    if block['kind'] in {'heading','image','control','metadata'} or block['role_candidates']==['disclosure']:
        return block
    for start,end,text in statements(block['text']):
        block['statement_candidates'].append({
            'id':block['id']+':s'+str(len(block['statement_candidates'])),
            'text_span':[start,end], 'text_sha256':digest(text),
            'role_candidates':roles(text),
            'numeric_mentions':[{'raw':m.group().strip(),'span':[m.start(),m.end()]} for m in NUM.finditer(text)],
            'period_mentions':[m.group() for m in PERIOD.finditer(text)],
            'evidence_relation':'quoted_source_candidate',
            'truth_status':'not_asserted', 'formalization_status':'not_formalized',
        })
    return block


def html_blocks(path, source, canonical):
    from lxml import html
    t=html.fromstring(path.read_bytes());tree=t.getroottree()
    candidates=t.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," content-reports ")]')
    if not candidates:raise ValueError('No reviewed publisher-specific report container rule matches')
    container=candidates[0]
    heads=t.xpath('//*[@id="report"]//h1') or [h for h in t.xpath('//h1') if re.search('nvidia|nvda',h.text_content(),re.I)]
    title=source.get('title');published=source.get('published');date_locator=None
    if heads:
        h=heads[0];full=' '.join(h.text_content().split());m=DATE.search(full)
        title=full[:m.start()].strip() if m else full
        if m:
            published=datetime.strptime(m.group(),'%B %d, %Y').date().isoformat();date_locator=tree.getpath(h)
    dates=t.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," titledate ")]')
    if dates:
        try:published=datetime.strptime(' '.join(dates[0].text_content().split()),'%d %b %Y').date().isoformat();date_locator=tree.getpath(dates[0])
        except ValueError:pass
    roots=[container]
    # The POEMS container also contains biography/marketing panels; include only
    # the visible research body, heading/date and separately tagged disclosure.
    if 'poems.com.sg' in urlparse(source['url']).netloc:
        roots=[]
        for child in container:
            cls=child.get('class','') if isinstance(child.tag,str) else ''
            text=' '.join(child.text_content().split()) if isinstance(child.tag,str) else ''
            if child.tag=='h1' or 'titledate' in cls or (child.tag=='div' and cls=='m-top') or text.startswith('Important Information'):
                roots.append(child)
    else:
        if heads:roots.append(heads[0])
        if heads:
            roots += heads[0].getparent().xpath('./div[contains(concat(" ",normalize-space(@class)," ")," call ")]')
    prefixes=[tree.getpath(e) for e in roots]
    units=canonical['units'];selected=[]
    def included(u):
        x=u['locator'].get('xpath','')
        return any(x==p or x.startswith(p+'/') for p in prefixes)
    for u in units:
        if u['kind']=='text_span' and included(u):selected.append(u)
    owners=defaultdict(list)
    owner_kinds={'heading','paragraph','list_item','table_cell','table_header','caption'}
    for u in selected:
        cursor=units[u['parent']];owner=cursor;link_owner=None
        while included(cursor):
            owner=cursor
            # Inline anchors are part of their paragraph/list item. Stopping
            # at <a> silently removed words such as "acquisition" from prose.
            if cursor.get('tag')=='a' and link_owner is None:link_owner=cursor
            if cursor['kind'] in owner_kinds or cursor.get('tag') in {'button','input','select','textarea'}:break
            if cursor['parent'] is None:break
            cursor=units[cursor['parent']]
        if owner['kind'] not in owner_kinds and link_owner is not None:owner=link_owner
        owners[owner['index']].append(u)
    blocks=[];assigned=[];section=[];disclosure_section=False
    for owner_index,parts in sorted(owners.items(),key=lambda x:min(u['index'] for u in x[1])):
        owner=units[owner_index]
        chunks=[];last_index=None
        for u in parts:
            if last_index is not None and any(v.get('tag') in {'br','hr'} for v in units[last_index+1:u['index']]):chunks.append(' ')
            chunks.append(u.get('raw_text',u['text']));last_index=u['index']
        text=' '.join(''.join(chunks).split())
        if not text:continue
        kind=owner['kind'] if owner['kind'] in owner_kinds else 'paragraph'
        if owner.get('tag') in {'button','a','input','select','textarea'}:kind='control'
        element=t.xpath(owner['locator']['xpath'])
        if element and element[0].xpath('.//a') and re.match(r'^(To download full PDF|View Full Report|Trade Now|Click to read the report)',text,re.I):kind='control'
        if element and kind=='paragraph' and len(text)<100:
            bold=' '.join(element[0].xpath('.//strong//text()|.//b//text()'))
            if normalize_title(bold)==normalize_title(text) and bold.strip():kind='heading'
        if kind=='heading':
            section=[text]
            if re.search('Important Information|IMPORTANT DISCLOSURES|GENERAL DISCLOSURE|DISCLAIMER',text,re.I):disclosure_section=True
        anchors=[u['id'] for u in parts];assigned.extend(anchors)
        bid=source['id']+':b'+digest(json.dumps(anchors)+text)[:16]
        blocks.append(enrich_block({'id':bid,'kind':kind,'text':text,'section_path_candidate':list(section),
                                    'section_category':'disclosure' if disclosure_section else 'research_or_metadata',
                                    'source_anchor':{'canonical_sha256':source['canonical']['canonical_sha256'],
                                                     'unit_ids':anchors,'xpath':owner['locator']['xpath']},
                                    'segmentation_status':'publisher_DOM_rule_needs_review'}))
    assets=[]
    for u in units:
        if u['kind']=='image' and included(u):
            url=u.get('src','')
            bid=source['id']+':asset'+digest(u['id'])[:12]
            assets.append({'id':bid,'url':url,'canonical_unit_id':u['id'],'locator':u['locator'],
                           'status':'not_acquired_or_interpreted'})
            blocks.append(enrich_block({'id':bid,'kind':'image','text':u.get('alt',''),
                                        'section_path_candidate':[], 'source_anchor':{'unit_ids':[u['id']],
                                        'canonical_sha256':source['canonical']['canonical_sha256'],'xpath':u['locator']['xpath']},
                                        'asset_url':url,'segmentation_status':'DOM_image'}))
    assert sorted(assigned)==sorted(u['id'] for u in selected)
    metadata={'title_candidate':title,'published_candidate':published,'publication_locator':date_locator,
              'metadata_review':'pending' if not source.get('prior_case_study') else 'inherited_or_extracted_needs_comparison'}
    coverage={'selected_report_text_spans':len(selected),'assigned_text_spans':len(assigned),
              'outside_report_body_text_spans':sum(u['kind']=='text_span' for u in units)-len(selected),
              'scope_roots':prefixes,'report_root_selection':'publisher_rule_not_independent_review'}
    return blocks,assets,metadata,coverage


def pdf_blocks(source,canonical,corpus_root):
    blocks=[];native_count=0;ocr_pages=[];pending_ocr=[]
    active_ocr={};active_manifest=None
    if source.get('active_pdf_ocr'):
        meta=source['active_pdf_ocr'];raw=(corpus_root/meta['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=meta['sha256']:raise ValueError('Active OCR manifest hash mismatch')
        active_manifest=json.loads(raw)
        if active_manifest['source_sha256']!=canonical['source_sha256']:raise ValueError('OCR manifest belongs to another source version')
        active_ocr={r['page']:r for r in active_manifest['pages']}
        if len(active_ocr)!=len(active_manifest['pages']):raise ValueError('Duplicate OCR page records')
    for page in canonical['pages']:
        n=page['number'];words=page['tokens'];native_count+=len(words)
        # Re-segment wide physical lines at a font-relative gutter. These are
        # evidence segments; paragraph hierarchy remains subject to review.
        rows=[]
        for w in sorted(words,key=lambda x:(round(x['bbox'][1]/3),x['bbox'][0])):
            if not rows or abs(w['bbox'][1]-rows[-1][0]['bbox'][1])>3:rows.append([w])
            else:rows[-1].append(w)
        used=[]
        for row in rows:
            segments=[[]]
            for w in sorted(row,key=lambda x:x['bbox'][0]):
                if segments[-1]:
                    prev=segments[-1][-1];threshold=max(10,min(22,1.6*max(prev['font_size'],w['font_size'])))
                    if w['bbox'][0]-prev['bbox'][2]>threshold:segments.append([])
                segments[-1].append(w)
            for segment in segments:
                ids=[w['index'] for w in segment];used+=ids
                text=' '.join(w['text'] for w in segment)
                bbox=[min(w['bbox'][0] for w in segment),min(w['bbox'][1] for w in segment),
                      max(w['bbox'][2] for w in segment),max(w['bbox'][3] for w in segment)]
                bid=source['id']+':p'+str(n)+':t'+digest(json.dumps(ids)+text)[:12]
                blocks.append(enrich_block({'id':bid,'kind':'pdf_text_segment','text':text,
                    'source_anchor':{'canonical_sha256':source['canonical']['canonical_sha256'],'page':n,'token_indices':ids,'bbox':bbox},
                    'segmentation_status':'geometric_candidate_not_semantic_paragraph','section_path_candidate':[]}))
        assert sorted(used)==list(range(len(words)))
        if n in active_ocr:
            record=active_ocr[n];ocr_file=corpus_root/record['file'];image=corpus_root/record['image_file']
            if hashlib.sha256(ocr_file.read_bytes()).hexdigest()!=record['sha256']:raise ValueError('OCR page hash mismatch')
            if hashlib.sha256(image.read_bytes()).hexdigest()!=record['image_sha256']:raise ValueError('OCR raster hash mismatch')
        else:
            if words:continue
            ocr_file=corpus_root/'ocr_candidates'/canonical['source_sha256']/f'page-{n:03d}.json'
            image=ocr_file.with_suffix('.png')
        if not ocr_file.exists():pending_ocr.append(n);continue
        data=json.loads(ocr_file.read_text());assert data['source_sha256']==canonical['source_sha256'] and data['page']==n
        assert hashlib.sha256(image.read_bytes()).hexdigest()==data['image_sha256']
        ocr_hash=hashlib.sha256(ocr_file.read_bytes()).hexdigest();ocr_pages.append(n)
        for i,line in enumerate(data['lines']):
            b=line['bbox_normalized_bottom_left'];assert 0<=b[0]<=b[2]<=1 and 0<=b[1]<=b[3]<=1
            bbox=[b[0]*page['width'],(1-b[3])*page['height'],b[2]*page['width'],(1-b[1])*page['height']]
            blocks.append(enrich_block({'id':source['id']+f':p{n}:ocr{i}','kind':'ocr_line','text':line['text'],
                'source_anchor':{'canonical_sha256':source['canonical']['canonical_sha256'],'page':n,'bbox':bbox,'ocr_sha256':ocr_hash,'ocr_line':i,'image_sha256':data['image_sha256']},
                'ocr_confidence':line['confidence'],'segmentation_status':'OCR_candidate_unreviewed','section_path_candidate':[]}))
    metadata={'title_candidate':source.get('title'),'published_candidate':source.get('published'),'metadata_review':'not_extended_beyond_registry'}
    coverage={'native_tokens_assigned':native_count,'native_tokens_available':sum(len(p['tokens']) for p in canonical['pages']),
              'ocr_candidate_pages':ocr_pages,'pages_without_text_or_ocr':pending_ocr,'ocr_semantic_review':'pending'}
    if active_manifest:
        coverage.update(active_ocr_manifest_sha256=source['active_pdf_ocr']['sha256'],
          native_sparse_pages=[p['number'] for p in canonical['pages'] if len(p['tokens'])<80],
          ocr_supplements_nonempty_native_pages=[p['number'] for p in canonical['pages'] if p['tokens'] and p['number'] in active_ocr],
          reading_view_policy='Native fragments and OCR remain parallel source-bound views, not independent evidence or unique claims.')
    return blocks,[],metadata,coverage


def build_logical(store,source_id):
    source=store.registry['sources'][source_id];c=source['canonical'];canonical=json.loads((store.root/c['file']).read_text())
    assert hashlib.sha256((store.root/c['file']).read_bytes()).hexdigest()==c['canonical_sha256']
    snap=store.active_snapshot(source_id);raw=store.root/snap['file']
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==snap['sha256']
    if snap['kind']=='html':blocks,assets,metadata,coverage=html_blocks(raw,source,canonical)
    else:blocks,assets,metadata,coverage=pdf_blocks(source,canonical,store.root)
    seen={}
    for block in blocks:
        key=normalize_title(block['text'])
        if len(key)>40:
            if key in seen:block['exact_text_duplicate_candidate_of']=seen[key]
            else:seen[key]=block['id']
    family_payload=normalized_publisher(source['publisher'])+'|'+normalize_title(metadata['title_candidate'] or source['url'])+'|'+str(metadata['published_candidate'])
    result={'schema_version':'0.3' if snap['kind']=='html' or source.get('active_pdf_ocr') else '0.2','source_id':source_id,'source_sha256':snap['sha256'],'canonical_sha256':c['canonical_sha256'],
            'metadata':metadata,'family_key_candidate':digest(family_payload), 'family_review':'not_reviewed',
            'blocks':blocks,'image_assets':assets,'coverage':coverage,'semantic_review':'first_pass_candidates_only',
            'derivations_proved':0,'full_report_complete':False}
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();sha=hashlib.sha256(encoded).hexdigest()
    relative=f'logical/{source_id}/{sha}.json';write_json(store.root/relative,result)
    previous=source.get('logical',{})
    if previous.get('sha256') and previous['sha256']!=sha:
        history=source.setdefault('logical_history',[])
        if previous['sha256'] not in {p['sha256'] for p in history}:history.append(previous)
    source['logical']={'file':relative,'sha256':sha,'blocks':len(blocks),'statement_candidates':sum(len(b['statement_candidates']) for b in blocks),'status':'candidate_unreviewed'}
    source['pipeline_exposure']='parsed_and_candidate_segmented_before_evaluation_freeze'
    source['family_key_candidate']=result['family_key_candidate'];source['catalog_metadata']=metadata
    store.save()
    return {'id':source_id,**source['logical']}


def main():
    store=Store();results=[]
    try:
        for source in list(store.registry['sources'].values()):
            if source.get('kind')!='report' or not source.get('canonical') or 'file' not in source['canonical']:continue
            try:results.append(build_logical(store,source['id']))
            except Exception as e:
                source['logical']={'status':'failed','error':str(e)};store.save();results.append({'id':source['id'],'status':'failed','error':str(e)})
        families=defaultdict(list)
        for s in store.registry['sources'].values():
            if s.get('family_key_candidate'):families[s['family_key_candidate']].append(s['id'])
        write_json(store.root/'family_candidates.json',{'status':'metadata_candidates_not_independently_reviewed','families':dict(families)})
        write_json(store.root/'logical_summary.json',{'built_at':now(),'sources':results,'semantic_review':'not_completed'})
        print(json.dumps({'sources':len(results),'failed':sum(r['status']=='failed' for r in results),'blocks':sum(r.get('blocks',0) for r in results),'statement_candidates':sum(r.get('statement_candidates',0) for r in results),'multi_source_family_candidates':[v for v in families.values() if len(v)>1]},ensure_ascii=False))
    finally:store.close()


if __name__=='__main__':main()
