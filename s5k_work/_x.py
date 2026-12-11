import sys,re
f,addr=sys.argv[1],sys.argv[2]
t=open(f,encoding='utf8',errors='replace').read().split('='*100+'\n')
for b in t:
    if b.startswith('ADDR '+addr):
        L=b.split('\n')
        print(L[0][:900]);print(L[1][:600])
        body=[l for l in L[2:] if not re.match(r'\s*(undefined|longlong|ulonglong|code|byte|int|uint|char|ushort)\S*\s+[\*]*\w+(\s*\[\d+\])?;',l.strip()) and l.strip()]
        print('\n'.join(body))
