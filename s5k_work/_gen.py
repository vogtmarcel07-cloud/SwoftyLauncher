import re
packs={};meta={}
for p in ['b018','b019','b020']:
    t=open(f'rpacks/{p}.txt',encoding='utf8',errors='replace').read().split('='*100+'\n')
    order=[]
    for b in t:
        if not b.startswith('ADDR'):continue
        L=b.split('\n');h=L[0].split();a=h[1];n=h[3]
        meta[a]=(n,re.findall(r'0x14[0-9a-f]+',L[1]));order.append(a)
    packs[p]=order
ops=['DeleteToken','GrantTokenByOtc','GrantThirdPartyMobile','Generic144e41c80','RemoveAuthenticator','RefreshToken','GrantTokenByPassword','GetGameState','GrantTokenByExchange','GrantTokenByClientCredentials','ChangeGameState','Generic144e47c80','GrantTokenByAnonymousToken','GrantTokenByAddAuthenticator','GetTokenInfo','GetJwk']
trip=[0x144e3f800,0x144e40480,0x144e41080,0x144e41c80,0x144e42880,0x144e43480,0x144e44080,0x144e44c80,0x144e45880,0x144e46480,0x144e47080,0x144e47c80,0x144e48880,0x144e49480,0x144e4a080,0x144e4ad00]
R={}
def svc(o): return 'TokenInfoSvc' if o=='GetTokenInfo' else 'JwkSvc' if o=='GetJwk' else 'TokenSvc'
addrs=sorted(meta)
for i,a in enumerate(trip):
    o=ops[i];s=svc(o);gen=o.startswith('Generic')
    ctor={'GetJwk':'Vm_Live_JwkRpcRequest_Ctor_144e25260','GetTokenInfo':'Live_TokenInfoService_RpcJob_Ctor_GetTokenInfo','Generic144e41c80':'Live_TokenService_RpcJob_Construct','Generic144e47c80':'FUN_144e30970'}.get(o,'Live_TokenService_RpcJob_Ctor_'+o)
    q=' Callee names are unspecific, so the op is identified by address only.' if gen else ''
    R[hex(a)]=('RENAME',f'Ne_Live_{s}_MakeShared_{o}',f'Allocates a 0xe8-byte object (Ne_Heap_AllocUnknownTag), copies the request args (shared_ptr use count +1 at +8, RpcReq_Copy) and constructs the RPC job via {ctor}, storing the result in *out (null on alloc failure); make_shared-style factory for the {o} RPC; lane: session.{q} Same shape as the 15 sibling factories.')
    later=[x for x in addrs if int(x,16)>a][:2]
    R[later[0]]=('RENAME',f'Ne_Live_{s}_MakeSharedInline_{o}',f'Allocates 0xf8 bytes, sets vtable UNK_145382d48 then final vtable UNK_1454ac1e8, copies the {o} request (RpcReq_Copy), stores a shared_ptr (use-count +1) at +0xe8/+0xf0 and releases the temporary callbacks; make_shared-style inline factory for the {o} RPC job; lane: session.{q}')
    R[later[1]]=('RENAME',f'Ne_Live_{s}_CreateOp_{o}',f'If the shared object at +0xe8 is valid (two checks) it allocates a 0xe8-byte operation (vtable UNK_1454ac5c8, copies request at +0x48, shared_ptr pairs at +0xb8/+0xc8) and hands it to the target via vtable slot +0x28; otherwise it completes immediately through the Dispatch/Deliver response routine. {o} RPC; lane: session.{q}')
def sw(a,n,note,verb='RAISE'): R[a]=(verb,n,note)
sw('0x144e1a0d0',None,'Pretty-printer: writes the indent prefix and "{" to the output string, then for each of ~30 optional member objects (null-checked at +0x50..+0x230, two vectors at +0xe0 and +0x138) calls their vtable slot +0x20 (to-string) and formats "indent name = value" via Ne_VaListForward_1449d05b0, closing with "}" (0x7d). Blaze TDF dump shape; class name rests on earlier string evidence. lane: session.')
sw('0x144e1dfd0',None,'Same TDF pretty-printer shape as the NucleusTokenInfo printer: indent, "{\\n" (0x0a7b), nine optional member objects at +0x50..+0xd0 each rendered through vtable slot +0x20 and Ne_VaListForward_1449d05b0, closing "}". Shares format cell UNK_1454a6c08 with the TokenInfo printer. lane: session.')
R['0x144e1bd00']=('RAISE',None,'If begin set: Ne_SharedPtrPairRange_Release_144b11e50 over [begin,end), big-allocation header check with Ne_Crt_FatalTrapB when the buffer is >=0x1000 bytes, Ne_Registry_ReleaseObjectIfRegistered, zeroes begin/end/cap (vector clear and free of 16-byte shared_ptr pairs).')
R['0x144e1bd70']=('RENAME','Ne_Vector_SharedPtrPair_ReleaseAndFree_Range144e4b950','Same body as the 144e1bd00 vector free but releasing through Ne_SharedPtrPairRange_Release_144e4b950 (16-byte shared_ptr pair elements); frees the buffer after the big-allocation header check and zeroes begin/end/cap. Distinguished from its twin by the range-release callee.')
R['0x144e226f0']=('RENAME','Ne_Obj_ReleaseNineSharedPtrsAndString','Releases nine shared_ptr control blocks at +0xd8,0xc8,0xb8,0xa8,0x98,0x88,0x78,0x68,0x58 (atomic dec of use count, dispose vt[0], dec weak, vt[1]), destroys a member at +0x30 via func_0x000144931d10, then frees/clears the std::string at +8 (cap 0xf, size 0). Destructor-body shape, not a class-proven name.')
R['0x144e2dda0']=('RAISE',None,'Calls the stored callable at +0x38 via vtable slot +0x10 (std::function invoke), throws Ne_Std_ThrowBadFunctionCall when empty, then releases args: virtual delete slot +0x28 of *arg1 and the shared_ptr control block of arg2[1]. Called by the DeliverResponse functions (e.g. 0x144e367d0).')
for a in ['0x144e24b70','0x144e26c20','0x144e3dc70']:
    R[a]=('RAISE',None,'Reads shared state at +0x10 (valid and count !=0), then invokes the std::function at +0x98 (three args) or at +0x58 (two args) through vtable slot +0x10 with moved args, Ne_Std_ThrowBadFunctionCall when empty, then releases moved args (shared_ptr control blocks, virtual delete +0x28, Registry_Release size 0x10). Body identical across the three twins.')
for a in ['0x144e24d60','0x144e24f60','0x144e26e10','0x144e27010','0x144e2de20','0x144e2e0d0','0x144e3de60','0x144e3e060']:
    R[a]=('RAISE',None,'std::function-style swap of the callable pointer at +0x38 with small-buffer handling: clone slot vt[1] into the local 7-qword buffer when the callable is in-place (ptr==buffer), plain pointer swap otherwise, vt[4] (destroy) on leftovers; stack-cookie check. Body identical across all eight twins; referenced from a vtable cell.')
for a in ['0x144e367d0','0x144e37b60','0x144e38e30','0x144e3a100','0x144e3b550','0x144e3c8e0']:
    R[a]=('RAISE',None,'If shared state at +0x10 is live: moves the three response args into locals and calls Ne_Callback_Invoke(self+0x20) when only the +0x58 handler exists, or FUN_144e2dfb0(self+0x60) with four args when +0x98 is set; then releases moved args (virtual delete +0x28, Registry_Release 0x10, shared_ptr control block). Twins identical.')
for a in ['0x144e4b950','0x144e4b9d0']:
    R[a]=('RAISE',None,'Loops over 16-byte elements in [begin,end) and releases the shared_ptr control block at +8 (atomic dec of use count; at 1: dispose vt[0], dec weak count at +0xc, vt[1] on weak 1). Body identical in both twins.')
for a,s in [('0x144e4ed20','0x68'),('0x144e4ed80','0x90'),('0x144e4ede0','0xc0'),('0x144e4ee40','0x80'),('0x144e4eea0','0x2a0')]:
    R[a]=('RAISE',None,f'Deleting-dtor shape: stores a vtable pointer at +0, and if flag bit0 set calls Ne_Registry_ReleaseObjectIfRegistered(obj,{s}); returns this. Referenced from a vtable cell.')
R['0x144e51f00']=('RENAME','Ne_Functor_Clone_JwkRpcRequestWithSharedRef','Clone slot: allocates 0xb8 bytes (Ne_Heap_AllocUnknownTag), sets vtable UNK_1454acce8, copies two fields at +8/+0x10 with shared_ptr use-count +1, and copy-constructs the embedded request at +0x18 via Live_JwkServiceGetJwkRpcRequest_CopyCtor; returns the new object. lane: session.')
R['0x144e521d0']=('RAISE',None,'Destroys the member sub-object at self+8 via FUN_144e4b8e0 and, when the delete flag is set, releases the 200-byte object with Ne_Registry_ReleaseObjectIfRegistered(self,200); deleting-destroy slot of a functor wrapper (referenced from a vtable cell).')
R['0x144e528a0']=('RAISE',None,'Protobuf serialiser: writes optional message fields 1 and 2 (objects at +0x50, +0x60) via Ne_Protobuf_WriteMessageField, then field 3 inline (tag byte 0x1a = 3<<3|2, varint length from vtable slot +8, then serialises through vtable slot +0x10).')
R['0x144e535a0']=('RAISE',None,'Protobuf serialiser: writes optional message fields 0x5fb and 0x5fc (objects at +0x50,+0x60) via Ne_Protobuf_WriteMessageField, then field 0x5fd inline (tag varint 0x2fea = 0x5fd<<3|2, length via vtable slot +8, payload via slot +0x10).')
for a in [x for x in meta if 'RpcResponse_Deliver' in meta[x][0]]:
    R[a]=('RAISE',None,'If shared state at +0x10 is live: moves response args and calls func_0x000144e5dba0(self+0x20) when only the +0x58 handler exists, or Ne_Eadp_RpcResponse_InvokeCallbackAndRelease(self+0x60) when +0x98 is set; then releases moved args (virtual delete +0x28, Registry_Release 0x10, shared_ptr control block). Body identical across the eleven twins.')
cnt={'RAISE':0,'RENAME':0,'KEEP':0}
for p,order in packs.items():
    out=[]
    for a in order:
        n,refs=meta[a]; v,nm,note=R[a]; nm=nm or n
        assert len(nm)<=64,nm
        x=','.join(dict.fromkeys(refs[:4])) or 'none'
        out.append(f'{a}\t{v}\t{nm}\t{x}\t{note[:600]}');cnt[v]+=1
    open(f'rresults/{p}.tsv','w',encoding='utf8',newline='\n').write('\n'.join(out)+'\n')
print(cnt,len(meta),[len(v) for v in packs.values()])
