import re,sys
sys.path.insert(0,'.')
from split import entries
ents=entries('rpacks/b009.txt')
refs={}
for a,n,e in ents:
    m=re.search(r"REFS: (.*)",e); refs[a]=m.group(1)
def x(a):
    return ",".join(sorted(set(re.findall(r"0x14[0-9a-f]+",refs[a])))) or "none"
fixed={
'0x143a41090':("RAISE",None,"Static initialiser: writes ~20 four-lane SIMD constant vectors (0.5f, 3.0f, 0x7fffffff, 0x7f800000, 0x38800000, 0x3f7fbe77, +-1.0f) to 0x14618cab0..0x14618cc5c, fills hashed type-record cells for the NeAnimPacket class family (name ptr, hash, parent 0x14618ccc8), memsets 0x14618ce40 for 0xf0000 bytes with 0xff, InitializeCriticalSection and registers dtors with Ne_Crt_Atexit / OnexitRegister. Name fits."),
'0x143a418e0':("RENAME","Ne_PoolList_ReleaseStorage","Takes a lock (call at start / unlock at end), calls Ne_PoolList_ResetContents, frees the main block at param_1[1] and the node pool at param_1[3] (after Ne_PoolList_Resize_143a45300(...,0)) through the owner allocator vtable +0x38, then zeroes the owner pointer: teardown/release of all storage, not only a clear."),
'0x143a419c0':("RAISE",None,"On null state sets errno 2 and logs it in the errno ring; otherwise walks the group-bitmap hash map at block+0x18/+0x20 freeing the two pointer fields of every occupied slot via allocator vtable +0x38, memsets control bytes and resets to inline storage of 0x20 buckets, then returns the list nodes to the free list and frees the pool block. Matches name."),
'0x143a46a90':("RENAME","Ne_Diag_QueryDecisionFatalOrContinue","Reads flags via obj vtable +0x38 (bit0 set returns 0), copies 5 fields of the record from obj vtable +0x30 into a 0x20-byte descriptor, asks the global object plRam14628f300 (vtable +0x58) for a decision; for codes 2 and 5 a result other than 0/3 returns 0 else calls Ne_Fatal_MessageBoxAndTerminate; codes 6 and 9 return 1. Not a static destructor; xref 0x143a52550 only installs it as a handler. lane: core diagnostics."),
'0x143a46b40':("RENAME","Ne_PerfScope_EnterRecordStartQpc","EnterCriticalSection on the lock at +0x20, increments the nesting depth at +0x50 and on the first entry stores QueryPerformanceCounter plus a global offset into +0x10 (once) and +0x8, then LeaveCriticalSection. The lock is released before return, so not an EnterLocked helper."),
'0x143a46fb0':("RAISE",None,"Stub: stores errno 2 into every TLS error slot (Ne_Tls_GetValue chain), logs the caller via RtlCaptureStackBackTrace into g_Ne_ErrnoTraceRing when trace is on for this thread, returns 2. Matches name."),
'0x143a49ad0':("RENAME","Ne_AllocPool_DtorFourGlobalInstances","For four global pool objects (0x146289c70, 0x146286c70, 0x146285380, 0x14627d690) sets the vptr to 0x145898530, calls Ne_Pool_ComputeBlockRange on the bound block and decrements the used counter, then resets the vptr to 0x145894ea0: destructor-style chain over four static instances, not a ctor. lane: core allocator."),
'0x143a49c30':("RENAME","Ne_Callback_DestroyAndFreeObject_CbSlot2","Gets the owner allocator via param_2 vtable +0x50; if param_3 is non-null calls its vtable slot 0 with flag 0 (destroy without delete) and then frees it through allocator vtable +0x38 (tail jump). A generic destroy-and-free callback; table 0x145658cb0 slot 2 installed by Ne_StartupRequest_Begin."),
'0x143a49c90':("RAISE",None,"Gets root path from param_3 vtable +0x28 (errno 0x16 when null), joins it with the relative path param_2 with Ne_StrBuf_Printf using one of two formats depending on trailing separators, replaces slashes, converts to UTF-16, GetFileAttributesExW, fills flags, time (FILETIME/1e7 minus epoch) and size into param_4, maps GetLastError (2,3 -> 2; 0x15,0x456,0x48f -> 6; else 5) and returns the errno. Matches name."),
}
rows=[]
for a,n,e in ents:
    if a in fixed:
        v,nm,note=fixed[a]
        rows.append((a,v,nm or n,x(a),note));continue
    if "Ret4E" in n or "Ret2D" in n or "Set4E" in n:
        code="2D" if "Ret2D" in n else "4E"
        body=e[e.find("/* WARN"):]
        zero=("*in_R9 = 0" in body) or ("*param_3 = 0" in body)
        arg="R9 (4th arg)" if "in_R9" in body else ("param_3" if "*param_3 = 0" in body else "")
        suf=a[2:]
        if zero:
            nm=f"Ne_ErrnoTrace_Stub_ZeroOutArg_Ret{code}_{suf}"
            note=f"Stub: zeroes the out argument ({arg}), stores errno 0x{code.lower()} into every TLS error slot, logs the caller in the errno trace ring (RtlCaptureStackBackTrace, g_Ne_ErrnoTraceRing) and returns 0x{code.lower()}. Same shape as its siblings; an XmlWriter class guess is not provable from the body."
        else:
            nm=f"Ne_ErrnoTrace_Stub_Ret{code}_{suf}"
            note=f"Stub with no out param: stores errno 0x{code.lower()} into every TLS error slot, logs the caller in the errno trace ring (RtlCaptureStackBackTrace, g_Ne_ErrnoTraceRing) and returns 0x{code.lower()}. Body identical to its siblings; an XmlWriter class guess is not provable from the body (only vtable cell refs)."
        rows.append((a,"RENAME",nm,x(a),note))
    else:
        raise SystemExit("unhandled "+a+n)
open('b009.in','w',encoding='utf-8').write("\n".join("|".join(r) for r in rows)+"\n")
