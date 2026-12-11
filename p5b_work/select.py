import pefile,struct,glob,json,os
EXE='C:/Users/manue/Documents/GitHub/SwoftyLauncher/work/exe/F1_25.exe'
WT='E:/F1LAB_C/SL_pr_l1-p5b'
pe=pefile.PE(EXE,fast_load=True)
data=pe.__data__
def rva2off(r):
    for s in pe.sections:
        if s.VirtualAddress<=r<s.VirtualAddress+max(s.Misc_VirtualSize,s.SizeOfRawData): return r-s.VirtualAddress+s.PointerToRawData
d=pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
o=rva2off(d.VirtualAddress)
ents=[struct.unpack_from('<III',data,o+i*12) for i in range(d.Size//12)]
ents=[e for e in ents if e[0]]
byb={e[0]:e for e in ents}
def parent(e):
    n=0
    while n<50:
        uo=rva2off(e[2]&~1)
        fl=data[uo]>>3
        if not fl&4: return e[0]
        cnt=data[uo+2]
        po=uo+4+((cnt+1)&~1)*2
        b,en,u=struct.unpack_from('<III',data,po)
        e=(b,en,u); n+=1
    return e[0]
size={};chained=0
for e in ents:
    p=parent(e)
    if p!=e[0]: chained+=1
    size[p]=size.get(p,0)+e[1]-e[0]
base=0x140000000
known=set()
for l in open(WT+'/re/db/functions.tsv',encoding='utf8').read().split('\n')[1:]:
    c=l.split('\t')
    if c[0]: known.add(int(c[0],16))
nb=0
for f in glob.glob(WT+'/re/bindings/*/*.json'):
    r=json.load(open(f,encoding='utf8')).get('row',{})
    if 'addr' in r: known.add(int(r['addr'],16)); nb+=1
cand=[(a,s) for a,s in size.items() if base+a not in known]
cand.sort(key=lambda x:(-x[1],x[0]))
print('entries',len(ents),'chained',chained,'functions',len(size),'known',len(known),'bind',nb,'unnamed',len(cand))
ch=cand[1000:2000]
print('sizes',ch[0][1],ch[-1][1],'bytes',sum(s for a,s in ch))
open('chunk_addrs.txt','w').write('\n'.join('0x%x'%(base+a) for a,s in ch)+'\n')
open('chunk_sizes.tsv','w').write('\n'.join('0x%x\t%d'%(base+a,s) for a,s in ch)+'\n')
print(cand[999],cand[1000])
