import sys,re
txt=open(sys.argv[1],encoding='utf-8',errors='replace').read()
parts=re.split(r'^={20,}\n',txt,flags=re.M)
base=None
out=[]
for p in parts:
    if not p.strip(): continue
    m=re.match(r'ADDR (\S+)\s+CLAIMED NAME (\S+)',p)
    if not m: continue
    lines=p.split('\n')
    body=[l for l in lines[2:] if l.strip()]
    if 'g_Ne_ErrnoTraceOn' in p and 'RtlCaptureStackBackTrace' in p and len(body)<70:
        if base is None:
            base=set(body); 
            out.append(f"## {m.group(1)} {m.group(2)} (BASE template)\n"+'\n'.join(body))
        else:
            dev=[l for l in body if l not in base and not re.search(r'Ne_XmlWriter_NotSupported_Ret4E_\w+\(void\)',l)]
            out.append(f"## {m.group(1)} {m.group(2)} nlines={len(body)} DEV:\n"+'\n'.join(dev))
    else:
        out.append("## NONSTUB "+m.group(1)+" "+m.group(2))
print('\n'.join(out))
