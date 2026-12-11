import sys
src,dst=sys.argv[1],sys.argv[2]
rows=[l.rstrip("\n") for l in open(src,encoding="utf-8") if l.strip()]
out=[]
import collections
for r in rows:
    p=r.split("|")
    assert len(p)==5,(len(p),r[:80])
    assert p[1] in("RAISE","RENAME","KEEP")
    assert len(p[4])<=600,(len(p[4]),p[0])
    out.append("\t".join(p))
open(dst,"w",encoding="utf-8",newline="\n").write("\n".join(out)+"\n")
names=[r.split("|")[2] for r in rows]
d=[n for n,c in collections.Counter(names).items() if c>1]
print(len(rows),collections.Counter(r.split("|")[1] for r in rows),"dups",d)
