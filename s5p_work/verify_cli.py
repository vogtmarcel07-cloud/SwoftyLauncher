import sys,glob,subprocess,json,collections
W='E:/F1LAB_C/SL_pr_l2-s5p_work'
KB=['python','re/tools/kb.py','--agent','engine-re-blind']
v={}
for f in glob.glob(W+'/vresults/*.tsv'):
    for l in open(f,encoding='utf8'):
        c=l.rstrip('\n').split('\t')
        if len(c)>=3: v[c[0]]=c
l2=set()
for l in open('E:/F1LAB_C/SL_pr_l2-s5pb/re/db/functions.tsv',encoding='utf8'):
    c=l.split('\t')
    if len(c)>4 and c[3]=='L2': l2.add(c[0])
import os
for f in glob.glob('E:/F1LAB_C/SL_pr_l2-s5pb/re/bindings/*/*.json'): pass
gx=collections.defaultdict(list)
for l in open(W+'/xrefs.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[2]!='none': gx['0x'+c[0].lstrip('0')].append('0x'+c[1].lstrip('0'))
k,NN=int(sys.argv[1]),int(sys.argv[2]); done=set(open(W+'/verified.txt').read().split()) if os.path.exists(W+'/verified.txt') else set()
cnt=collections.Counter(); fails=[]
for i,(a,c) in enumerate(sorted(v.items())):
    if i%NN!=k or a in done or c[1]=='disagree': continue
    xs=gx.get(a,[a])[:3]
    ev=f'decomp:re/decomp/{a[2:]}.c;xref:'+','.join(xs)
    note=('blind re-read of the body: '+c[2].replace('\t',' '))[:280]
    r=subprocess.run(KB+['verify','func',a,c[1],ev,note],capture_output=True,text=True,encoding='utf8')
    if r.returncode==0: cnt[c[1]]+=1; open(W+'/verified.txt','a').write(a+'\n')
    else: fails.append((a,(r.stdout+r.stderr)[-250:]))
print(cnt,len(fails))
for f in fails[:20]: print(f)
