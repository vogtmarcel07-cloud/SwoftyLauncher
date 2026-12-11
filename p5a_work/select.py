import pefile,struct,json,glob,collections
EXE='C:/Users/manue/Documents/GitHub/SwoftyLauncher/work/exe/F1_25.exe'
pe=pefile.PE(EXE,fast_load=True); base=pe.OPTIONAL_HEADER.ImageBase
raw=open(EXE,'rb').read()
class Img:
    def __getitem__(s,i): return raw[pe.get_offset_from_rva(i)]
img=raw
dd=pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
ents={}
for i in range(0,dd.Size-11,12):
    b,e,u=struct.unpack_from('<III',raw,pe.get_offset_from_rva(dd.VirtualAddress)+i)
    if b: ents[b]=(e,u)
parent={}
for b,(e,u) in ents.items():
    if u&1: continue
    flg=raw[pe.get_offset_from_rva(u)]>>3
    if flg&4:
        o=pe.get_offset_from_rva(u); cnt=raw[o+2]; o+=4+((cnt+1)&~1)*2
        pb,pe_,pu=struct.unpack_from('<III',raw,o)
        parent[b]=pb
def root(b):
    seen=0
    while b in parent and seen<20: b=parent[b]; seen+=1
    return b
size=collections.Counter()
for b,(e,u) in ents.items(): size[root(b)]+=e-b
print('entries',len(ents),'chained',len(parent),'roots',len(size))
R='E:/F1LAB_C/SL_pr_l1-p5a'
import subprocess
ft=subprocess.run(['git','-C',R,'show','0cb8051af:re/db/functions.tsv'],capture_output=True,encoding='utf8').stdout.split('\n')[1:]
kb=set(int(l.split('\t')[0],16) for l in ft if l.count('\t')>3)
nb=0
for f in subprocess.run(['git','-C',R,'ls-tree','-r','--name-only','0cb8051af','re/bindings'],capture_output=True,encoding='utf8').stdout.split():
    j=json.loads(subprocess.run(['git','-C',R,'show','0cb8051af:'+f],capture_output=True,encoding='utf8').stdout)
    r=j.get('row',{})
    if 'addr' in r and j.get('table','functions')=='functions': kb.add(int(r['addr'],16)); nb+=1
print('kb',len(kb),'bind',nb)
cand=[(-s,b) for b,s in size.items() if base+b not in kb]
cand.sort()
print('unnamed roots',len(cand),'bytes total',sum(-s for s,b in cand))
for k,(n,lo,hi) in (('p5a',(0,0,1000)),('p5b',(0,1000,2000))):
    sel=cand[lo:hi]
    print(k,'size range',-sel[0][0],-sel[-1][0],'bytes',sum(-s for s,b in sel),'addr',hex(base+sel[0][1]))
open('chunk_addrs.txt','w').write('\n'.join('0x%x'%(base+b) for s,b in cand[:1000])+'\n')
open('chunk_sizes.tsv','w').write('\n'.join('0x%x\t%d'%(base+b,-s) for s,b in cand[:1000])+'\n')
open('p5b_addrs_check.txt','w').write('\n'.join('0x%x'%(base+b) for s,b in cand[1000:2000])+'\n')
