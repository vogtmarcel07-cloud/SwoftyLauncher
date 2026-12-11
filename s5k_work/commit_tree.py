import subprocess,sys
t=sys.argv[1]
def g(*a): return subprocess.run(['git','-C',t]+list(a),capture_output=True,text=True,encoding='utf8')
files=[l[3:].strip() for l in g('status','--short').stdout.splitlines() if l[:2].strip() in ('M','A','??')]
for f in files:
    p=t+'/'+f.strip('"')
    b=open(p,'rb').read()
    if b'\r\n' in b: open(p,'wb').write(b.replace(b'\r\n',b'\n'))
print(len(files))
print(g('add','--',*files).stderr[-200:])
r=g('commit','-m',sys.argv[2]+'\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>')
print(r.stdout[-200:],r.stderr[-200:])
