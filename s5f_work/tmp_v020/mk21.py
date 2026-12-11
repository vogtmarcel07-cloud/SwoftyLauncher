import re
rows=[l.split() for l in open('vpacks/b021.txt',encoding='utf8') if l.startswith('ADDR')]
special={
'0x143def9c0':('agree','Sets derived vtables, frees buffers at several slots via allocator, unregisters linkable, resets base vtable 1459bd620 and clears id slot byte; destructor body.'),
'0x143e7f220':('agree','3x3 float matrix to quaternion (trace/diag branch, sqrt), stores negated xyz and w: conjugate quaternion.'),
'0x143e95d50':('agree','Sets vtable, CloseHandle on member +0x38 if set, then deletes self via allocator if flag.'),
'0x143e99620':('agree','Sets vtable 1458c14f0, resets vector (end=begin, frees buffer via allocator, zeroes members), free self if flag.'),
'0x143e9ba80':('agree','Calls Ne_CritSecObject_Dtor_UnregisterFromOwner then frees self via allocator if flag.'),
'0x143e9bb30':('agree','this-0x10 adjust, calls CritSecObject unregister, frees adjusted ptr if flag (Adj16 thunk variant).'),
'0x143e9bcb0':('agree','Calls Ne_CritSecObject_Dtor_UnregisterFromOwner then frees self if flag.'),
'0x143e9bd60':('agree','this-0x10 adjust, calls CritSecObject unregister, frees adjusted ptr if flag.'),
'0x143e9c530':('agree','Sets vtable, defers release / destroys ~35 GPU resource handles via Render_Gfx2Device_*, deletes critical section, frees self if flag.'),
'0x143e9f520':('agree','Atomically decrements shared refcount of member at +0x10, calls dispose/destroy vfns on zero, frees self if flag.'),
'0x143e9f5f0':('partial','Calls vfn 0x10 of member +0x10 with constant 0x1464d26c0, then frees self if flag; role matches, ProxyHandle/Unregister semantics not provable from body.'),
'0x143e9f840':('partial','Calls vfn 0x10 of member +0x10 with constant 0x1464d26e0, then frees self if flag; ProxyHandle/Unregister qualifier not provable.'),
'0x143eb25a0':('partial','Calls vfn 0x10 of member +0x10 with constant 0x146c3b048, then frees self if flag; ProxyHandle/Unregister qualifier not provable.'),
'0x143ea5ae0':('agree','Calls Render_HemiSSAOPass_DestroyMembers then frees self via allocator if flag.'),
'0x143ea5b90':('agree','Calls Render_HemiSSAOPass_DestroyMembers then frees self via allocator if flag.'),
'0x143eab810':('agree','Sets vtable, unregisters linkable via LinkResolver, resets three vectors (end=begin, free, zero), frees self if flag.'),
'0x143eab990':('agree','Calls Ne_ModelProxy dtor body (callee) then frees self if flag.'),
'0x143eaba50':('agree','Calls Render_ModelInstance_Dtor then frees self if flag.'),
'0x143eb2f20':('agree','this-0x90 adjust, calls Ne_RenderInstance dtor 143def9c0, frees adjusted ptr if flag (thunk).'),
'0x143eb4e70':('agree','Sets base vtable 1459bd620, clears id-slot byte in table (+0x130+id) if id!=0 and flag clear, frees self if flag.'),
'0x143ebc540':('partial','Stub calling Ne_Crt_InvalidParameterAbort then int3; role right but the 143ebeb10 suffix does not match this address (143ebc540).'),
'0x143ebd8f0':('agree','this-8 adjust; if flag set and ptr non-null frees adjusted ptr via allocator.'),
'0x143ebe980':('agree','Recursive RB-tree free: skips nil nodes (byte +0x19), recurses right child, frees node via allocator vfn 0x38, iterates left.'),
'0x143ebf240':('partial','Recursive tree-node erase freeing nodes via allocator; DeferredMapA qualifier (which map) not provable from body.'),
'0x143ebf290':('partial','Recursive tree-node erase identical to A variant; DeferredMapC qualifier not provable from body.'),
'0x143ebf640':('agree','Deque pop-back: takes last block, destroys non-empty slots of its robin-hood map (calls vfn 8 / free on owned ptrs), decrements count.'),
'0x143eab6b0':('partial','Sets vtable, frees member +0xbf, decrements static refcount and frees static resource at zero, Render_Gfx_ConfigObject_Destroy; MipTail class not provable from body.'),
'0x143ea3e90':('partial','Calls Render_Gfx_ConfigObject_Destroy, frees self if flag; HairDeferredLightingPass class not provable from body.'),
'0x143eb22e0':('partial','Sets vtable, frees member +0xac, Render_Gfx_ConfigObject_Destroy, frees self if flag; SssPass class not provable from body.'),
'0x143eb4460':('partial','Sets vtable, frees member +0xaa, Render_Gfx_ConfigObject_Destroy, frees self if flag; XeFg class not provable from body.'),
'0x143eb4f60':('partial','Calls Render_RttGenerator_Destruct then frees self if flag; RtShaderTable class not provable.'),
'0x143eb5020':('partial','Sets vtable, releases ~5 refcounted shared members and a vtable-owned member, frees self if flag; NeScene class not provable from body.'),
'0x143e9cd60':('partial','Sets vtable, calls vfn 0x28 on global with param_1[1] (handle release), frees self if flag; CameraProxy class not provable from body.'),
'0x143e98590':('partial','Sets vtable, unregisters linkable, frees member +9, frees self if flag; GeneratorRes class/Slot1 not provable from body.'),
'0x143eace40':('partial','Sets vtable, vfn 0x20 on global with param_1[1] (release) then vfn 0x70 posting command FUN_143d6b440, frees self if flag; PoseProxy class not provable.'),
}
out=[]
for r in rows:
    a,n=r[1],r[4]
    if a in special: v,t=special[a]
    elif n.startswith('Ne_StaticCs_InitAtexit_'):
        v,t='agree','Stores static CS pointer, InitializeCriticalSection, registers onexit handler; static critical section init + atexit.'
    elif n.endswith('_GetTypeRecord'):
        v,t='partial','Returns constant type-record address only; function role right but the class qualifier is not provable from the body.'
    elif re.match(r'Ne_Object_FreeSelfIfFlag_',n):
        v,t='agree','Scalar-deleting wrapper: if flag set, lazily inits global allocator, asks vfn 0xe0 then frees self via vfn 0x38; returns this.'
    elif 'FreeSelfIfFlag_Slot' in n:
        v,t='partial','Free-self-if-flag wrapper (allocator vfn 0xe0/0x38); role right, class and slot index not provable from body.'
    else: raise SystemExit(a+n)
    out.append(f"{a}\t{v}\t{t}")
open('vres/b021.tsv','w',encoding='utf8',newline='\n').write('\n'.join(out)+'\n')
print(len(out))
