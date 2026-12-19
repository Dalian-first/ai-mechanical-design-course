"""同轴减速器的视图、剖面线和标注工具。尺寸单位 mm。"""
from draw import *
from collections import defaultdict
import json
geo=json.loads(Path(__file__).with_name('casting_views.json').read_text(encoding='utf8'))
def visible_lines(paths):
    """合并内核产生的投影共线段。虚线遇到实线同位时按实线显示。"""
    groups=defaultdict(lambda:{'H':[],'V':[]})
    for l,k,*u in paths:
        if k=='line':
            x,y,X,Y=u
            if x==X:groups[('vert',x)][l].append((min(y,Y),max(y,Y)))
            elif y==Y:groups[('hor',y)][l].append((min(x,X),max(x,X)))
            elif l=='V':yield (l,k,*u)
        elif k=='arc':
            x,y,r,a,b=u
            if b<=a:b+=360
            groups[('arc',x,y,r)][l].append((a,b))
        elif k=='circle':
            groups[('arc',*u)][l].append((0,360))
    for sig,bytype in groups.items():
        loc=sorted(set(z for l in bytype.values() for interval in l for z in interval))
        out=[]
        for a,b in zip(loc,loc[1:]):
            mid=(a+b)*.5
            layer=next((l for l in ['V','H'] if any(i<=mid<=j for i,j in bytype[l])),None)
            if not layer:continue
            if out and out[-1][0]==layer and a-out[-1][2]<.02:out[-1][2]=b
            else:out.append([layer,a,b])
        for l,a,b in out:
            if b-a<.04:continue
            if sig[0]=='vert':yield(l,'line',sig[1],a,sig[1],b)
            elif sig[0]=='hor':yield(l,'line',a,sig[1],b,sig[1])
            elif b-a>=359.999:yield(l,'circle',*sig[1:])
            else:yield(l,'arc',*sig[1:],a,b)


def projection(s,view,X,Y,f=1):
    for l,k,x,y,*tail in sorted(visible_lines(geo[view])):
        if view=='right' and l=='H':continue
        if k=='line':
            x1,y1=tail
            if l=='H' and hypot(x1-x,y1-y)<1.8:continue
            s.line(X+f*x,Y+f*y,X+f*x1,Y+f*y1,l)
        elif k=='circle':
            r=tail[0]
            if view=='right' and r in (8,12):
                s.circle(X+f*x,Y+f*y,f*(r-.81))
                s.arc(X+f*x,Y+f*y,f*r,20,290,'D')
            elif view=='plan' and r==5 and 96<y<158:
                s.circle(X+f*x,Y+f*y,f*4.2)
                s.arc(X+f*x,Y+f*y,f*r,20,290,'D')
            else:s.circle(X+f*x,Y+f*y,f*r,l)
        elif k=='arc':
            r,a,b=tail
            s.arc(X+f*x,Y+f*y,f*r,a,b,l)

def cutface(s,key,ox,oy,k=1,gap=3.5):
    # 按奇偶规则裁剪剖面线，内环代表螺孔、定位孔等未切到的区域。
    for contours in geo[key]:
        loops=[[(ox+x*k,oy+y*k) for x,y in loop] for loop in contours]
        for pts in loops:s.poly(pts,closed=True)
        span=[y-x for pts in loops for x,y in pts]
        for b in range(floor(min(span)/gap),ceil(max(span)/gap)+1):
            c=b*gap
            xx=[]
            for pts in loops:
                for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
                    if min(y-x,v-u)<=c<max(y-x,v-u):
                        xx.append(x+(u-x)*(c-y+x)/(v-u-y+x))
            xx.sort()
            for i,j in zip(xx[::2],xx[1::2]):
                if j-i>.04:s.line(i,i+c,j,j+c,'F')

def table(s,x,y,widths,rows,step=10,h=3.7):
    w=sum(widths)
    s.rect(x,y-step*len(rows),w,step*len(rows))
    for j in range(1,len(widths)):
        a=x+sum(widths[:j])
        s.line(a,y,a,y-step*len(rows),'D')
    for i,r in enumerate(rows):
        assert len(r)==len(widths)
        if i:s.line(x,y-i*step,x+w,y-i*step,'V' if i==1 else 'D')
        for j,t in enumerate(r):
            s.text(x+sum(widths[:j])+widths[j]/2,y-step*(i+.5),t,h if i else h+.15)

def cross(s,x,y,r):
    s.line(x-r,y,x+r,y,'C')
    s.line(x,y-r,x,y+r,'C')

def note(s,x,y,tx,ty,width,msg,h=3.9):
    s.arrow(tx,ty,x,y)
    s.line(tx,ty,tx+width,ty,'D')
    s.text(tx+width/2,ty+3.4,msg,h)

def datum(s,x,y,side,tag):
    s.poly([(x-2,y),(x+2,y),(x,y+side*3)],'D',True)
    s.line(x,y+side*3,x,y+side*8,'D')
    s.rect(x-3.5,y+side*11.5-3.5,7,7,'D')
    s.text(x,y+side*11.5,tag,4.3)

def finish(s,x,y,label,side=1):
    s.poly([(x-2.4,y+4*side),(x,y),(x+5,y+8.66*side),(x+20,y+8.66*side)],'D')
    s.line(x-2.4,y+4*side,x+2.31,y+4*side,'D')
    s.text(x+12,y+11.5*side,label,3.6)

