import re,sys
def build(pack, dec):
    txt=open(f'E:/F1LAB_C/SL_pr_l2-s5p_work/rpacks/{pack}.txt',encoding='utf-8',errors='replace').read()
    ents={}
    order=[]
    for blk in txt.split('='*100):
        m=re.match(r'\s*ADDR (0x[0-9a-f]+)\s+NAME (\S+)',blk)
        if not m: continue
        a,n=m.group(1),m.group(2)
        r=re.search(r'^REFS: (.*)$',blk,re.M)
        refs=re.findall(r'0x14[0-9a-f]{7}',r.group(1)) if r else []
        refs=[x for x in refs if x!=a][:4]
        ents[a]=(n,refs); order.append(a)
    out=[]
    for a in order:
        if a not in dec: print('MISSING',a); continue
        v,name,note=dec[a]
        n0,refs=ents[a]
        if name is None: name=n0
        note=note.replace('\t',' ').replace('\n',' ')
        out.append('\t'.join([a,v,name,','.join(refs) if refs else 'none',note]))
    for a in dec:
        if a not in ents: print('EXTRA',a)
    open(f'E:/F1LAB_C/SL_pr_l2-s5p_work/rresults/{pack}.tsv','w',encoding='utf-8',newline='\n').write('\n'.join(out)+'\n')
    from collections import Counter
    print(pack,Counter(x.split('\t')[1] for x in out),len(out),len(order))
