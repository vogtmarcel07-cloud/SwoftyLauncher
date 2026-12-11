import sys,re
pack,dec=sys.argv[1],sys.argv[2]
txt=open('rpacks/'+pack+'.txt',encoding='utf8',errors='replace').read()
ents=re.split(r'^={20,}\s*$',txt,flags=re.M)
info={}
order=[]
for e in ents:
    ls=e.strip('\n').split('\n')
    if not ls or not ls[0].startswith('ADDR'): continue
    m=re.match(r'ADDR (0x[0-9a-f]+)\s+NAME (\S+)',ls[0]); a,n=m.groups()
    bound='[BOUND NAME' in ls[0]
    refs=ls[1] if len(ls)>1 else ''
    xs=re.findall(r'0x1[0-9a-f]{8}',refs)
    seen=[]
    for x in xs:
        if x not in seen: seen.append(x)
    info[a]=(n,bound,seen[:3]); order.append(a)
MAC={}
import os
if os.path.exists('macros.txt'):
    for l in open('macros.txt',encoding='utf8'):
        l=l.rstrip(chr(10))
        if '=' in l:
            k,v=l.split('=',1); MAC[k]=v
D={}
for l in open(dec,encoding='utf8'):
    l=l.rstrip('\n')
    if not l.strip(): continue
    p=l.split('|',3)
    D[p[0].strip()]=p
out=[];miss=[];cnt={'RAISE':0,'RENAME':0,'KEEP':0}
for a in order:
    n,b,xs=info[a]
    if a not in D: miss.append(a); continue
    _,v,nm,note=D[a]
    v=v.strip();nm=nm.strip() or n
    if v!='RENAME': nm=n
    if b and v=='RENAME': print('BOUND rename!',a)
    if nm==n and v=='RENAME': print('same name',a)
    if len(nm)>64: print('long',a)
    for k in sorted(MAC,key=len,reverse=True): note=note.replace(k,MAC[k])
    note=note.strip().replace('\t',' ')[:600]
    cnt[v]+=1
    out.append('\t'.join([a,v,nm,','.join(xs) if xs else 'none',note]))
extra=[a for a in D if a not in info]
if miss or extra: print('MISSING',miss,'EXTRA',extra)
open('rresults/'+pack+'.tsv','w',encoding='utf8',newline='\n').write('\n'.join(out)+'\n')
print(pack,cnt,len(order))
