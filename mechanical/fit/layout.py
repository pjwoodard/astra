from frameparts import *
from itertools import product,combinations
import argparse
parser = argparse.ArgumentParser(description="Mark4 central stack clearance check in mm")
parser.add_argument("variant", choices=["astra", "cots"], default="astra", nargs="?")
parser.add_argument("--esc", nargs=3, type=float, metavar=("ACROSS","DEPTH","HEIGHT"),
                    default=(45.6,40,8), help="Centered bounding box. Includes solder and connectors.")
args = parser.parse_args()
w,d_esc,h = args.esc
if not all(math.isfinite(v) for v in args.esc) or min(w,d_esc)<36.5 or not 0<h<12:
 parser.error("Need a 36.5 mm minimum seat footprint and positive height below 12 mm")
print(args.variant, "ESC envelope", w, d_esc, h)
hits=[]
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
 for side,X,Y in [('Front',15.7,69),('Rear',9.5,-87.4114)]:
  if y==1:add(side+str(i),cyl(x*X,Y,-32.5,3,30))
import mounts as mt
for name,part in mt.pieces().items():add(name,part,'violet')
for name,part in mt.hardware():add(name,part,'gray')
p=box(0,0,2+h/2,w,d_esc,h)
for i,(x,y) in enumerate(product([-15.25,15.25],repeat=2)):
 p=p.cut(cyl(x,y,2,3,h))
 for n,z,thickness,r in [('Base',0,2,3),('Core',2,h,3),('Spacer',2+h,12-h,3),('Isolator',14,2,3),('Upper',17.6,1,3),('Nut',18.6,3,3.25)]:
  add(n+str(i),F(cyl(x,y,z,r,thickness).cut(cyl(x,y,z,1.6,thickness))),'red' if n in ['Isolator','Upper'] else 'gray')
 add('Shaft'+str(i),F(cyl(x,y,-2.5,1.5,25)))
 add('Head'+str(i),F(cyl(x,y,-5,2.75,2.5)))
add('ESC_4in1_integrated_distribution',F(p),'blue')
# A capped cylinder reserves sleeve and mounting space around a 16 x 25 can.
cap = q.Solid.makeCylinder(9, 28, (28.5,-29,-21.5), (0,-1,0))
add('Capacitor_reserve',cap,'red')
for n,g in zip(names,G):
 add(n,F(g.translate((0,0,16.8))),'orange' if n.startswith('Access') else 'green' if n=='Board' else 'lightgray')
add('DJI_O4_Pro',box(0,-60,-17,33.5,33.5,13),'gold')
add('Camera',box(0,0,0,20,25.55,23.3).rotate((0,0,0),(1,0,0),-mt.TILT).translate((0,mt.CAM_Y,mt.CAM_Z)),'gold')
add('RP3',box(0,-64,-28,22,13,4),'cyan')
add('BEC_limit',box(0,-60,-6.5,23,15,6),'blue')
add('Buzzer_limit',box(13,48,-17,15,12,12),'cyan')
add('Battery_limit',box(0,0,-63,52,155,52),'purple')
add('GPS',cyl(0,mt.PUCK_Y,mt.TRAY_Z-mt.FLOOR-14.4,25,14.4),'cyan')
for i,(y,z,Y,Z) in enumerate([(54,-18,36,-29.5),(36,-29.5,-37,-29.5),(-37,-29.5,-41.75,-19)]):
 v=q.Vector(0,Y-y,Z-z);add('Coax'+str(i),q.Solid.makeCylinder(1.25,v.Length,(0,y,z),v),'orange')
if args.variant == "cots":
 for k in list(S):
  if k in names:del S[k]
 alt=box(0,0,16.8,38.5,38.5,11.6)
 for x,y in product([-15.25,15.25],repeat=2):alt=alt.cut(cyl(x,y,11,3.6,11.6))
 S["Borg_H7_reservation"]=F(alt);C["Borg_H7_reservation"]="green"
 a=q.Assembly(name="COTS")
 for k,t in S.items():a.add(t,name=k,color=q.Color(C[k]))
bounds={k:bbox(s) for k,s in S.items()}
# Plan-view lower bounds, independent of prop height. The motor bores in
# the four arm solids locate the axes. Use round profiles for the puck.
axes=[]
for j in range(50,54):
 bores=[e.arcCenter() for e in S['Carbon'+str(j)].Edges()
        if e.geomType()=='CIRCLE' and 3.61 < e.radius() < 3.64 and abs(e.arcCenter().x)>110]
 assert len(bores)==2 and math.hypot(bores[0].x-bores[1].x,bores[0].y-bores[1].y)<0.01
 axes.append((bores[0].x,bores[0].y))
radius=127
print("Motor axes", axes)
print("Minimum disk separation", min(math.dist(i,j) for i,j in combinations(axes,2))-2*radius)
for name in ['Battery_limit','GPS','Capacitor_reserve']:
 x0,y0,_,x1,y1,_=bounds[name]
 def gap(x,y):
  if name=='GPS':
   return math.hypot(x-(x0+x1)/2,y-(y0+y1)/2)-(x1-x0)/2-radius
  return math.hypot(max(0,x0-x,x-x1),max(0,y0-y,y-y1))-radius
 print("Projected prop gap",name,min(gap(*a) for a in axes))
for name in ['M10-tray','M10-base','O4-yoke']:
 print(name,'minimum projected prop gap',min(S[name].distance(cyl(x,y,-150,127,180)) for x,y in axes))
print('Camera gap to main plates',*[S['Camera'].distance(S['Carbon'+str(j)]) for j in (45,48)])
print('Battery to tray',S['Battery_limit'].distance(S['M10-tray']))
for n,m in combinations(S,2):
 if n.startswith('Carbon') and m.startswith('Carbon') or n.startswith('Coax') and m.startswith('Coax'):continue
 b,d=bounds[n],bounds[m]
 if all(min(b[i+3],d[i+3])-max(b[i],d[i])>0.0001 for i in range(3)):
  intersection=S[n].intersect(S[m])
  v=intersection.Volume()
  if v>1e-5:
   hits.append((n,m))
   print('hit',n,m,round(v,5),[bbox(b) for b in intersection.Solids()],flush=True)
for n in S:
 if n.startswith('Access'):print(n,min(S[n].distance(S['Post'+str(i)]) for i in range(4)))
for k in ["Carbon46","Carbon47","Carbon49","ClampNut0"]:print("ESC clearance",k,S[k].distance(S["ESC_4in1_integrated_distribution"]))
print("Closest to capacitor reserve",min((cap.distance(s),n) for n,s in S.items() if s is not cap))
print("Interferences",len(hits))
if hits:
 raise SystemExit(1)
path = "Astra-MK4-mounts.step" if args.variant=="astra" else "COTS-MK4-mounts.step"
a.export(path)
ss=q.importers.importStep(path).solids().vals()
if len(ss)!=len(S) or not all(s.isValid() for s in ss):
 raise SystemExit("Invalid STEP round trip")
print("Valid STEP solids",len(ss))
