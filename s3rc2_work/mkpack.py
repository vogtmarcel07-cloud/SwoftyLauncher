import re,sys,os,collections
R='E:/F1LAB_C/SL_pr_l2-s3rc2/re'
W='E:/F1LAB_C/SL_pr_l2-s3rc2_work'
CACHE=W+'/nonexistent'
BUDGET=100000; HARD=400000
names={}
for l in open(W+'/names.tsv',encoding='utf8').read().split(chr(10)):
    c=l.split(chr(9))
    if len(c)>=3: names[int(c[1],16)]=c[2]
for _l in open(W+'/overlay.tsv'):
    _a,_n=_l.rstrip(chr(10)).split(chr(9))
    names[int(_a,16)]=_n
rows=[l.split('\t') for l in open(f'{W}/chunk.tsv',encoding='utf8').read().split('\n') if l]
refs=collections.defaultdict(list)
for l in open(W+'/xrefs.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[2]!='none':
        k=c[0].replace('0x','').lstrip('0')
        refs[k].append(f'{c[2]} 0x{c[1].lstrip("0")}'+(f' in 0x{c[3].lstrip("0")} {names.get(int(c[3],16),"?")}' if c[3]!='-' else ''))
def ann(t):
    t=re.sub(r'\bFUN_([0-9a-f]{9})\b',lambda m:names.get(int(m.group(1),16),m.group(0)),t)
    t=re.sub(r'\b(?:DAT|PTR_DAT|UNK|PTR_FUN|PTR_LAB|PTR_PTR)_([0-9a-f]{9})\b',lambda m:names.get(int(m.group(1),16),m.group(0)),t)
    return t
def body(a):
    for d in (W+'/decomp',CACHE):
        p=f'{d}/{a[2:]}.c'
        if os.path.exists(p): return open(p,encoding='utf8',errors='replace').read()
    return None
REC=set(open(W+'/rec_addrs.txt').read().split())
blind=len(sys.argv)>1 and sys.argv[1]=='blind'
only=set(open(sys.argv[2]).read().split()) if len(sys.argv)>2 else None
sel=[r for r in rows if only is None or r[0] in only]
outd=W+('/vpacks' if blind else '/rpacks'); os.makedirs(outd,exist_ok=True)
packs=[];cur=[];sz=0;toobig=[];nodec=[];noref=0
for r in sel:
    a=r[0];t=body(a)
    ent=['='*100]
    ent.append(f'ADDR {a}  CLAIMED NAME {r[1]}  CLAIMED LEVEL L2' if blind else f'ADDR {a}  NAME {r[1]}'+('  [BOUND NAME: part of a binding record, never rename - answer RAISE or KEEP only]' if a in REC else '')+f'  EVIDENCE {r[6]}  NOTES {r[7][:300]}')
    rf=refs.get(a[2:].lstrip('0'),[])
    if not rf: noref+=1
    ent.append('REFS: '+(' | '.join(rf[:12]) or 'none found'))
    if t is None: nodec.append(a); continue
    t=ann(t)
    if len(t)>HARD: toobig.append(a); continue
    ent.append(t); s='\n'.join(ent)
    if cur and sz+len(s)>BUDGET: packs.append(cur);cur=[];sz=0
    cur.append(s); sz+=len(s)
    if len(s)>BUDGET//2: packs.append(cur);cur=[];sz=0
if cur: packs.append(cur)
for i,p in enumerate(packs): open(f'{outd}/b{i:03d}.txt','w',encoding='utf8',newline='\n').write('\n'.join(p))
open(W+('/vtoobig.txt' if blind else '/toobig.txt'),'w').write('\n'.join(toobig+nodec))
print(len(packs),'packs',len(sel),'rows; too big',len(toobig),'nodecomp',len(nodec),'noref',noref)
