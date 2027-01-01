"""Prototype mounts. Millimetres. Frame +Y forward, -Z up."""
from math import radians,cos,sin
from pathlib import Path
import cadquery as cq

POST_BORE = 6.3
POST_SPAN = 29.6
CAM_Y = 75.5
CAM_Z = -17.5
TILT = 10
GAP = 20.2
WALL = 2.4
PITCH = 16
PIVOT = 16 - 25.55/2
REAR_Y = -87.4114
TOWER_Y = -102.5
PUCK_Y = -60.5
PUCK_ID = 50.8
TRAY_Z = -96.2
FLOOR = 4

def block(x,y,z,w,l,h,r=0):
    b=cq.Workplane('XY').box(w,l,h)
    if r:
        b=b.edges('|Z').fillet(r)
    return b.val().translate((x,y,z))

def post(x,y,z,r,h):
    return cq.Solid.makeCylinder(r,h,(x,y,z))

def pin(x,y,z,r,w):
    return cq.Solid.makeCylinder(r,w,(x,y,z),(1,0,0))

def screw_points():
    a=radians(TILT)
    return [(CAM_Y+PIVOT*cos(a)+t*sin(a), CAM_Z-PIVOT*sin(a)+t*cos(a))
            for t in (-PITCH/2,PITCH/2)]

def camera():
    # Single U yoke. A low crossbar braces the cheeks behind the camera.
    z0=CAM_Z-POST_SPAN/2
    yoke=block(0,56.9,-5.0,30,3.8,4.6,1.5)
    for side in (-1,1):
        x=side*15.7
        sleeve=post(x,69,z0,5.4,POST_SPAN)
        web=block(side*13.25,62.5,-5,4,14,4.6,1.2)
        ear=block(side*(GAP+WALL)/2,75.2,CAM_Z,WALL,15.4,POST_SPAN,0.8)
        # Flare from thin cheek into the sleeve. Leave side access for M2 tools.
        root=block(side*12.4,70,CAM_Z,4.6,6.6,POST_SPAN,1.1)
        yoke=yoke.fuse(web,sleeve,ear,root).cut(post(x,69,z0-1,POST_BORE/2,POST_SPAN+2))
    for y,z in screw_points():
        yoke=yoke.cut(pin(-25,y,z,1.15,50))
    return yoke.clean()

def base():
    # The foot sits behind the plate and traps both sleeves between plates.
    b=block(0,-100.5,-28.7,26,14,7,3.5)
    for side in (-1,1):
        x=side*9.5
        b=b.fuse(post(x,REAR_Y,-32.3,5.25,POST_SPAN),
                 block(x,-93.8,-28.7,9,14,7,2))
        b=b.cut(post(x,REAR_Y,-33,POST_BORE/2,32),
                post(side*8,TOWER_Y,-34,1.7,10))
    return b.clean()

def tray():
    # Print flat. Two strap slots, with the wire exit toward +Y.
    z=TRAY_Z-FLOOR
    t=post(0,PUCK_Y,z,27.9,FLOOR).fuse(block(0,-91,z+FLOOR/2,26,33,FLOOR,4))
    lip=post(0,PUCK_Y,z-5,27.9,5.2).cut(post(0,PUCK_Y,z-6,PUCK_ID/2,7))
    lip=lip.cut(block(0,PUCK_Y+26,z-2,16,12,8),
                block(0,PUCK_Y,z-2,64,11,8))
    t=t.fuse(lip,block(0,PUCK_Y,z+FLOOR/2,62,16,FLOOR,4))
    for side in (-1,1):
        t=t.cut(post(side*8,TOWER_Y,z-1,1.7,6),
                block(side*27.2,PUCK_Y,z+2,2.8,10,8,1.2))
    return t.clean()

def pieces():
    return {'O4-yoke':camera(),'M10-base':base(),'M10-tray':tray()}

def hardware():
    for s in (-1,1):
        x=s*8
        for label,z,h,r in [('riser',-36.2,4,4),('column',TRAY_Z,60,3)]:
            yield label+str(s),post(x,TOWER_Y,z,r,h).cut(post(x,TOWER_Y,z,1.55,h))
        for label,z,h,head in [('lower',-41.2,16,-25.2),('upper',TRAY_Z-FLOOR,10,TRAY_Z-FLOOR-2)]:
            yield label+str(s),post(x,TOWER_Y,z,1.5,h).fuse(post(x,TOWER_Y,head,2.9,2))
        for i,(y,z) in enumerate(screw_points()):
            # Show external shank only. Threads enter the camera body.
            yield 'M2_'+str(s)+'_'+str(i),pin(10 if s>0 else -12.5,y,z,1,2.5).fuse(
                pin(12.5 if s>0 else -14.1,y,z,2,1.6))

def coupon(spacing):
    # Two post fits plus pitch in a thin, low-cost test.
    shape = block(0,0,1.5,spacing+10,10,3,4)
    for x in [-spacing/2,spacing/2]:
        shape=shape.cut(post(x,0,-1,POST_BORE/2,5))
    return shape

if __name__=='__main__':
    folder=Path('print')
    folder.mkdir(exist_ok=True)
    for name,p in {**pieces(), 'fit-front':coupon(31.4),'fit-rear':coupon(19)}.items():
        print(name,len(p.Solids()),p.isValid(),round(p.Volume()/1000,2),flush=True)
        assert p.isValid() and len(p.Solids())==1
        p.exportStep(str(folder/(name+'.step')))
        assert cq.importers.importStep(str(folder/(name+'.step'))).val().isValid()
        if name!='M10-base':
            p=p.rotate((0,0,0),(1,0,0),180)
        b=p.BoundingBox()
        p=p.translate((-b.xmin,-b.ymin,-b.zmin))
        p.exportStl(str(folder/(name+'.stl')),tolerance=.025,angularTolerance=.08,relative=False)
