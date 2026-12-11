import subprocess,re,sys,json,os,glob,collections
W='E:/F1LAB_C/SL_pr_l2-s3rc2_work/'
rows={}
for f in sorted(glob.glob(W+'vres/*.tsv')):
    for l in open(f,encoding='utf8'):
        p=l.rstrip('\n').split('\t')
        if len(p)>=3 and re.match(r'0x14[0-9a-f]+$',p[0]) and p[1] in('agree','partial','disagree'): rows[p[0]]=p
gx=collections.defaultdict(list)
for l in open(W+'xrefs.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[2]!='none': gx['0x'+c[0].lstrip('0')].append('0x'+c[1].lstrip('0'))
done=set(json.load(open(W+'applied.json'))) if os.path.exists(W+'applied.json') else set()
fails=[];t=0
for a,p in rows.items():
    if a in done: continue
    reason=p[2].replace('\t',' ').strip()
    xs=gx.get(a,[a])[:3]
    ev=f'decomp:re/decomp/{a[2:]}.c;xref:'+','.join(xs)
    note=('blind re-check of the S3b/S3d L2 rows, freshly decompiled: '+reason)[:290]
    r=subprocess.run(['python','re/tools/kb.py','--agent','engine-re-blind','verify','func',a,p[1],ev,note],capture_output=True,text=True,encoding='utf8')
    out=r.stdout+r.stderr
    if r.returncode!=0: fails.append((a,out[-300:])); continue
    done.add(a)
    if len(done)%25==0: json.dump(sorted(done),open(W+'applied.json','w')); print(len(done),flush=True)
json.dump(sorted(done),open(W+'applied.json','w'))
print('DONE',len(done),len(fails))
for f in fails[:20]: print(f)
