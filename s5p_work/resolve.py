import sys
p='re/db/functions.tsv'
t=open(p,encoding='utf8',newline='').read().split('\n')
out=[];i=0;n=0
while i<len(t):
    if t[i].startswith('<<<<<<<'):
        j=next(k for k in range(i,len(t)) if t[k]=='=======')
        e=next(k for k in range(j,len(t)) if t[k].startswith('>>>>>>>'))
        A=t[i+1:j];B=t[j+1:e]; d={}
        for l in A+B:
            a=l.split('\t')[0]
            if a not in d or l.split('\t')[3]=='L2': d[a]=l
        out+=[d[a] for a in dict.fromkeys(l.split('\t')[0] for l in A+B)]
        i=e+1;n+=1
    else: out.append(t[i]); i+=1
open(p,'w',encoding='utf8',newline='').write('\n'.join(out))
print('resolved',n)
