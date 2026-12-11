import glob,collections,re
W='E:/F1LAB_C/SL_pr_l2-s5e_work/'
exec(open(W+'apply_cli.py',encoding='utf8').read().split('def short')[1].join(['def short','']).split('cnt=collections')[0]) if False else None
def short(n,a):
    SUBS=[('ViewModel','VM'),('ScalarDeleting','SDel'),('Container','Cont'),('Customisation','Cust'),('Deleting','Del'),('Subscribe','Sub'),('Initialise','Init'),('Release','Rel'),('Register','Reg'),('Settings','Set'),('Thunk','Thk'),('Adjust','Adj')]
    for o,nw in SUBS:
        if len(n)>64: n=n.replace(o,nw)
    if len(n)>64: n=n[:55]+'_'+a[-8:]
    return n
res={};bad=0
for f in sorted(glob.glob(W+'rresults/*.tsv')):
    for l in open(f,encoding='utf8'):
        c=l.rstrip('\n').split('\t')
        if len(c)>=5: res[c[0]]=c
        elif l.strip(): bad+=1
chunk=[l.split('\t')[0] for l in open(W+'chunk.tsv',encoding='utf8') if l.strip()]
big=set(open(W+'toobig.txt').read().split())
miss=[a for a in chunk if a not in res and a not in big]
print('res',len(res),'bad',bad,'missing',miss[:10],len(miss),'extra',[a for a in res if a not in set(chunk)][:5])
print(collections.Counter(c[1] for c in res.values()))
ov={}
for l in open(W+'overlay.tsv'):
    a,n=l.rstrip('\n').split('\t'); ov[a]=n
REC=set(open(W+'rec_addrs.txt').read().split())
rais=[]
for a,c in res.items():
    if c[1]=='KEEP': continue
    if a in REC and c[1]=='RENAME': print('rec rename',a); continue
    rais.append(a)
    if c[1]=='RENAME': ov[a]=short(c[2],a)
open(W+'overlay.tsv','w',encoding='utf8',newline='\n').write(''.join(f'{a}\t{n}\n' for a,n in ov.items()))
open(W+'raised.txt','w').write('\n'.join(rais)+'\n')
print(len(rais))
