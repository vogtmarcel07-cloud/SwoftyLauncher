import subprocess,re,sys,json,os
W='E:/F1LAB_C/SL_pr_l1-p5b_work'; WT='E:/F1LAB_C/SL_pr_l1-p5b'
bad={l.split('\t')[0] for l in open(W+'/vres_dis.txt')} if os.path.exists(W+'/vres_dis.txt') else set()
prop=[l.split('\t') for l in open(W+'/proposed.tsv',encoding='utf8').read().split('\n') if l]
done=set(json.load(open(W+'/applied.json'))) if os.path.exists(W+'/applied.json') else set()
limit=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
n=0
def norm_ev(a,ev):
    toks=['decomp:re/decomp/%s.c'%a[2:]]
    texts=[]
    for t in ev.split(';'):
        t=t.strip()
        if not t: continue
        m=re.match(r'^(xref|imm|pat|doc|str|decomp|callee):(.*)$',t)
        if not m: texts.append(t); continue
        k,v=m.groups()
        if k=='xref' and re.fullmatch(r'0x[0-9a-f]+(,0x[0-9a-f]+)*',v): toks.append(t)
        elif k=='imm' and re.fullmatch(r'0x[0-9a-fA-F]+',v): toks.append(t)
        elif k=='pat': toks.append('pat:'+v.replace(';',','))
        elif k in('str','callee'): toks.append('pat:%s %s'%(k,v.replace(';',',')))
        elif k=='decomp': pass
        else: toks.append('pat:'+t.replace(';',','))
    for t in texts: toks.append('pat:'+t)
    return ';'.join(toks)
for p in prop:
    a=p[0]
    if a in bad or a in done: continue
    if n>=limit: break
    sub,name,proto,ev,note=p[2],p[3],p[4],p[5],p[6]
    if len(name)>64: name=name[:54]+'_'+a[-9:]
    note=note.replace('\t',' ').replace('\n',' ').strip()
    ev=norm_ev(a,ev)
    for pr in (proto,'-'):
        cmd=['python',WT+'/re/tools/kb.py','--agent','engine-re','add','functions','addr='+a,'name='+name,'level=L1','subsystem='+sub,'proto='+pr,'evidence='+ev,'notes='+note]
        r=subprocess.run(cmd,cwd=WT,capture_output=True,encoding='utf8')
        if r.returncode==0: break
    n+=1
    ok=r.returncode==0
    open(W+'/apply.log','a',encoding='utf8').write(('OK ' if ok else 'FAIL ')+a+' '+name+' '+(r.stdout+r.stderr).strip().replace('\n',' | ')[:300]+'\n')
    if ok: done.add(a); json.dump(sorted(done),open(W+'/applied.json','w'))
print('done',len(done))
