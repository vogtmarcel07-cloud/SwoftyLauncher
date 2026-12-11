import re,sys,os,collections
W='E:/F1LAB_C/SL_pr_l1-p5b_work'
BUDGET=100000; HARD=60000
names={}
for l in open(W+'/names.tsv',encoding='utf8').read().split('\n'):
    c=l.split('\t')
    if len(c)>=3: names[int(c[1],16)]=c[2]
sizes={l.split('\t')[0]:int(l.split('\t')[1]) for l in open(W+'/chunk_sizes.tsv') if l.strip()}
refs=collections.defaultdict(list)
for l in open(W+'/xrefs.tsv'):
    c=l.rstrip('\n').split('\t')
    if len(c)>=4 and c[2]!='none':
        k=c[0]
        refs[k].append(f'{c[2]} 0x{c[1].lstrip("0")}'+(f' in 0x{c[3].lstrip("0")} {names.get(int(c[3],16),"unnamed")}' if c[3]!='-' else ''))
def ann(t):
    t=re.sub(r'\bFUN_([0-9a-f]{9})\b',lambda m:names.get(int(m.group(1),16),m.group(0)),t)
    t=re.sub(r'\b(?:DAT|PTR_DAT|UNK|PTR_FUN|PTR_LAB|PTR_PTR)_([0-9a-f]{9})\b',lambda m:names.get(int(m.group(1),16),m.group(0)),t)
    return t
blind=len(sys.argv)>1 and sys.argv[1]=='blind'
rows=[l.split('\t') for l in open(sys.argv[2] if blind else W+'/chunk_xtls.tsv').read().split('\n') if l]
outd=W+('/vpacks' if blind else '/rpacks'); os.makedirs(outd,exist_ok=True)
packs=[];cur=[];sz=0;toobig=[];nodec=[]
for r in rows:
    a=r[0]
    p=f'{W}/decomp/{a[2:]}.c'
    if not os.path.exists(p): nodec.append(a); continue
    t=ann(open(p,encoding='utf8',errors='replace').read())
    if len(t)>HARD: toobig.append(a); continue
    ent=['='*100, f'ADDR {a}  CODE SIZE {sizes.get(a,"?")} bytes'+(f'  CLAIMED: subsystem {r[1]} name {r[2]}  proto {r[3]}' if blind else '')]
    ent.append('REFS: '+(' | '.join(refs.get(a,[])[:12]) or 'none found'))
    ent.append(t); s='\n'.join(ent)
    if cur and sz+len(s)>BUDGET: packs.append(cur);cur=[];sz=0
    cur.append(s); sz+=len(s)
if cur: packs.append(cur)
for i,p in enumerate(packs): open(f'{outd}/b{i:03d}.txt','w',encoding='utf8',newline='\n').write('\n'.join(p))
open(W+('/vtoobig.txt' if blind else '/toobig.txt'),'w').write('\n'.join(toobig+nodec))
print(len(packs),'packs',len(rows),'rows; too big',len(toobig),'nodecomp',len(nodec))
