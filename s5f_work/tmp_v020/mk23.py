rows=[l.split() for l in open('vpacks/b023.txt',encoding='utf8') if l.startswith('ADDR')]
sp={
'0x143edd3b0':('agree','Writes screen width/height, half, reciprocal, 2/size, depth-linearisation terms, then sin/cos-rotated 5x4 sample offset tables per frame index into constant buffer; matches name.'),
'0x143edde80':('agree','Stub calling Ne_Crt_InvalidParameterAbort then int3; suffix matches own address.'),
'0x143edde90':('agree','If flag byte set: lazily inits global allocator, vfn 0xe0 accept check then tail-calls vfn 0x38 with param_1; forwards to singleton when accepted.'),
'0x143edfeb0':('agree','If flag set: singleton allocator vfn 0xe0 accept check then vfn 0x38 with param_1; returns param_1.'),
'0x143edff60':('agree','Capacity-0x80 fixed array (count at +0xc10 <0x80, payload idx <0x80), copies 0x28-byte payload, sets entry type 0 (0x18 stride); errno 0xc when full.'),
'0x143ee0200':('agree','Capacity-0x80 fixed stack push of entry type 1 with extra param stored at +0x20; errno 0xc when full.'),
'0x143ee04b0':('agree','Capacity-0x80 fixed stack push of entry type 2 (no payload); errno 0xc when full.'),
'0x143ee0640':('agree','this-8 adjust; if flag set and ptr non-null asks singleton vfn 0xe0 then frees via vfn 0x38; returns adjusted ptr.'),
'0x143ee13a0':('agree','Atomically fetch-incs shared index and calls std::function (vfn 0x10 with &index) while index+1 <= limit (param_1[0x12]); throws bad_function_call if empty: parallel-for worker loop.'),
'0x143ee1a20':('partial','Introsort (heapsort fallback, insertion sort tail) on u16 indices comparing keys table[idx] (bit10 then bits 0..5); sort role clear but CrowdKey semantics not provable from body.'),
'0x143ee2f20':('agree','Robin-hood table rehash with 16-byte elements (stride 0x10 + ctrl byte): allocates new block, memsets ctrl, reinserts live entries via helper, frees old.'),
'0x143ee3960':('agree','Hashes 8-byte key with FNV-1a, looks up in bucket list; if absent allocates 0x40-byte node (key + moved payload), rehashes when load factor exceeded, inserts; returns node+inserted flag.'),
'0x143ee6f10':('agree','Loops over param_2 elements of 0x48 bytes, zeroes fields, atomically releases two refcounted pointers (dispose/destroy on zero): range destroy of ref-ptr pair elements.'),
'0x143eef5e0':('agree','Calls Render_Gfx2_UploadTextureSubresource(...,0xc0,4,...) , looks up/binds target texture via hashmap and vfn 0x188/0x68, then calls UploadTextureSubresource (...,4,0xc0,...) swapping states back: transition, bind, restore.'),
'0x143eefa20':('agree','Creates resource desc, allocates 0x58 render-graph node from arena with vtable 145a39548, registers it in pass vector and appends resource entry: adds pass node to render graph.'),
'0x143ef2290':('agree','Pooled-list capacity setter with 0x18-byte u64 nodes, reinserting via InsertBeforeU64_A; errno 0xc/0x16 on failure.'),
'0x143ef2ba0':('agree','Inserts node holding *param_3 (u64) before iterator in pooled list, growing 1.5x via Reserve when full.'),
'0x143efac00':('partial','Stub calling Ne_Crt_InvalidParameterAbort then int3 (has call refs); role right but 143efd1d0 suffix does not match address 143efac00.'),
}
out=[]
for r in rows:
    a,n=r[1],r[4]
    if a in sp: v,t=sp[a]
    elif 'JobQueueCallback_WriteTrace' in n:
        off='+0x58' if 'Ctx58' in n else '+0x70' if 'Ctx70' in n else '+0x40'
        v,t='partial','Calls vfn 0x18 on param_3 with two string constants plus int (+0x20) and ptr (+8) of object at param_1%s: a write/trace-style call; JobQueue callback context not provable.'%off
    else: raise SystemExit(a+n)
    out.append(f"{a}\t{v}\t{t}")
open('vres/b023.tsv','w',encoding='utf8',newline='\n').write('\n'.join(out)+'\n')
print(len(out))
