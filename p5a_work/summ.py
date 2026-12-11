import sys,re
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
for e in t.split('='*100+'\n')[1:]:
    L=e.split('\n')
    print(L[0][:60],'|',L[1][:200])
    dig='DIGEST' in e
    print(' digest' if dig else ' full', len(L))
    if dig:
        i=e.find('--- STRING LITERALS'); print(e[i:i+1800])
    else:
        # print body without warnings
        b=[l for l in L[3:] if 'WARNING' not in l and l.strip()]
        print('\n'.join(x[:150] for x in b[:25]))
    print('#'*30)
