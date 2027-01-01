from frameparts import *
from itertools import product,combinations
a=q.Assembly(name='Astra_MK4_trial')
S={};C={}
def add(n,s,c='gray'):
 S[n]=s;C[n]=c;a.add(s,name=n,color=q.Color(c))
def box(x,y,z,w,l,h):return q.Workplane('XY').box(w,l,h).val().translate((x,y,z))
def cyl(x,y,z,r,h):return q.Solid.makeCylinder(r,h,(x,y,z))
def F(s):return s.rotate((0,0,0),(1,0,0),180).translate((0,0,-2.5))
for j,t in enumerate(parts,41):
 if j not in [43,44]:add('Carbon'+str(j),t.translate((0,0,-5 if j==45 else 0)),'darkslategray')
for i,(x,y) in enumerate(product([-1,1],repeat=2)):
 add('Post'+str(i),cyl(x*10,y*35,-32.5,3,23))
 add('ClampNut'+str(i),cyl(x*18,y*26,-11,3.15,1.5))
 for side,X,Y in [('Front',15.7,69),('Rear',9.5,-87.411)]:
  if y==1:add(side+str(i),cyl(x*X,Y,-32.5,3,30))
 if y==1:
  sleeve=cyl(x*15.7,69,-26,5,17).cut(cyl(x*15.7,69,-26,3.15,17))
  add('CameraCollar'+str(i),sleeve,'violet')
p=box(0,0,6,45.6,40,8)
for i,(x,y) in enumerate(product([-15.25,15.25],repeat=2)):
 p=p.cut(cyl(x,y,2,3,8))
 for n,z,h,r in [('Base',0,2,3),('Core',2,8,3),('Spacer',10,4,3),('Isolator',14,2,3),('Upper',17.6,1,3),('Nut',18.6,3,3.25)]:
  add(n+str(i),F(cyl(x,y,z,r,h).cut(cyl(x,y,z,1.6,h))),'red' if n in ['Isolator','Upper'] else 'gray')
 add('Shaft'+str(i),F(cyl(x,y,-2.5,1.5,25)))
 add('Head'+str(i),F(cyl(x,y,-5,2.75,2.5)))
add('ESC_4in1_integrated_distribution',F(p),'blue')
for n,g in zip(names,G):
 add(n,F(g.translate((0,0,16.8))),'orange' if n.startswith('Access') else 'green' if n=='Board' else 'lightgray')
add('DJI_O4_Pro',box(0,-60,-17,33.5,33.5,13),'gold')
add('Camera10deg',box(0,0,0,20,25.55,23.3).rotate((0,0,0),(1,0,0),-10).translate((0,69,-17.5)),'gold')
add('RP3',box(0,-64,-28,22,13,4),'cyan')
add('BEC_limit',box(0,-60,-6.5,23,15,6),'blue')
add('Buzzer_limit',box(13,48,-17,15,12,12),'cyan')
add('Battery_limit',box(0,0,-63,52,155,52),'purple')
add('GPS',cyl(0,-61,-112,25,14.4),'cyan')
add('GPS_mast_limit',cyl(0,-87.4,-96,3,57),'violet')
add('GPS_bracket_limit',box(0,-73,-96.8,12,36,1.6),'violet')
add('GPS_base_limit',box(0,-87.4,-37,15,10,4),'violet')
for i,(y,z,Y,Z) in enumerate([(54,-18,36,-29.5),(36,-29.5,-37,-29.5),(-37,-29.5,-41.75,-19)]):
 v=q.Vector(0,Y-y,Z-z);add('Coax'+str(i),q.Solid.makeCylinder(1.25,v.Length,(0,y,z),v),'orange')
import sys
if sys.argv[1:] == ["cots"]:
 for k in list(S):
  if k in names:del S[k]
 alt=box(0,0,16.8,38.5,38.5,11.6)
 for x,y in product([-15.25,15.25],repeat=2):alt=alt.cut(cyl(x,y,11,3.6,11.6))
 S["Borg_H7_reservation"]=F(alt);C["Borg_H7_reservation"]="green"
 a=q.Assembly(name="COTS")
 for k,t in S.items():a.add(t,name=k,color=q.Color(C[k]))
bounds={k:bbox(s) for k,s in S.items()}
for n,m in combinations(S,2):
 if n.startswith('Carbon') and m.startswith('Carbon') or n.startswith('Coax') and m.startswith('Coax'):continue
 b,d=bounds[n],bounds[m]
 if all(min(b[i+3],d[i+3])-max(b[i],d[i])>0.0001 for i in range(3)):
  v=S[n].intersect(S[m]).Volume()
  if v>1e-5:print('hit',n,m,round(v,3),flush=True)
for n in S:
 if n.startswith('Access'):print(n,min(S[n].distance(S['Post'+str(i)]) for i in range(4)))
for k in ["Carbon46","Carbon47","Carbon49","ClampNut0"]:print("ESC clearance",k,S[k].distance(S["ESC_4in1_integrated_distribution"]))
print('solids',len(S))
a.export(('Astra-MK4-single-link.step' if len(sys.argv)==1 else 'COTS-MK4-4in1.step'))
ss=q.importers.importStep(('Astra-MK4-single-link.step' if len(sys.argv)==1 else 'COTS-MK4-4in1.step')).solids().vals()
print('roundtrip',len(ss),all(s.isValid() for s in ss))
