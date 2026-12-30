from review import *
LEG='f1e959807';PUB='dd78fcdb8';MAIN='925735adf'
def rat(x):
 v=F(str(x));return f'({v.numerator} / {v.denominator} : Rat)'
def term(t,ctx,guard):
 if t[0]=='cell':return ctx(t[1]+'!'+t[2])
 if t[0]=='num':return rat(t[1])
 assert t[0]=='op' and t[1] in '+-*/',t
 a,b=[term(k,ctx,guard) for k in t[2:]]
 if t[1]=='/':guard.add(b)
 return '('+a+' '+t[1]+' '+b+')'
def prepare():
 a=read(OUT/'audit.json');proofs=[]
 def add(book,key,name,kind,prop,desc,bind=''):
    proofs.append(dict(book=book,key=key,name=name,kind=kind,desc=desc,decl='theorem '+name+' '+bind+' : '+prop+' := by '))
 for k,book in [('legacy',LEG),('public',PUB)]:
    for r in a[k]['rules']:
        if r['status']!='相同表达':continue
        names={};guard=set()
        def ctx(key):return names.setdefault(key,'v'+key.split('!')[-1])
        lhs,rhs=[term(normalized(r[i]),ctx,guard) for i in ['implAST','specAST']]
        bind='('+' '.join(names.values())+' : Rat)'+''.join(' (_nz'+str(i)+' : '+b+' ≠ 0)' for i,b in enumerate(sorted(guard)))
        add(book,r['key'],k+'_'+r['cell'],'identity',lhs+' = '+rhs,'归一化后两式相同，要求输入为数值且分母非零。变量对应同表地址。',bind)
 for item in a['issuer']:
    diff=rat(item['cell'])+' - '+rat(item['amount'].replace(',',''))+' / 1000000'
    add(MAIN,item['key'],'annual_'+str(item['year'])+'_'+str(len(proofs)),'closed',f'-(1/20 : Rat) ≤ {diff} ∧ {diff} ≤ (1/20 : Rat)',item['label']+' · 年报第 '+str(item['page'])+' 页，转百万元后误差不超过 0.05。')
 for i,r in enumerate(a['controls']):
    d=' - '.join(map(rat,r['values']));eps=rat(r['halfWidth'])
    add(MAIN,r['cells'][0],'control_'+str(i),'closed',f'-{eps} ≤ {d} ∧ {d} ≤ {eps}',r['period']+' · '+r['name']+'，逐项显示精度界，非全表共同可行性的证明。')
 cells=read(OUT/(LEG+'.graph.json'))['cells']
 def m(i):return rat(cells['模型!'+i]['raw'])
 def availability(key):
    if key=='模型!F5':return 'sales'
    if key=='模型!B27':return 'cash'
    node=cells[key]
    if node['kind']!='f':return 'true'
    assert not node.get('warnings')
    xs=[availability(p) for p in node['direct']]
    return '('+' && '.join(xs or ['true'])+')'
 for t in ['H8','H10','B30','B32']:
    correct='(sales && cash)' if t.startswith('B') else 'true'
    add(LEG,'模型!'+t,'needs_'+t,'closed','∀ sales cash : Bool, '+availability('模型!'+t)+' = '+correct,'仅描述原表静态依赖的可解析性。假定除 F5 与 B27 外其余输入和运算有效，未填入任何值。')
 rate=term(normalized(cells['模型!B22']['ast']),lambda key:m(key.split('!')[1]),set())
 add(LEG,'模型!B22','positive_spread','closed',rate+' - '+m('B23')+' = (47/10000 : Rat) ∧ '+rate+' > '+m('B23'),'永续增长率比股权成本低 47 个基点，仅验证分母。')
 shares=next(i for i in a['issuer'] if i['key']=='资产负债表!H40')
 sh=rat(shares['amount'].replace(',',''))+' / 1000000'
 add(LEG,'模型!B29','different_capital','closed',m('B29')+' > '+sh+' + (1/20 : Rat)','仅在按年末股本面值一元折算时，原分母与年末股本超出显示精度。')
 add(LEG,'模型!B15','annualized_interval','closed',m('B5')+' * (1+'+m('B15')+'-1/20000)^3 ≤ '+m('E5')+' ∧ '+m('E5')+' < '+m('B5')+' * (1+'+m('B15')+'+1/20000)^3','三年历史复合增速与显示值相容，未验证外推。')
 data=read(OUT/(PUB+'.graph.json'))['cells']
 def cached(key):
    c=data[key];return rat(c['cache'] if c['kind']=='f' else c['raw'])
 for t in ['B40','B43','B48','B50','B52','B54']:
    key='Valuation output!'+t;g=set()
    v=term(normalized(data[key]['ast']),cached,g)
    d=v+' - '+cached(key);eps=rat(max(F('1e-8'),abs(F(str(data[key]['cache'])))*F('1e-9')))
    prop=' ∧ '.join([x+' ≠ 0' for x in sorted(g)]+['-'+eps+' ≤ '+d,d+' ≤ '+eps])
    add(PUB,key,'observed_'+t,'closed',prop,'公开工作簿直接输入缓存的十进制有理数重算。误差界为 1e-8 与缓存绝对值乘 1e-9 的较大者。')
 lock=dict(items=proofs,sources={str(p):sha(p) for p in [OUT/'audit.json',OUT/'all.json',Path('sessions/public.json'),Path('sessions/legacy.json'),Path('proof.py'),Path('excel_ir.py'),Path('review.py'),OUT/'sources.json',Path('public/2025.pdf')]+sorted(OUT.glob('*.graph.json'))})
 p=OUT/'spec.json'
 if p.exists():assert read(p)==lock
 else:save(p,lock);p.chmod(0o400)
 packet=Path('sessions/proofs.txt')
 text='Read these frozen Lean 4 declarations. Provide the proof bodies by family under import Init. Only JSON with string fields identity (choose rfl or decide +kernel), closed (choose decide +kernel or rfl), limits (brief Chinese description of what is not proved). No changes to declarations. Scope is Rat arithmetic, Boolean source availability, no causality, no model validation. sha256 '+sha(p)+'\n'+'\n'.join(i['decl'] for i in proofs)
 if not packet.exists():packet.write_text(text);packet.chmod(0o400)
 assert packet.read_text()==text
 print('locked',len(proofs),sha(p))
def verify():
    lock=read(OUT/'spec.json')
    for p,h in lock['sources'].items():assert sha(Path(p))==h,p
    tactics=response('proofs')
    code=['import Init','namespace Workbook']
    for x in lock['items']:
        tactic=tactics[x['kind']]
        assert tactic in ['rfl','decide +kernel']
        code+=['-- '+x['book']+' '+x['key']+' '+x['desc'],x['decl']+tactic,'#print axioms '+x['name']]
    code+=['end Workbook','']
    Path('Workbook.lean').write_text('\n'.join(code))
    sys.path.insert(0,str(Path.cwd().parents[1]))
    from research_pipeline.ontology_host import remote
    from research_pipeline.verification_helpers import ALLOWED_AXIOMS
    remote(['artifacts/maotai/Workbook.lean','artifacts/maotai/run_lean.py'],'python -m artifacts.maotai.run_lean')
    cfg=Path.home()/'.config/finlean';profile=read(cfg/'config.json')
    ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
    if profile.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
    log=subprocess.check_output([*ssh,profile['alias'],'cd '+profile['project']+' && cat artifacts/maotai/Workbook.log'],text=True,timeout=60)
    Path('Workbook.log').write_text(log)
    assert log.startswith('sha256 '+sha(Path('Workbook.lean'))) and log.endswith('exit 0\n')
    checks=re.findall(r"'Workbook\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",log)
    assert [n for n,v in checks]==[i['name'] for i in lock['items']] and all(not v or set(v.split(', '))<=ALLOWED_AXIOMS for n,v in checks),len(checks)
    save('verified.json',dict(host='Claude Code',spec=sha(OUT/'spec.json'),proofs=sha(Path('sessions/proofs.json')),lean=sha(Path('Workbook.lean')),log=sha(Path('Workbook.log')),names=[n for n,v in checks]))
    print(len(checks),'checked by Lean')
