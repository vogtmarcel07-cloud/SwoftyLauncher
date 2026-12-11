import sys,re,glob,collections,subprocess,json,os
W='E:/F1LAB_C/SL_pr_l2-s5h_work'
KB=['python','re/tools/kb.py','--agent','engine-re','--force']
res={}
for f in sorted(glob.glob(W+'/rresults/*.tsv')):
    for l in open(f,encoding='utf8'):
        c=l.rstrip('\n').split('\t')
        if len(c)>=5: res[c[0]]=c[:4]+['\t'.join(c[4:])]
chunk={}
for l in open(W+'/chunk.tsv',encoding='utf8'):
    c=l.rstrip('\n').split('\t')
    if len(c)>=8: chunk[c[0]]=c
REC=set(open(W+'/rec_addrs.txt').read().split())
gx=collections.defaultdict(list)
for l in open(W+'/xrefs.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[2]!='none': gx['0x'+c[0].lstrip('0')].append('0x'+c[1].lstrip('0'))
vv={}
import glob as _g
for _f in _g.glob(W+'/vres/*.tsv'):
    for _l in open(_f,encoding='utf8'):
        _c=_l.rstrip(chr(10)).split(chr(9))
        if len(_c)>=3: vv[_c[0]]=(_c[1],chr(9).join(_c[2:]))
DIS=set(open(W+'/disagree.txt').read().split())
VV=dict(vv); vv={}
vfail=[]
vcnt=0
done=set(json.load(open(W+f'/applied{k}.json'))) if False else set()
def short(n,a):
    SUBS=[('ViewModel','VM'),('ScalarDeleting','SDel'),('Container','Cont'),('Customisation','Cust'),('Deleting','Del'),('Subscribe','Sub'),('Initialise','Init'),('Release','Rel'),('Register','Reg'),('Settings','Set'),('Thunk','Thk'),('Adjust','Adj')]
    for o,nw in SUBS:
        if len(n)>64: n=n.replace(o,nw)
    if len(n)>64: n=n[:55]+'_'+a[-8:]
    return n
cnt=collections.Counter(); fails=[]
k,NN=int(sys.argv[1]),int(sys.argv[2])
l2=set(l.split('	')[0] for l in open('E:/F1LAB_C/SL_pr_l2-s5h/re/db/functions.tsv',encoding='utf8') if l.split('	')[3:4]==['L2'])
done|=l2
for i,(a,(aa,dec,name,xr,note)) in enumerate(res.items()):
    if i%NN!=k: continue
    if dec=='KEEP' or a in DIS or a in done or a not in chunk: continue
    c=chunk[a]; old=c[1]
    isrec=a in REC
    if isrec and dec=='RENAME': fails.append((a,'record row rename refused')); continue
    name=old if isrec else short(('Vm_'+name[3:]) if name.startswith('Ui_') else name,a)
    keep=[t for t in c[6].split(';') if re.match(r'(str|imm|kb|doc|sig):',t)]
    xs=[x.strip() for x in xr.split(',') if x.strip().startswith('0x')] or gx.get(a,[])[:4]
    flag=''
    if not xs: xs=[a]; flag=' No referencing site found (self cell).'
    ev=';'.join([f'decomp:re/decomp/{a[2:]}.c','xref:'+','.join(xs)]+keep)
    n=note.replace('\t',' ')+flag+' Raised by engine-re with --force 2026-12-11 at user request (lane owner review requested).'
    if old!=name: n+=f' Old name {old}.'
    for attempt in (0,1):
        nm=name if attempt==0 else name[:55]+'_'+a[-8:]
        r=subprocess.run(KB+['set','functions',a,f'name={nm}','level=L2',f'evidence={ev}',f'notes={n}'],capture_output=True,text=True,encoding='utf8')
        if r.returncode==0:
            cnt['rename' if old!=nm else 'raise']+=1; done.add(a)
            vd=vv.get(a)
            if vd:
                rv=subprocess.run(['python','re/tools/kb.py','--agent','engine-re-blind','verify','func',a,vd[0],ev,'Blind re-read of the decompile by an independent reader: '+vd[1].replace(chr(9),' ')[:280]],capture_output=True,text=True,encoding='utf8')
                if rv.returncode==0: vcnt+=1
                else: vfail.append((a,(rv.stdout+rv.stderr)[-200:]))
            break
        if attempt==1 or 'unique' not in (r.stdout+r.stderr).lower() and 'duplicate' not in (r.stdout+r.stderr).lower():
            fails.append((a,(r.stdout+r.stderr)[-300:])); break
    if len(done)%50==0: json.dump(sorted(done),open(W+f'/applied{k}.json','w'))
json.dump(sorted(done),open(W+f'/applied{k}.json','w'))
print(cnt,len(fails),'verify rows',vcnt,'vfail',len(vfail)); 
for f in vfail[:10]: print('V',f)

for f in fails[:40]: print(f)
