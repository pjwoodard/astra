import re,cadquery as q
p='astra-fit.step'
G=q.importers.importStep(p).solids().vals()
names=re.findall("= PRODUCT\\('([^']+)'",open(p).read())[1:]
def bbox(s):
 b=s.BoundingBox();return [round(a,3) for a in [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]]
