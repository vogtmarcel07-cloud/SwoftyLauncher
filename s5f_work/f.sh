#!/bin/bash
# usage f.sh file from to
sed -n "$2,$3p" "$1" | grep -v -E 'RtlCaptureStackBackTrace|_DAT_1461078|g_Ne_ErrnoTrace|GetCurrentThreadId|Ne_Tls_GetValue|TlsAlloc|Ne_Crt_Atexit|func_0x0001449e06b0|Ne_Crt_InitThreadHeader|unaff_GS_OFFSET|__tls_index|^\s*$|^\s*(longlong|ulonglong|undefined[0-9]*|uint|int|short|char|byte|ushort|float|double|code) [*A-Za-z_0-9\[\]]*;$' | cut -c1-200
