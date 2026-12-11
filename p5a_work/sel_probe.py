import pefile,struct,csv,io,json,glob,subprocess,collections
EXE='C:/Users/manue/Documents/GitHub/SwoftyLauncher/work/exe/F1_25.exe'
pe=pefile.PE(EXE,fast_load=True); base=pe.OPTIONAL_HEADER.ImageBase
dd=pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
data=pe.get_data(dd.VirtualAddress,dd.Size)
ents=[]
for i in range(0,len(data)-11,12):
    b,e,u=struct.unpack_from('<III',data,i)
    if b==0: continue
    ents.append((b,e,u))
print(len(ents))
def unwflags(u):
    # if u&1 chained indirect to another runtime function
    if u&1: return 'indirect'
    try: d=pe.get_data(u,4)
    except Exception: return 'bad'
    return d[0]>>3  # flags
fl=collections.Counter()
chain=set()
for b,e,u in ents:
    f=unwflags(u); fl[f]+=1
    if f!='bad' and f!='indirect' and (f&4): chain.add(base+b)
print(fl, len(chain))
R='E:/F1LAB_C/SL_pr_l1-p5a'
kb=set()
for l in open(R+'/re/db/functions.tsv',encoding='utf8').read().split('\n')[1:]:
    c=l.split('\t')
    if len(c)>3: kb.add(int(c[0],16))
nb=0
for f in glob.glob(R+'/re/bindings/**/*.json',recursive=True):
    try: j=json.load(open(f,encoding='utf-8'))
    except Exception: continue
    r=j.get('row',{})
    if j.get('table','functions')=='functions' and 'addr' in r: kb.add(int(r['addr'],16)); nb+=1
print('kb',len(kb),'bind',nb)
starts={base+b for b,e,u in ents}
print('kb in pdata',len(kb&starts),'kb in chain',len(kb&chain),'chain total',len(chain))
