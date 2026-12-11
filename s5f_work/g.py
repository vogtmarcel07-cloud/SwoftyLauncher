import re,sys
t=open(sys.argv[1],encoding='utf-8').read().split('='*100)
want=sys.argv[2:]
bad=re.compile(r'RtlCapture|_DAT_1461078|g_Ne_ErrnoTrace|GetCurrentThreadId|Ne_Tls_GetValue|TlsAlloc|Ne_Crt_Atexit|func_0x0001449e06b0|Ne_Crt_InitThreadHeader|unaff_GS_OFFSET|__tls_index|^\s*$|^\s*(longlong|ulonglong|undefined\d*|uint|int|short|char|byte|ushort|float|double|code|bool)\s+[*A-Za-z_0-9\[\] ]*;$|^\s*[})]+;?\s*$|_DAT_1461089d4|puVar\d = \*\(undefined4 \*\*\)\(puVar\d \+ 2\)|uStack_\w+ = 0;|uVar\d = 0;|if \(sVar\d == 1\)|uVar\d = uStack|^/\*|^\s*\*puVar\d = 0x')
for blk in t:
    lines=blk.split('\n')
    hdr=[l for l in lines if l.startswith('ADDR')]
    if not hdr: continue
    a=hdr[0].split()[1]
    if a in want:
        print(a,'\n'.join(l[:180] for l in lines[3:] if not bad.search(l)))
        print('-----')
