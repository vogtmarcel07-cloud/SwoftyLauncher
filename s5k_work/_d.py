import sys,re,difflib
def get(f,addr):
    t=open(f,encoding='utf8',errors='replace').read().split('='*100+'\n')
    for b in t:
        if b.startswith('ADDR '+addr):
            L=b.split('\n')
            return L[0],L[1],[l for l in L[3:]]
def norm(l):
    l=re.sub(r'code_r0x[0-9a-f]+','LBL',l); l=re.sub(r'_144[0-9a-f]{5}','_X',l);l=re.sub(r'144[0-9a-f]{5}','X',l)
    return l
f=sys.argv[1];base=sys.argv[2]
_,_,B=get(f,base);B=[norm(x) for x in B]
for a in sys.argv[3:]:
    ff=f
    if ':' in a: ff,a=a.split(':')
    h,r,L=get(ff,a);L=[norm(x) for x in L]
    d=[x for x in difflib.unified_diff(B,L,lineterm='',n=0) if not x.startswith(('---','+++','@@'))]
    print('==',a,len(d));print('\n'.join(d[:40]));print(r[:400])
