import re,sys,os,collections
W='E:/F1LAB_C/SL_pr_l1-p5a_work'
BUDGET=90000; HARD=int(os.environ.get('HARD','30000'))
names={}
for l in open(W+'/names.tsv',encoding='utf8').read().split('\n'):
    c=l.split('\t')
    if len(c)>=3: names[int(c[1],16)]=c[2]
sizes={}
for l in open(W+'/chunk_sizes.tsv'):
    a,s=l.split(); sizes[a]=int(s)
refs=collections.defaultdict(list)
for l in open(W+'/xrefs.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[2]!='none':
        k='0x'+c[0].replace('0x','').lstrip('0')
        refs[k].append(f'{c[2]} 0x{c[1].lstrip("0")}'+(f' in 0x{c[3].lstrip("0")} {names.get(int(c[3],16),"?")}' if c[3]!='-' else ''))
def ann(t):
    t=re.sub(r'\bFUN_([0-9a-f]{9})\b',lambda m:names.get(int(m.group(1),16),m.group(0)),t)
    t=re.sub(r'\b(?:DAT|PTR_DAT|UNK|PTR_FUN|PTR_LAB|PTR_PTR)_([0-9a-f]{9})\b',lambda m:names.get(int(m.group(1),16),m.group(0)),t)
    return t
DECL=re.compile(r'\s*(undefined\d*|uint|int|longlong|ulonglong|code|byte|char|float|double|ushort|short|bool)\b[^=;(]*;\s*$')
STR=re.compile(r'"((?:[^"\\\n]|\\.){3,200})"')
CAL=re.compile(r'\b([A-Z][A-Za-z0-9]*_[A-Za-z0-9_]+)\(')
CON=re.compile(r'\b0x[0-9a-fA-F]{5,16}\b')
import json
claim={c[0]:(c[2],c[3]) for c in json.load(open(W+'/proposals.json'))}
only=set(claim)
outd=W+'/vpacks'; os.makedirs(outd,exist_ok=True)
packs=[];cur=[];sz=0;nodec=[];digest=[];noref=0
def flush():
    global cur,sz
    if cur: packs.append(cur)
    cur=[];sz=0
for a in open(W+'/chunk_addrs.txt').read().split():
    if only and a not in only: continue
    p=f'{W}/decomp/{a[2:]}.c'
    if not os.path.exists(p): nodec.append(a); continue
    t=ann(open(p,encoding='utf8',errors='replace').read())
    rf=refs.get(a,[])
    if not rf: noref+=1
    ent=['='*100,f'ADDR {a}  CLAIMED NAME {claim[a][1]}  CLAIMED SUBSYSTEM {claim[a][0]}  CODE BYTES {sizes.get(a)}','REFS: '+(' | '.join(rf[:12]) or 'none found')]
    if len(t)>HARD:
        lines=[l for l in t.split('\n') if not DECL.match(l)]
        strs=[];seen=set()
        for m in STR.finditer(t):
            if m.group(1) not in seen: seen.add(m.group(1)); strs.append(m.group(1))
        callees=collections.Counter(CAL.findall(t))
        consts=[]
        for m in CON.finditer(t):
            if m.group(0) not in consts: consts.append(m.group(0))
        ent.append(f'*** DIGEST (body is {len(t)} chars / {t.count(chr(10))} lines, too long to show): name only if strings/callees/head give a clear role, else SKIP ***')
        ent.append('--- HEAD (first 120 non-declaration lines) ---'); ent.append('\n'.join(lines[:120]))
        ent.append('--- STRING LITERALS (%d unique, first 100) ---'%len(strs)); ent.append('\n'.join(strs[:100]))
        ent.append('--- KB-NAMED CALLEES (name xcount) ---'); ent.append(', '.join(f'{k} x{v}' for k,v in callees.most_common(80)))
        ent.append('--- CONSTANTS (first 60) ---'); ent.append(' '.join(consts[:60]))
        digest.append(a)
    else:
        ent.append(t)
    s='\n'.join(ent)
    if cur and sz+len(s)>BUDGET: flush()
    cur.append(s); sz+=len(s)
flush()
for i,p in enumerate(packs): open(f'{outd}/b{i:03d}.txt','w',encoding='utf8',newline='\n').write('\n'.join(p))
open(W+'/vdigest.txt','w').write('\n'.join(digest))
print(len(digest),'digests;',len(packs),'packs; nodecomp',len(nodec),'noref',noref)
