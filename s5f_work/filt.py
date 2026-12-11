import sys,re
sys.path.insert(0,'.')
from split import entries
noise=re.compile(r"(unaff_GS_OFFSET|Ne_Crt_InitThreadHeader|_DAT_1461089d|Ne_Crt_Atexit\(&UNK_143920430|func_0x0001449e06b0|Ne_Tls_GetValue|RtlCaptureStackBackTrace|g_Ne_Errno|_DAT_1461078|GetCurrentThreadId|^\s*\}\s*$|^\s*$|puVar\d+ = \*\(undefined4 \*\*\)|\*puVar\d+ = |undefined8 uVar\d+;|longlong lVar\d+;|\bundefined\d* \*?\w+;|^\s*(uint|int|short|char|bool|ulonglong|longlong|byte|ushort|undefined\d?) \*?\w+( \[\d+\])?;)")
p,names=sys.argv[1],sys.argv[2:]
for a,n,e in entries(p):
    if a in names:
        i=e.find("// "+n)
        print("#####",a,n); print(e[:e.find("\n")][:400]); print(re.search(r"REFS: .*",e).group(0))
        for l in e[i:].split("\n"):
            if not noise.search(l): print(l)
