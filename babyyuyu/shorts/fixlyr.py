# usage: fixlyr.py <dir> <name> ; edits lyr.json (keeps lyr_raw.json)
import sys,json,re,os,shutil
d,n=sys.argv[1:3]
if not os.path.exists(d+'/lyr_raw.json'): shutil.copy(d+'/lyr.json',d+'/lyr_raw.json')
L=json.load(open(d+'/lyr_raw.json'))
if n in ('letters','abc','bubbles'): L=[]
core=lambda w: re.sub(r'[^a-z]','',w.lower())
punct=lambda w: w[len(w.rstrip(',!?.')):]
flat=[(i,j) for i,s in enumerate(L) for j in range(len(s))]
drop=set()
for k in range(1,len(flat)-1):
    i,j=flat[k]; i2,j2=flat[k+1]; ip,jp=flat[k-1]
    if core(L[i][j][2])=='you' and core(L[i2][j2][2])=='you' and core(L[ip][jp][2])=='baby' and (i,j) not in drop:
        L[i][j][2]='YuYu'+punct(L[i2][j2][2]); L[i][j][1]=L[i2][j2][1]; drop.add((i2,j2))
        if L[ip][jp][2].endswith(','): L[ip][jp][2]=L[ip][jp][2][:-1]
L=[[w for j,w in enumerate(s) if (i,j) not in drop] for i,s in enumerate(L)]
REP={'apart!':'aboard!','video':'YuYu,','gall':'golf','uses,':'YuYu,',"Yusef's":"Yusuf's",'Yusef':'Yusuf','Yuse':'Yusuf!'}
for s in L:
    for w in s:
        if w[2] in REP: w[2]=REP[w[2]]
L=[[w for w in s if w[2]!='Boo'] for s in L]
L=[s for s in L if s]
json.dump(L,open(d+'/lyr.json','w'))
print(n,' / '.join(' '.join(w[2] for w in s) for s in L)[:400])
