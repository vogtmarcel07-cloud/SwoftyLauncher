import glob
W='E:/F1LAB_C/SL_pr_l2-s5p_work'
order=[]
for f in sorted(glob.glob(W+'/rresults/*.tsv')):
    for l in open(f,encoding='utf8',errors='replace'):
        c=l.split('\t')
        if len(c)>=5: order.append((c[0],c[1]))
idx={a:i for i,(a,d) in enumerate(order)}
def l2(t):
    s=set()
    for l in open(t+'/re/db/functions.tsv',encoding='utf8',errors='replace'):
        c=l.split('\t')
        if len(c)>3 and c[3]=='L2': s.add(c[0])
    return s
base=l2('E:/F1LAB_C/SL_pr_l2-s5p')
import sys
for t,lo,hi in (('SL_pr_l2-s5p',0,330),('SL_pr_l2-s5pb',330,650),('SL_pr_l2-s5pc',650,973)):
    s=l2('E:/F1LAB_C/'+t)
    mine=[a for a in s if a in idx and lo<=idx[a]<hi]
    out=[a for a in s if a in idx and not lo<=idx[a]<hi]
    need=sum(1 for i,(a,d) in enumerate(order) if lo<=i<hi and d!='KEEP')
    print(t,'in-range done',len(mine),'of',need,'out-of-range',len(out))
