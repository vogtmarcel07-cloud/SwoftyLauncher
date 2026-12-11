import subprocess,json,glob,os
W='E:/F1LAB_C/SL_pr_l2-s5n_work'
old=subprocess.run(['git','show','1afcdfb69:re/db/functions.tsv'],capture_output=True,encoding='utf8').stdout.split('\n')[1:]
old=[l.split('\t') for l in old if l]
ft=sorted([c for c in old if c[4]=='core' and c[3]=='L1'],key=lambda c:int(c[0],16))
print('pinned ui L1',len(ft))
ch=ft[12545:13510]; print(len(ch),ch[0][0],ch[-1][0])
lo,hi=int(ch[0][0],16),int(ch[-1][0],16)
cur={}
for l in open('re/db/functions.tsv',encoding='utf8').read().split('\n')[1:]:
    c=l.split('\t')
    if len(c)>=8: cur[c[0]]=c
rows=[]; skipped=0
for c in ch:
    n=cur.get(c[0])
    if n and n[3]=='L1' and n[4]=='core': rows.append(n)
    else: skipped+=1
print('still L1 on main',len(rows),'skipped',skipped)
rec=[]
for f in glob.glob('re/bindings/*/*.json'):
    d=json.load(open(f,encoding='utf8'))
    r=d.get('row',{})
    if d.get('table')=='functions' and r.get('subsystem')=='core' and r.get('level')=='L1' and lo<=int(r['addr'],16)<=hi:
        rec.append([r['addr'],r.get('name',d['name']),'-','L1','core',r.get('proto','-'),r.get('evidence','-'),r.get('notes','-')])
print('record rows',len(rec))
allr=rows+rec; allr.sort(key=lambda c:int(c[0],16))
open(W+'/chunk.tsv','w',encoding='utf8',newline='\n').write('\n'.join('\t'.join(x.replace('\n',' ').replace('\t',' ') if i!=0 else x for i,x in enumerate(c)) for c in allr)+'\n')
open(W+'/chunk_addrs.txt','w').write('\n'.join(c[0] for c in allr)+'\n')
open(W+'/rec_addrs.txt','w').write('\n'.join(c[0] for c in rec)+'\n')
print(len(allr))
