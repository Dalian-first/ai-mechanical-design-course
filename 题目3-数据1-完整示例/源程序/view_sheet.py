"""用 view_trials.json 生成 A3 六向对照页。仅供视图取舍，非零件工作图。"""
from pathlib import Path
from math import atan2, sin, cos, pi, radians
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
here=Path(__file__).resolve().parent
src=json.loads((here/'view_trials.json').read_text('utf8'))
for f,n in [('msyh','YX'),('msyhbd','YXB')]:
    pdfmetrics.registerFont(TTFont(n,'C:/Windows/Fonts/'+f+'.ttc',subfontIndex=0))
w,h=landscape(A3)
c=Canvas(str(here.parent/'六向投影与视图取舍.pdf'),pagesize=(w,h),pageCompression=1)
c.setTitle('题目 3 · 数据 1　六向投影与视图取舍')
c.setAuthor('机械设计师')
ink='#10283B';gray='#546676';line='#CFDBE1';blue='#1D4C9F';sea='#006C5B'
def text(x,y,s,sz=10,color=ink,b=False,center=False):
    c.setFont('YXB' if b else 'YX',sz)
    c.setFillColor(HexColor(color))
    (c.drawCentredString if center else c.drawString)(x,y,s)
def rect(x,y,a,b,col):
    c.setFillColor(HexColor(col))
    c.rect(x,y,a,b,fill=1,stroke=0)
def proj(data,px,py,scale,color):
    visible=[row for row in data['curves'] if row[0]=='V']
    x0=y0=1e9;x1=y1=-1e9
    for _,typ,*e in visible:
        if typ=='line': pts=[e[:2],e[2:]]
        else:
            x,y,r=e[:3]
            if typ=='circle': angles=[0,90,180,270]
            else:
                a,b=e[3:]
                angles=[a,b]+[i for i in (0,90,180,270) if (i-a)%360<=(b-a)%360]
            pts=[(x+r*cos(radians(i)),y+r*sin(radians(i))) for i in angles]
        x0=min(x0,min(j[0] for j in pts));x1=max(x1,max(j[0] for j in pts))
        y0=min(y0,min(j[1] for j in pts));y1=max(y1,max(j[1] for j in pts))
    c.saveState()
    c.translate(px,py)
    c.scale(scale,scale);c.translate(-(x0+x1)*.5,-(y0+y1)*.5)
    c.setLineWidth(.66/scale);c.setStrokeColor(HexColor(color));c.setLineCap(1);c.setLineJoin(1)
    p=c.beginPath()
    for _,typ,*a in visible:
        if typ=='line':
            p.moveTo(*a[:2]);p.lineTo(*a[2:])
        elif typ=='circle':
            p.circle(*a)
        else:
            x,y,r,st,sp=a
            p.arc(x-r,y-r,x+r,y+r,st,(sp-st)%360)
    c.drawPath(p,stroke=1,fill=0)
    c.restoreState()
datasets=[
 ('装配外观','BT31-00','减速器装配',.211,
  ['三轴端盖正对观察者。','右侧可见油标与放油塞，','用 B 向替代左侧外观。','沿分箱面剖开看两级啮合。'],
  ['主视 · 三根轴的位置','背面重复端盖关系','看不到油标正面','B 向 · 两处油口','改作 A—A 水平剖视','底面不能交代传动']),
 ('下箱体','BT31-02','下箱体',.263,
  ['按工作位显示三处座孔。','从上方可见剖分面孔系。','内壁用 C—C 剖视，外侧','孔位与吊耳用 D 向交代。'],
  ['主视 · 轴承座孔','同类孔位重复','改作 C—C 横向剖视','D 向 · 侧壁及油孔','俯视 · 孔系及内腔','底板遮住孔系']),
 ('中间轴','BT31-03','中间轴',.56,
  ['横置，键槽开口朝前。','轴端看不清槽的轴向位置，','用 A—A 移出断面给槽形，','轴肩与槽口另作放大。'],
  ['主视 · 键槽和台阶','槽口转到背面','改作 A—A 移出断面','大径遮挡台阶','槽宽无法直接读取','不能同时读出槽长和宽']),
 ('低速大齿轮','BT31-04','低速大齿轮',.418,
  ['沿经过键槽中心的平面','剖开，给出齿宽和内孔。','用端视确定槽宽和量高，','相反端面无需重复绘制。'],
  ['改作 B—B 轴向全剖','与正面轮廓等效','端视 · 毂槽和孔','两侧端面等效','外圆遮挡内孔','外圆遮挡内孔'])]
text(35,h-34,'机械设计课程设计      /      题目 3    数据 1      /      带式运输机传动装置',10,gray)
text(34,h-76,'六向投影与视图取舍',26,ink,True)
for x,col,st in [(740,sea,'选用外观方向'),(884,blue,'改用剖视或断面'),(1048,gray,'不另出整幅')]:
    rect(x,h-71,9,9,col);text(x+16,h-72,st,10,col,True)
rect(34,h-94,w-68,1.4,ink)
head=h-119
W=(w-68-191)/6
for i,s in enumerate(['正面','背面','从左看','从右看','从上看','从下看']):
    text(225+(i+.5)*W,head,s,11,ink,True,True)
text(35,head,'图号与选择依据',11,ink,True)
for i,(key,code,name,k,details,caps) in enumerate(datasets):
    top=head-12-i*153;bot=top-153
    rect(34,top,w-68,.6,line)
    text(35,top-22,code,10,gray,True)
    text(35,top-46,name,15,ink,True)
    for ti,s in enumerate(details):text(35,top-72-ti*16,s,10,gray)
    for j,view in enumerate('前后左右上下'):
        data=src[key][view]
        x=225+j*W
        label=caps[j];kind=2 if label.startswith('改作') else 1 if '·' in label else 0
        if kind:rect(x+2,bot+6,W-4,141,'#EBF6F3' if kind==1 else '#EEF3FC')
        cx=x+W/2
        col=[gray,sea,blue][kind]
        proj(data,cx,top-65,k,col)
        text(cx,bot+18,label,9.2,col,bool(kind),True)
rect(34,head-624,w-68,.8,line)
text(34,head-647,'读图方法',10,ink,True)
text(107,head-647,'每行以该零件选定的摆放位置为准，同一行按相同倍率显示。这里展示未剖的可见轮廓，蓝色格表示正式图中另作剖切。',10,gray)
text(34,head-666,'模型范围',10,ink,True)
text(107,head-666,'装配只比较外部构件。齿形以齿顶圆柱代替，省略小圆角和倒角。图中未画隐藏线，尺寸与技术要求见四张正式图。',10,gray)
text(34,head-688,'依据    《机械制图手册》第六版    § 2.1–2.4   /   § 4.1–4.2   /   § 8.1   /   § 24.4.4',9,gray)
text(w-149,head-688,'视图审查用    ·    A3',9,gray,True)
c.showPage();c.save()
