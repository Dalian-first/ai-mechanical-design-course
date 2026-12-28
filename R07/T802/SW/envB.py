from math import *
# x horizontal, h upward from split, s axial. SW = (x,h,-s)
G2=120*93/116+2;G4=140*69/91+3
sb2=(G4-G2)/140;cb2=sqrt(1-sb2**2);tilt2=asin(sb2);R=138.;Rm=R-G4+G2;r=30.
tilt=radians(18.);sb=sin(tilt);cb=cos(tilt)
t=13.;pad=6.;draft=pi/180;st=sin(draft);ct=cos(draft);dt=tan(draft)
zc=(Rm-r+(-65+r/ct-120)*sb)/(cb-sb*dt)
xc=-65+r/ct+zc*dt
def pts(d=0):
 return [(-65+d/ct,0.),(xc-(r-d)*ct,zc+(r-d)*st),(xc-(r-d)*sb,zc+(r-d)*cb),(120-(Rm-d)*sb,(Rm-d)*cb),(120-(Rm-d)*sb2,(Rm-d)*cb2),(260-(R-d)*sb2,(R-d)*cb2),(260+R-d,0.)]
def linez(x,d=0):return (Rm-d+(x-120)*sb)/cb if x<100 else (R-d+(x-260)*sb2)/cb2
def z(x,d=0):
 if x<xc-(r-d)*sb:return zc+sqrt(max(0.,(r-d)**2-(x-xc)**2))
 if x>260-(R-d)*sb2:return sqrt((R-d)**2-(x-260)**2)
 if 120-(Rm-d)*sb<x<120-(Rm-d)*sb2:return sqrt((Rm-d)**2-(x-120)**2)
 return linez(x,d)
xcen=26.; hcen=linez(xcen,-pad)
vx=120+140*22/91; vs=140.
ears=((-45.,102.,16.,45.),(342.,144.,18.,83.))
def pose(x,h,s):
 return (xcen+cb*(x-44)-sb*(h-145),hcen+sb*(x-44)+cb*(h-145),s)
def tr(q):
 x0,h0,s0=q
 x,h,k=pose(x0*1000,h0*1000,-s0*1000)
 return [x/1000,h/1000,-k/1000]
def rot(i):
 return [cb,sb,0.,-sb,cb,0.,0.,0.,1.] if i in (91,92,93,94,95,96,99) else [1.,0.,0.,0.,1.,0.,0.,0.,1.]
