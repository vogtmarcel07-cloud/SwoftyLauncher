import sys,re,difflib
def get(f,addr):
    t=open(f,encoding='utf8',errors='replace').read().split('='*100+'\n')
    for b in t:
        if b.startswith('ADDR '+addr):
            L=b.split('\n'); return L
def norm(l):
    l=re.sub(r'code_r0x[0-9a-f]+','LBL',l); l=re.sub(r'(_|)144[0-9a-f]{5}','X',l); l=re.sub(r'1449[0-9a-f]{5}|1459[0-9a-f]{5}|_A0[0-9a-f]{4}|_9f[0-9a-f]{4}','Y',l)
    l=re.sub(r'\b(Live|Ne|Vm)_\w+','N',l); l=re.sub(r'FUN_\w+','N',l);l=re.sub(r'UNK_\w+','U',l);l=re.sub(r'DAT_\w+','D',l)
    return l
def body(L): return [norm(x) for x in L[3:] if x.strip()]
pairs=[a.split(':') for a in sys.argv[1:]]
base=body(get(*pairs[0]))
for ff,a in pairs[1:]:
    L=get(ff,a); B=body(L)
    d=[x for x in difflib.unified_diff(base,B,lineterm='',n=0) if not x.startswith(('---','+++','@@'))]
    print('==',a,len(d)); print('\n'.join(d[:30]))
