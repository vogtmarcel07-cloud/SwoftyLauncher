import subprocess,json,glob,os,collections
W='E:/F1LAB_C/SL_pr_l2-r1_work'
SKIP={'core','live','protection'}
old=subprocess.run(['git','show','0cb8051af:re/db/functions.tsv'],capture_output=True,encoding='utf8').stdout.split('\n')[1:]
old=[l.split('\t') for l in old if l]
ft=sorted([c for c in old if c[4] not in SKIP and c[3]=='L1'],key=lambda c:int(c[0],16))
print('pinned L1',len(ft),collections.Counter(c[4] for c in ft))
cur={}
for l in open('re/db/functions.tsv',encoding='utf8').read().split('\n')[1:]:
    c=l.split('\t')
    if len(c)>=8: cur[c[0]]=c
rows=[];skipped=0;fun=[]
for c in ft:
    n=cur.get(c[0])
    if n and n[3]=='L1' and n[4] not in SKIP:
        if 'EhFunclet' in n[1]: fun.append(n[0]); continue
        rows.append(n)
    else: skipped+=1
print('still L1',len(rows),'skipped',skipped,'funclets',len(fun))
rec=[]; names={}
for f in glob.glob('re/bindings/*/*.json'):
    d=json.load(open(f,encoding='utf8')); r=d.get('row',{})
    if d.get('table')=='functions':
        names[r['addr']]=d['name']
        if r.get('subsystem') not in SKIP and r.get('level')=='L1' and 'EhFunclet' not in d['name']:
            rec.append([r['addr'],d['name'],'-','L1',r['subsystem'],r.get('proto','-'),r.get('evidence','-'),r.get('notes','-')])
print('record rows',len(rec),collections.Counter(c[4] for c in rec))
allr=rows+rec; allr.sort(key=lambda c:int(c[0],16))
cl=lambda x:x.replace('\n',' ').replace('\t',' ')
open(W+'/chunk.tsv','w',encoding='utf8',newline='\n').write('\n'.join('\t'.join(cl(x) if i else x for i,x in enumerate(c)) for c in allr)+'\n')
open(W+'/chunk_addrs.txt','w').write('\n'.join(c[0] for c in allr)+'\n')
open(W+'/rec_addrs.txt','w').write('\n'.join(c[0] for c in rec)+'\n')
open(W+'/miss_addrs.txt','w').write('\n'.join(c[0] for c in allr)+'\n')
open(W+'/funclets.txt','w').write('\n'.join(fun)+'\n')
# names
out=[];ov=[]
for a,c in cur.items(): out.append(f'f\t{a[2:]}\t{c[1]}')
for a,n in names.items(): out.append(f'f\t{a[2:]}\t{n}')
gs=set()
for l in open('re/db/globals.tsv',encoding='utf8').read().split('\n')[1:]:
    c=l.split('\t')
    if len(c)>1 and c[0] not in gs: gs.add(c[0]); out.append(f'g\t{c[0][2:]}\t{c[1]}')
for f in glob.glob('re/bindings/*/*.json'):
    d=json.load(open(f,encoding='utf8'))
    if d.get('table')=='globals' and d['row']['addr'] not in gs: gs.add(d['row']['addr']); out.append(f"g\t{d['row']['addr'][2:]}\t{d['name']}")
open(W+'/names.tsv','w',encoding='utf8',newline='\n').write('\n'.join(out)+'\n')
open(W+'/overlay.tsv','w',encoding='utf8',newline='\n').write('')
print('names',len(out),len(allr))
