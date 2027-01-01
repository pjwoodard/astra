from gauge import *
import math,json
parts=[]
for i in range(893,900):
 m=json.load(open(f'f{i}.json'))
 for g in q.importers.importStep(f'f{i}.step').solids().vals():
  t=g.rotate((0,0,0),(0,0,1),math.degrees(math.atan2(m[1][0],m[0][0]))).translate(tuple(r[3] for r in m[:3]))
  parts.append(t)
