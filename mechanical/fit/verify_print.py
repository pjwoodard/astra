"""Check binary STL edge incidence and signed volume, plus STEP reimport."""
from collections import Counter
from pathlib import Path
from struct import iter_unpack, unpack_from
import cadquery as cq

for name in ('fit-front','fit-rear','O4-yoke','M10-tray','M10-base'):
    root=Path('print')/name
    data=root.with_suffix('.stl').read_bytes()
    count=unpack_from('<I',data,80)[0]
    assert len(data)==84+count*50
    edges=Counter()
    volume=0
    for tri in iter_unpack('<12fH',data[84:]):
        p=tri[3:6],tri[6:9],tri[9:12]
        for i in range(3):
            edges[p[i-1],p[i]]+=1
        (x,y,z),(a,b,c),(d,e,f)=p
        volume+=(x*(b*f-c*e)+y*(c*d-a*f)+z*(a*e-b*d))/6
    assert all(n==1 and a!=b and edges[b,a]==1 for (a,b),n in edges.items())
    parts=cq.importers.importStep(str(root.with_suffix('.step'))).solids().vals()
    assert len(parts)==1 and parts[0].isValid()
    assert abs(volume/parts[0].Volume()-1)<0.002
    print(name,count,'triangles, closed edges, STEP volume cm3',round(parts[0].Volume()/1000,3))
