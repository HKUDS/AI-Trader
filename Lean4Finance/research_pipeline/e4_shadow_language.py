"""Finite Lean surface grammar. No module commands, environment metaprogramming or foreign code."""
from fractions import Fraction as F
from dataclasses import dataclass
import re

IDENT=r'[A-Za-z][A-Za-z0-9_]{0,75}'
RESERVED=set('def axiom theorem example sorry admit by have exact unsafe partial import where deriving macro elab syntax abbrev set_option match termination_by letting let IO True False Prop Rat Bool Nat Int Std Lean decide classical max min abs private opaque noncomputable mutual open scoped variable section end namespace forall fun do if then else in init'.split())
STRUCT={'0','1','100','1000','10000'}
OPS={'<','≤','>','≥','=','≠'}
class Invalid(ValueError):
    def __init__(self,msg,kind='type_error'):
        self.kind=kind
        super().__init__(msg)
def need(ok,msg,kind='type_error'):
    if not ok:raise Invalid(msg,kind)
def ident(s):
    need(isinstance(s,str) and re.fullmatch(IDENT,s) and s not in RESERVED,'非法标识符 '+str(s)[:52])
    return s
def keys(x,must,may=()):
    need(isinstance(x,dict) and set(must)<=x.keys()<=set(must)|set(may),'需要字段 '+','.join(must)+'。禁止额外字段')
def text(s):
    need(isinstance(s,str) and s.strip() and len(s)<=4000,'缺少文字或超出长度')
    return s
@dataclass
class Expr:
    lean:str
    unit:str
    val:F
    ids:set
    used:set

def atomic(name,unit,val):return Expr(name,unit,F(val),{name},set())
def common(a,b):
    if a=='scalar':return b
    if b=='scalar':return a
    need(a==b,'不同单位不能直接相加或比较 '+a+' / '+b)
    return a
def unit(op,a,b):
    # This is a separate CONDITIONAL scenario of equal display scales. Not usable for raw share counts.
    if op=='/' and (a,b)==('USDm','shares'):return 'USD/share'
    if op in ('+','-','min','max'):return common(a,b)
    if op=='/' and a==b:return 'scalar'
    if b=='scalar':return a
    if op=='*' and a=='scalar':return b
    if op=='*' and 'multiple' in (a,b):return b if a=='multiple' else a
    if op=='/' and b=='multiple':return a
    if op=='*' and 'pct' in (a,b):return b if a=='pct' else a
    return '('+a+op+b+')'

class Grammar:
    def __init__(self):
        self.defs={};self.budget=5000
    def define(self,s):
        m=re.fullmatch(r'def\s+('+IDENT+r')\s*((?:\([A-Za-z0-9_ \t]+:\s*ℚ\s*\)\s*)+):\s*ℚ\s*:=\s*(.+)',text(s).strip())
        need(m and '\n' not in s and len(s)<1200,'定义只接受单行 def 函数名 (参数 : ℚ) : ℚ := 算式')
        fn=ident(m[1]);args=[ident(x) for part in re.findall(r'\(([^:]+):',m[2]) for x in part.split()]
        need(1<=len(args)<=16 and len(set(args))==len(args) and not (set(args)&set(self.defs)) and fn not in self.defs and fn not in args,'函数或形参重名')
        env={k:atomic(k,'scalar',1) for k in args}
        e=self.expr(m[3],env,False,symbolic=True)
        need(e.ids==set(args),'函数形参未使用 '+fn)
        self.defs[fn]=(args,m[3])
        return 'def '+fn+' '+' '.join('('+a+' : ℚ)' for a in args)+' : ℚ := '+e.lean
    def expr(self,source,env,prop=True,symbolic=False,params=()):
        tokens=re.findall(IDENT+r'|\d+|<=|>=|!=|\S',text(source))
        need(len(tokens)<=180,'表达式过长')
        tokens=[{'<=':'≤','>=':'≥','!=':'≠'}.get(t,t) for t in tokens]+['']
        j=0
        def take():
            nonlocal j
            self.budget-=1
            need(self.budget>0 and j<len(tokens)-1,'表达式不完整或复杂度超限')
            t=tokens[j];j+=1;return t
        def atom():
            t=take()
            if t=='(':
                x=expr(0);need(take()==')','括号未闭合');return x
            if t=='-':
                x=atom();return Expr('(-'+x.lean+')',x.unit,-x.val,x.ids,x.used)
            if t in STRUCT:return Expr('('+t+' : ℚ)','scalar',F(t),set(),set())
            if t in env:
                x=env[t];return Expr(t,x.unit,x.val,x.ids,x.used)
            if t=='abs':
                x=atom();return Expr('(abs '+x.lean+')',x.unit,abs(x.val),x.ids,x.used)
            if t in ('min','max'):
                a,b=atom(),atom()
                return Expr('('+t+' '+a.lean+' '+b.lean+')',unit(t,a.unit,b.unit),(min if t=='min' else max)(a.val,b.val),a.ids|b.ids,a.used|b.used)
            need(t in self.defs,'未登记的函数、标识或常数 '+t[:70])
            args,body=self.defs[t];actual=[atom() for _ in args]
            x=self.expr(body,dict(zip(args,actual)),False,symbolic,params)
            return Expr('('+t+' '+' '.join(y.lean for y in actual)+')',x.unit,x.val,x.ids,x.used|{t})
        def expr(low):
            a=atom()
            while (rank:={'+':1,'-':1,'*':2,'/':2}.get(tokens[j],-1))>=low:
                op=take();b=expr(rank+1)
                if op=='/' and not symbolic:
                    need(b.val!=0 and not set(params)&b.ids,'分母为零或依赖未约束的自由参数')
                val=F(1) if symbolic else {'+':lambda:a.val+b.val,'-':lambda:a.val-b.val,'*':lambda:a.val*b.val,'/':lambda:a.val/b.val}[op]()
                need(val.numerator.bit_length()+val.denominator.bit_length()<4096,'有理数超限')
                u=unit(op,a.unit,b.unit)
                if op=='*' and a.unit=='USDbn' and not b.ids and b.val==1000:u='USDm'
                if op=='*' and b.unit=='USDbn' and not a.ids and a.val==1000:u='USDm'
                if op=='/' and a.unit=='pct' and not b.ids and b.val==100:u='scalar'
                a=Expr('('+a.lean+' '+op+' '+b.lean+')',u,val,a.ids|b.ids,a.used|b.used)
            return a
        a=expr(0)
        if prop:
            cmp=take();need(cmp in OPS,'预期单个比较符');b=expr(0)
            need(a.lean!=b.lean,'恒等式两端完全相同')
            common(a.unit,b.unit)
            ok={'=':a.val==b.val,'≠':a.val!=b.val,'>':a.val>b.val,'<':a.val<b.val,'≤':a.val<=b.val,'≥':a.val>=b.val}[cmp]
            a=Expr('('+a.lean+' '+cmp+' '+b.lean+')','Prop',ok,a.ids|b.ids,a.used|b.used)
        need(not tokens[j],'未消费的符号 '+tokens[j][:45])
        return a

def proof_body(raw,symbols):
    """Reconstruct each tactic from a closed vocabulary. Do not execute arbitrary snippets."""
    raw=text(raw).strip()
    if raw.startswith('by ' ) or raw.startswith('by\n'):raw=raw[3:]
    lines=[]
    allowed=set(symbols)
    for ln in raw.splitlines():
        ln=ln.strip()
        if not ln:continue
        if ln in ('rfl','simp','simp_all','decide','decide +kernel','grind','assumption','contradiction','trivial','constructor','omega','apply False.elim'):
            lines.append(ln);continue
        m=re.fullmatch(r'(intro|unfold|exact|apply) +(.+)',ln)
        if m:
            words=[ident(x) for x in m[2].split()]
            if m[1]=='intro':allowed.update(words)
            need(all(w in allowed for w in words),'证明中出现未授权名称')
            lines.append(m[1]+' '+' '.join(words));continue
        m=re.fullmatch(r'(simp(?: only)?|simp_all|rw|grind) *\[(.+)\]',ln)
        if m:
            names=[ident(x.strip()) for x in m[2].split(',')]
            need(all(n in allowed for n in names),'只能展开本规格内名称')
            lines.append(m[1]+' ['+', '.join(names)+']');continue
        raise Invalid('受限策略不支持 '+ln[:110],'proof_rejected')
    need(0<len(lines)<=40,'证明为空或过长')
    return '\n  '.join(lines)
