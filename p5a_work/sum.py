import sys
t=open(sys.argv[1],encoding='utf8').read().split('='*100)
n=int(sys.argv[2]) if len(sys.argv)>2 else 25
for s in t:
    if not s.strip(): continue
    h=s.find('--- HEAD'); st=s.find('--- STRING LITERALS')
    if h<0 or st<0:
        print(s[:5000]); print('====='); continue
    head=[l for l in s[h:st].split('\n') if l.strip() and not l.strip().startswith('undefined1') and 'WARNING' not in l and not l.strip().startswith('uVar') ]
    print(s[:h].strip()); print('\n'.join(head[:n])); print(s[st:].strip()[:1800]); print('=====')
