from audit import *
from collections import Counter,defaultdict
from statistics import median
def headings(k,layout):
 b=blocks(k);freq=Counter(t.strip().lower() for t in b.values())
 scores=defaultdict(list);heights=defaultdict(list)
 for i,p,row,kind,box,size,bold,header,_ in layout:
    if kind=='text' and len(b[i])>=12:heights[p].append(size)
 typical=median([s for a in heights.values() for s in a])
 for i,p,row,kind,box,size,bold,header,_ in layout:
    s=b[i].strip()
    if not (kind=='text' and 3<len(s)<105 and re.search('[A-Za-z]{3}',s) and not s.endswith(('.',',',';'))):continue
    local=median(heights[p]) if heights[p] else typical
    if freq[s.lower()]>max(2,len(heights)//3) or re.search(r'(?i)^(?:page|figure|source|www\.|https?:|table\s+\d)',s):continue
    if size>=local*1.17 or (bold and size>=typical and len(s.split())<10) or re.match(r'^[1-9]\d?(?:[.\-]\d+)*[. :]+\s*[A-Z]',s):
        scores[p].append(i)
 return scores
def partition(k,layout):
 b=blocks(k);per=defaultdict(list);hh=headings(k,layout)
 for i,p,*_ in layout:per[p].append(i)
 sizes={p:sum(len(b[i])+7 for i in v) for p,v in per.items()}
 groups=[];start=1;size=0
 for p in sorted(per):
    heading=any(i<per[p][0]+15 for i in hh[p])
    if size and (size+sizes[p]>23500 or size>=13000 and heading):
        groups.append((start,p-1));start=p;size=0
    size+=sizes[p]
 groups.append((start,max(per)))
 if len(groups)>1 and sum(sizes[i] for i in range(groups[-1][0],max(per)+1))<3800:
    groups[-2:]=[(groups[-2][0],max(per))]
 def group(start,end):
    ids=[i for p in range(start,end+1) for i in per[p]]
    return dict(pages=[start,end],start=min(ids),end=max(ids),heads=[i for p in range(start,end+1) for i in hh[p]])
 out=[group(*z) for z in groups]
 assert [i for g in out for i in range(g['start'],g['end']+1)]==list(range(len(b)))
 return out
def segment():
 allmeta=read('layout.json');docs={}
 for k in CASES:
    meta=allmeta[k];layout=meta['blocks'];b=blocks(k)
    assert read(O/(k+'-intake.json'))['source']==sha(file(k))
    sections=partition(k,layout)
    docs[k]=sections
    for j,g in enumerate(sections):
        ix=g['start'];end=g['end'];p,q=g['pages'];lines=[];last=0
        for i in range(ix,end+1):
            _,pg,row,kind,box,size,bold,header,_=layout[i]
            if pg!=last:lines.append('--- PDF PAGE '+str(pg)+' ---');last=pg
            lines.append(str(i)+' '+b[i])
        intro=common+"""
This is ONE physical section packet of a longer report. Inspect every included section, even later tables, notes and risks. Extract ALL material distinct facts, analyst assumptions, forecasts, valuation steps, choices, alternative methods, price/date context, growth evidence and qualifications actually present HERE. The number of rows depends on the content, there is NO quota. Ignore table of contents, boilerplate, unrelated peer lists and decorative charts. Multiple coherent data points in the same time series may form one row. Include operating evidence, investment/cash needs and any link into forecasts, especially numbers with comparisons and causal explanations. Do not invent context absent from this packet. Treat visible conflicts separately. Avoid hard-to-verify paraphrases and unnecessary derived arithmetic. Preserve reported digits, units, dates, attribution, conditions and comparison basis verbatim. No invented values. Identify conditions as conditions. A fact on another page is not support for a statement here.
Return plain one-line pipe records only, not markdown or JSON. Each line must be
topicNumber|kind|comma-separated exact original block IDs|one compact precise Chinese statement with original units
Kind is fact, forecast, assumption, mechanism, inference, method, conclusion, or risk. Topic number must be one integer from the list above. One coherent assertion per line. Cite ALL evidence needed for every clause, including specific number, unit, denominator, period and applicable row/header IDs, even if far away, especially for tables. Block numbers are printed at the start of each line. Use commas not ranges; omit page numbers. Do not guess years, billions, signs, thresholds, weights, periods or PEG scale, never claim absence elsewhere. No row count limit. If nothing material return only NONE|brief reason.
"""
        emit(k,'part'+str(j),intro+f'\nPhysical pages {p} to {q}, source blocks {ix} through {end}, likely heading block IDs '+','.join(map(str,g['heads']))+'\n'+'\n'.join(lines))
    print(k,len(sections),'packets',[(s['pages'],len(s['heads'])) for s in sections])
 seal(O/'segmentation.json',docs)
 print('Total',sum(map(len,docs.values())))

