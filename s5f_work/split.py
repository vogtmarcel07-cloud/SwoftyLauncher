import re,sys,hashlib,collections
def entries(p):
    t=open(p,encoding="utf-8",errors="replace").read()
    parts=t.split("="*100+"\n")
    res=[]
    for e in parts:
        if not e.strip(): continue
        m=re.match(r"ADDR (0x[0-9a-f]+)\s+NAME (\S+)",e)
        res.append((m.group(1),m.group(2),e))
    return res
if __name__=="__main__":
    for p in sys.argv[1:]:
        g=collections.defaultdict(list)
        for a,n,e in entries(p):
            body=e.split("\n",3)[3] if True else e
            # drop header lines up to function sig
            i=e.find("@ "+a[2:])
            body=e[i:]
            body=re.sub(r"@ [0-9a-f]+ body \d+ bytes","",body)
            body=body.replace(n,"F").replace(a[2:],"A")
            body=re.sub(r"UNK_[0-9a-f]+","UNK",body)
            g[hashlib.md5(body.encode()).hexdigest()].append(a+":"+n.split('_')[-1] if False else a)
        for h,l in g.items():
            if len(l)>1: print(p,h[:6],len(l),l)
