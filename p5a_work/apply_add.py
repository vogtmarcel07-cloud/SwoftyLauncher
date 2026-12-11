import json,subprocess,glob,sys,os
W='E:/F1LAB_C/SL_pr_l1-p5a_work'; R='E:/F1LAB_C/SL_pr_l1-p5a'
v={}
for f in glob.glob(W+'/vres/b*.tsv'):
    for l in open(f,encoding='utf8'):
        c=l.rstrip('\n').split('\t')
        if len(c)>=3 and c[1] in('agree','partial','disagree'):
            if not c[0].startswith('0x'): c[0]='0x'+c[0]
            v[c[0]]=c
prop=json.load(open(W+'/proposals.json'))
done=set(open(W+'/added.txt').read().split()) if os.path.exists(W+'/added.txt') else set()
lim=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
n=0;fails=[]
for a,dec,sub,name,proto,ev,note in prop:
    if a in done or v[a][1]=='disagree': continue
    if n>=lim: break
    ev=ev.replace('\t',' ')
    note=(note.replace('\t',' ')+f' Blind verifier: {v[a][1]}.')[:600]
    args=['python','re/tools/kb.py','--agent','engine-re','add','functions',f'addr={a}',f'name={name}','level=L1',f'subsystem={sub}',f'proto={proto}',f'evidence={ev}',f'notes={note}']
    r=subprocess.run(args,cwd=R,capture_output=True,text=True,encoding='utf8')
    if r.returncode==0: open(W+'/added.txt','a').write(a+'\n'); n+=1
    else: fails.append((a,name,(r.stdout+r.stderr)[-300:]))
print('added',n,'fails',len(fails))
for f in fails[:30]: print(f)
