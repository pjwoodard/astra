import hashlib, re, sys, numpy as np
from pathlib import Path
frame = Path(sys.argv[1])
if hashlib.sha256(frame.read_bytes()).hexdigest() != '7d05134d72b0ae1d10bdae994526af17dd02f7356fda329bcda14742e1f1cb4f':
 raise SystemExit('Frame differs from reviewed STEP. Recheck assembly transforms and IDs.')
s=frame.read_text().replace('\n','')
D={int(k):v for k,v in re.findall(r'#(\d+)=([^;]+);',s)}
def ids(n):return list(map(int,re.findall('#(\\d+)',D[n])))
def xyz(n):return np.array(list(map(float,D[n].split('(')[2].strip(')').split(','))))
def mat(n):
 p,z,x=map(xyz,ids(n));m=np.eye(4);m[:3,:3]=np.array([x,np.cross(z,x),z]).T;m[:3,3]=p;return m
M={1134850:np.eye(4)}
for i in reversed(range(69,106)):
 a,b,c=ids(i);u,v=ids(c);M[a]=M[b]@mat(v)@np.linalg.inv(mat(u))
import json
for i in range(893,900):
 a,b=ids(i)
 todo=[1134737+a-1134850,i];seen=set()
 while todo:
  n=todo.pop()
  if n not in seen:seen.add(n);todo+=ids(n)
 open(f'f{i}.step','w').write(s[:s.index('#10=')]+''.join(f'#{n}={D[n]};\n' for n in sorted(seen))+'ENDSEC;END-ISO-10303-21;')
 print(i,M[a].round(4))
 json.dump(M[a].tolist(),open(f'f{i}.json','w'))
