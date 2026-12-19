"""JY810 展开式二级减速器。主、左视图和结合面轮廓取自同名 CAD 实体，齿轮按规定画法简化。
主比例 1:1；A1 草图参考视图缩至 1:2，尺寸按实值标注。长度单位 mm。
"""
from draw import Sheet,Path,pi,cos,sin,floor,ceil
import json
proj=json.loads(Path(__file__).with_name('assembly_views.json').read_text(encoding='utf8'))
def gears(rows):
 ds=[row[2]*row[3]/row[5] for row in rows]
 return dict(ds=ds,da=[d+2*row[3] for d,row in zip(ds,rows)],df=[d-2.5*row[3] for d,row in zip(ds,rows)])
h=gears(proj['gear'][:2]);l=gears(proj['gear'][2:])
assert all(abs(sum(g['ds'])-2*cen)<1e-6 for g,cen in [(h,120),(l,140)])
assert proj['size']==[523,402,360]
def outside(s,name,x,y):
 for _,typ,*a in proj[name]:
  if typ=='line':s.line(x+a[0],y+a[1],x+a[2],y+a[3])
  if typ=='circle':s.circle(x+a[0],y+a[1],a[2])
  if typ=='arc':s.arc(x+a[0],y+a[1],*a[2:])
def flag(s,n,x,y,X,Y):
 s.arrow(X+(5.5 if x>=X else -5.5),Y-3,x,y)
 s.line(X-5.5,Y-3,X+5.5,Y-3)
 s.text(X,Y+1,str(n),5.6)
def section(s,X,Y,sk=False):
 def line(x,y,u,v,t='V'):s.line(X+x,Y+y,X+u,Y+v,t)
 def rect(x,y,w,t,hatch=0,layer='V'):
  s.rect(X+x,Y+y,w,t,layer)
  if hatch:s.hatch(X+x,Y+y,w,t,3.7,hatch<0)
 def circle(x,y,r,t='V'):s.circle(X+x,Y+y,r,t)
 def arc(x,y,r,a,b,t='V'):s.arc(X+x,Y+y,r,a,b,t)
 def txt(x,y,a,h=4):s.text(X+x,Y+y,a,h)
 def hd(x,u,y,v,w,t=None):s.dim(X+x,X+u,Y+y,Y+v,Y+w,t)
 def vd(y,v,x,u,w,t=None):s.vdim(Y+y,Y+v,X+x,X+u,X+w,t)
 # 箱座底板、地脚孔与结合面。按 CAD 剖面进行奇偶填充，形成闭合的剖面线边界。
 for p in [-1,1]:
  q=-83 if p<0 else 416
  for j in [-1,1]:
   z=-18 if j<0 else 232
   a={(-1,-1):180,(-1,1):90,(1,1):0,(1,-1):270}[p,j]
   arc(q,z,12,a,a+90,'D')
  line(q+p*12,-18,q+p*12,232,'D')
 for z in [-30,244]:line(-83,z,416,z,'D')
 for x in (-73,406):
  for y in (-8,222):
   circle(x,y,11,'H');line(x-14,y,x+14,y,'C');line(x,y-14,x,y+14,'C')
 for edges,segments in proj['section']:
  for typ,*p in edges:
   {'line':line,'circle':circle,'arc':arc}[typ](*p)
  gap=5.8 if sk else 4.4
  for it in range(-110,99):
   k=it*gap
   xx=[]
   for x,y,u,v in segments:
    if min(y-x,v-u)<=k<max(y-x,v-u):
     xx.append(x+(u-x)*(k-y+x)/(v-u-y+x))
   xx.sort()
   for i,j in zip(xx[::2],xx[1::2]):line(i,i+k,j,j+k,'F')
 for x,y in proj['pins']:
  line(x-7,y,x+7,y,'C');line(x,y-7,x,y+7,'C')
 for x,y,_ in proj['bolts']:
  circle(x,y,6);line(x-10,y,x+10,y,'C');line(x,y-10,x,y+10,'C')
 for x,(d,D,w,_,_),co in zip([0,120,260],proj['bearings'],proj['capOD']):
  for sign in [-1,1]:
   y=0 if sign<0 else 214
   thru=x in (0,260) and sign==1
   r=d/2;R=D/2;dr=R-r
   for side in [-1,1]:
    def sym(a,b,c,e,k=0,ly='V'):
     rect(x+side*(a if side==1 else b),y+sign*(c if sign==1 else e),b-a,e-c,k,ly)
    sym(r,R,-w/2,w/2)
    for rr in (r+.21*dr,R-.21*dr):line(x+side*rr,y-w/2,x+side*rr,y+w/2,'D')
    circle(x+side*(r+R)/2,y,dr*.29,'D')
    sym(R-6,R-.1,w/2,24,-1)
    if thru:
     sym(r+6,co/2,24,34,-1)
     sym(r,r+6,24,34)
     line(x+side*r,y+sign*24,x+side*(r+6),y+sign*34,'D')
    rad=({0:22,120:29,260:36} if sign<0 else {0:22,120:27,260:36})[x]
    sym(rad,R+1.5,-23,-20.3,1)
   if not thru:rect(x-co/2,y-34 if sign<0 else y+24,co,10,-1)
  for sign in (-1,1):
   for a,b,r,ri in {0:[(10.5,25.5,22,17.5)],120:[(12.5,38,29,22.5)],260:[(15.5,35,36,30),(175,198.5,36,30)]}[x]:
    rect(x+(ri if sign==1 else -r),a,r-ri,b-a,-1)
 # 三轴均按实际全长表达，不缩短轴伸。
 for x,steps in [(0,[(-10.5,25.5,35),(25.5,35.5,40),(35.5,88.5,h['df'][0]),(88.5,188.5,40),(188.5,203.5,44),(203.5,254,35),(254,334,30)]),(120,[(-12.5,39,45),(39,86,50),(86,96,56),(96,102.5,52),(102.5,177.5,l['df'][0]),(177.5,201.5,54),(201.5,226.5,45)]),(260,[(-15.5,35,60),(35,95,68),(95,105,76),(105,174,65),(174,254,60),(254,364,55)])]:
  for idx,(a,b,d) in enumerate(steps):
   for sign in [-1,1]:
    line(x+sign*d/2,a,x+sign*d/2,b)
    if idx:line(x+sign*steps[idx-1][2]/2,a,x+sign*d/2,a)
   if not idx:line(x-d/2,a,x+d/2,a)
  line(x-d/2,b,x+d/2,b)
  line(x,steps[0][0]-6,x,steps[-1][1]+6,'C')
 # 齿顶、分度线与啮合区，齿轮轴纵剖不画剖面线
 for g,x,x2,y,w1,w2,bore in [(h,0,120,62,53,48,50),(l,120,260,140,75,70,65)]:
  rf=g['df'][1]/2; r=bore/2; ca=g['da'][0]/2;cb=g['da'][1]/2
  for sign in [-1,1]:
   a=y-w1/2;b=y+w1/2
   line(x+sign*ca,a,x+sign*ca,b)
   for z in [a,b]:line(x+sign*g['df'][0]/2,z,x+sign*ca,z)
   line(x+sign*g['ds'][0]/2,a-3,x+sign*g['ds'][0]/2,b+3,'C')
   a=y-w2/2;b=y+w2/2
   rect(x2+(r if sign>0 else -rf),a,rf-r,w2,1 if x2==120 else -1)
   line(x2+sign*cb,a,x2+sign*cb,b,'H' if sign<0 else 'V')
   for z in [a,b]:line(x2+sign*rf,z,x2+sign*cb,z)
   if sign>0:line(x2+sign*g['ds'][1]/2,a-4,x2+sign*g['ds'][1]/2,b+4,'C')
 # 轮毂键 B，外伸键 A。俯视轴向剖面，背向剖面的键以虚线示意。
 for x,y,w,k in [(0,294,8,70),(120,62,14,45),(260,140,18,63),(260,309,16,100)]:
  if w in (14,18):rect(x-w/2,y-k/2,w,k,0,'H')
  else:
   for sign in [-1,1]:
    line(x+sign*w/2,y-(k-w)/2,x+sign*w/2,y+(k-w)/2,'H')
   arc(x,y-(k-w)/2,w/2,180,360,'H');arc(x,y+(k-w)/2,w/2,0,180,'H')
 for z in (0,214):line(-118,z,431,z,'C')
 hd(0,120,-34,-34,-48,'120 ±0.027');hd(120,260,-34,-34,-48,'140 ±0.030')
 hd(-73,406,222,222,266,'479   （4-Φ22）')
 if sk:hd(-95,428,-30,-30,-66)
 vd(-8,222,406,406,443);vd(-30,244,428,428,458)
 vd(0,214,-95,-95,-111,'214')
 for x,y,t in [(10,150,'Ⅰ'),(106,111,'Ⅱ'),(275,54,'Ⅲ')]:txt(x,y,t,5.6)
 if sk:
  txt(0,351,'输入  Φ30');txt(260,380,'输出  Φ55')
  return
 for n,x,y,u,v in [(3,-12,161,-38,174),(4,102,90,65,97),(5,186,75,205,95),(6,276,43,322,39),(7,335,145,374,172),(8,-28,0,-28,35),(9,85,0,57,31),(10,307,214,350,248),(11,-37,243,-53,283),(12,107,243,67,281),(13,94,29,110,20),(14,-36,22,-40,82),(15,124,74,139,140),(16,256,149,243,187),(17,256,289,213,300),(18,2,294,48,302),(19,408,169,465,191)]:
  flag(s,n,X+x,Y+y,X+u,Y+v)
 for x,y,dx,dy,w,t in [(145,69,177,30,33,'Φ50 H7/m6'),(292.5,125,340,78,34,'Φ65 H7/m6'),(-15,313,-67,320,-45,'Φ30 H7/k6'),(287.5,318,337,335,44,'Φ55 H7/k6')]:
  s.arrow(X+dx,Y+dy,X+x,Y+y)
  line(dx,dy,dx+w,dy,'D');txt(dx+w/2,dy+4,t,4.3)
class Half:
 """按 1∶2 转换几何，标注保持真实值。"""
 def __init__(self,s):self.s=s
 def line(self,x,y,u,v,l='V'):self.s.line(x/2,y/2,u/2,v/2,l)
 def circle(self,x,y,r,l='V'):self.s.circle(x/2,y/2,r/2,l)
 def arc(self,x,y,r,a,b,l='V'):self.s.arc(x/2,y/2,r/2,a,b,l)
 def rect(self,x,y,w,h,l='V'):self.s.rect(x/2,y/2,w/2,h/2,l)
 def hatch(self,x,y,w,h,g,flip):self.s.hatch(x/2,y/2,w/2,h/2,2.7,flip)
 def text(self,x,y,t,h):self.s.text(x/2,y/2,t,4.2)
 def dim(self,x,u,y,v,w,t=None):self.s.dim(x/2,u/2,y/2,v/2,w/2,t or f'{abs(u-x):g}')
 def vdim(self,y,v,x,u,w,t=None):self.s.vdim(y/2,v/2,x/2,u/2,w/2,t or f'{abs(v-y):g}')
def sketch():
 s=Sheet('05-A1网格草图参考','三视图布置草图（手绘参考）','JY810-S','A1','1:2','布置')
 for i in range(40,666,5):s.line(i,80,i,570,'G')
 for i in range(80,571,5):s.line(40,i,665,i,'G')
 q=Half(s)
 section(q,260,280,True)
 outside(q,'front',260,920);outside(q,'left',1220,920)
 for x,r in [(130,23),(190,28),(260,35.5)]:
  s.line(x,414,x,510,'C');s.circle(x,460,r,'C')
 s.line(67,460,365,460,'C');s.line(407,460,650,460,'C')
 s.vdim(372.5,460,82.5,71,64,'175');s.vdim(372.5,552.5,82.5,115,51,'360')
 s.dim(82.5,344,372.5,372.5,363,'523')
 s.dim(428,629,446.25,430,363,'402')
 s.dim(428,483,473.75,473.75,495,'110')
 s.dim(443,483,452.5,452.5,430,'80')
 s.text(87,342,'A—A   俯视剖面',5.4)
 for x in [69,361]:
  s.text(x,464,'A',4.6);s.arrow(x,448,x,458)
 s.text(405,329,'输入与输出轴同侧伸出，主、俯视图三轴对齐',5.6,'l')
 for j,t in enumerate(['图中尺寸为实际值，单位 mm。','网格边长 5 mm，按 1∶2 每格代表 10 mm。','Ⅰ 轴到Ⅱ轴 12 格，Ⅱ轴到Ⅲ轴 14 格。','两排轴承跨距 21.4 格。','由下排轴承中心线向上量 6.2、14 格，','分别得到高速、低速齿轮的齿宽中面。','Ⅰ 轴伸 Φ30×80，Ⅲ 轴伸 Φ55×110。','外廓 523×402×360，轴心高 175。','画完后按装配图复查安装尺寸和配合。']):
  s.text(405,306-21*j,t,4.7,'l')
 s.text(682,544,'A1 手绘顺序',7,'l')
 lines=['1  先在下方定位俯视剖面。','三轴中心线贯穿主视图。','绘制轴承、轴肩与轮毂。','高速齿宽 53 / 48。','低速齿宽 75 / 70。','高速齿顶圆 51.586 / 196.414。','低速齿顶圆 73.692 / 218.308。','座孔 Φ80、100、130。','2  画主视图，沿轴线剖分。','箱壁厚 10，剖分凸缘 16。','底板厚 20，地脚孔 4×Φ22。','3  画左视图并对齐轴心高。','补端盖、封油盘、键与附件。','4  检查齿轮、轴与内壁间隙。','复核油面与两级浸油深度。','5  补全主要尺寸和标题栏。','用网格纸独立完成。']
 for i,t in enumerate(lines):s.text(682,507-i*25,t,4.7,'l')
 s.text(52,56,'题目 8   数据 10      电动卷扬机展开式二级斜齿圆柱齿轮减速器     13 kN   14 m/min   Φ220 mm',7.2,'l')
 s.text(52,35,'草图按 1∶2 排布，正式装配图按 1∶1 绘制。零件尺寸、技术要求和明细栏见 JY810-00。',4.9,'l')
 s.save()
def assembly():
 s=Sheet('01-减速器装配图','卷扬机展开式二级斜齿圆柱齿轮减速器','JY810-00','A0')
 x=183;y=625;lx=1090
 outside(s,'front',x,y);outside(s,'left',lx,y)
 for u,r in zip([0,120,260],(46,56,71)):
  s.line(x+u,y-100,x+u,y+100,'C');s.circle(x+u,y,r,'C')
 s.line(x-117,y,x+447,y,'C');s.line(lx-385,y,lx+62,y,'C')
 s.vdim(y-175,y,x-95,x-88,57,'175');s.vdim(y-175,y+185,x-95,x+128,39,'360')
 s.dim(x-95,x+428,450,450,441,'523')
 s.dim(lx-364,lx+38,y-27.5,y-71,433,'402')
 s.dim(lx-334,lx-254,y-15,y-15,572,'80')
 s.dim(lx-364,lx-254,y+27.5,y+27.5,691,'110')
 s.vdim(y-27.5,y+27.5,lx-364,lx-364,lx-383,'Φ55 k6')
 s.dim(lx-238,lx+24,y+16,y+16,819,'262')
 for n,X,Y,u,v in [(1,207,511,170,479),(2,268,744,239,795),(20,323,797,381,815),(21,358,768,405,798),(22,140,785,105,820),(23,504.49,655.5,563,702),(24,542,703,593,747),(25,593,573,619,596),(26,118,682,79,714),(27,395,773,466,819)]:
  flag(s,n,X,Y+5,u,v+5)
 flag(s,28,581,531,612,565)
 flag(s,29,581,480,612,497)
 s.text(76,630,'A',6);s.text(627,630,'A',6)
 s.arrow(76,610,76,622);s.arrow(627,610,627,622)
 section(s,x,66)
 s.text(73,418,'A—A',7)
 # 明细栏
 rows=[
 ('下箱体','JY810-02',1,'HT200'),('上箱盖','壁厚 10',1,'HT200'),('高速齿轮轴','23 齿  右旋',1,'40Cr'),('中间齿轮轴','JY810-03',1,'40Cr'),('高速级大齿轮','93 齿  左旋',1,'40Cr'),('低速轴','轴伸 Φ55×110',1,'40Cr'),('低速级大齿轮','JY810-04',1,'40Cr'),('深沟球轴承','6307',2,'轴承钢'),('深沟球轴承','6309',2,'轴承钢'),('深沟球轴承','6312',2,'轴承钢'),('透盖及密封','输入、输出各 1',2,'组合件'),('闷盖','配各座孔',4,'HT200'),('定距套','按轴段配制',4,'45'),('封油盘','每轴两件',6,'钢'),('平键 B','14×9×45',1,'45'),('平键 B','18×11×63',1,'45'),('平键 A','16×10×100',1,'45'),('平键 A','8×7×70',1,'45'),('锥销','Φ8   1∶50',2,'45'),('通气器','M20',1,'组合件'),('观察孔盖','160×105×6',1,'钢板'),('上盖吊耳','与盖一体',2,'HT200'),('端盖螺钉','M6×22',36,'8.8级'),('剖分面螺栓组','M12  两种长度',8,'8.8级'),('箱座吊耳','与座一体',4,'HT200'),('平垫圈','M12 配套',16,'钢'),('孔盖螺钉','M6×16',6,'8.8级'),('油标','M24×1.5',1,'组合件'),('放油塞','M16×1.5',1,'钢')]
 xx=[667,686,779,873,895,951]
 for a in xx:s.line(a,17,a,392,'D')
 for i in range(31):s.line(xx[0],17+12.5*i,xx[-1],17+12.5*i,'D')
 for i,row in enumerate([('序号','名称','代号或规格','数量','材料')]+[(j+1,*v) for j,v in enumerate(rows)]):
  for a,b,t in zip(xx,xx[1:],row):s.text((a+b)/2,23.25+12.5*i,t,4.5)
 # 性能与配合取自同一组设计数据。功率按减速器输入端、转矩按输出端。
 data=json.loads(Path(__file__).with_name('复算结果.json').read_text(encoding='utf-8-sig'))
 p=data['power']
 task=data['task']
 assert (task['F_N'],task['v_mpm'],task['D_mm'])==(13000,14,220)
 assert data['outer']['z']==[23,88] and abs(data['speed']/14-1)<=.05
 assert all(abs(n-d)<1e-8 for n,d in [(data['ir'],93/23*69/22),(p[1][0],960),(p[3][0],p[1][0]/data['ir'])])
 assert abs(p[3][4]*data['io']*.99**2*.95*task['eta_work']-task['T_Nm'])<1e-5
 for g,n in [(h,'h'),(l,'l')]:
  assert all(abs(u-v)<1e-6 for u,v in zip(g['ds'],data[n]['ds']))
 def col(y,t,sz=4.6):s.text(968,y,t,sz,'l')
 def table(y,w,rows,step=12.3):
  x=968
  s.rect(x,y-step*len(rows),sum(w),step*len(rows))
  for i in range(1,len(w)):
   a=x+sum(w[:i]);s.line(a,y,a,y-step*len(rows),'D')
  for i,row in enumerate(rows):
   if i:s.line(x,y-step*i,x+sum(w),y-step*i,'D')
   for j,t in enumerate(row):
    s.text(x+sum(w[:j])+w[j]/2,y-(i+.5)*step,t,4.4)
 col(401,'减速器主要技术参数',6.1)
 col(61,f"题设  F = {task['F_N']/1000:g} kN   v = {task['v_mpm']:g} m/min   D = {task['D_mm']:g} mm      实算绳速 {data['speed']:.3f} m/min",4.35)
 table(392,[40,55,46,58],[
  ['输入功率',f'{p[1][1]:.4f} kW','输入转速',f'{p[1][0]:g} r/min'],
  ['输出转矩',f'{p[3][4]:.2f} N·m','输出转速',f'{p[3][0]:.3f} r/min'],
  ['箱内传动比',f"{data['ir']:.5f}",'工作条件','间歇，满载起动']])
 table(350,[28,32,30,35,43,31],[
  ['齿轮副','齿数','法向模数','法向压力角','螺旋角','精度'],
  ['高速级','23 / 93','2','20°',data['h']['beta'],'7 级'],
  ['低速级','22 / 69','3','20°',data['l']['beta'],'7 级']])
 col(300,'轴承及端盖安装尺寸',5.9)
 table(291,[24,27,36,39,37,36],[
  ['轴线','轴承','轴颈','座孔','端盖外径','止口内径'],
  ['Ⅰ','6307','Φ35 k6','Φ80 H7','Φ104','Φ68'],
  ['Ⅱ','6309','Φ45 k6','Φ100 H7','Φ122','Φ88'],
  ['Ⅲ','6312','Φ60 k6','Φ130 H7','Φ152','Φ118']])
 col(228,'装配技术要求',6.1)
 for i,t in enumerate([
  '1  箱盖与箱座配对，定位销配铰后合箱紧固，同镗各组轴承孔。',
  '   分箱面薄涂密封胶。上盖两处 M10 起盖螺孔与锥销分设于不同对角。',
  '2  以无轴伸的一侧作定位端，另一侧轴承外圈留热伸长余量。',
  '   端盖配垫片调整，核对轴肩、套筒与内圈贴合。各端盖用 6 个 M6 螺钉。',
  '3  转动灵活。高速级法向侧隙不小于 0.12，低速级不小于 0.15。',
  '   接触斑点不得集中在齿端。键宽 h8，轴槽 N9，毂槽 JS9。',
  '4  油池注入 L-CKC 220 齿轮油，静止油面低于轴线 92.0～93.7。',
  '   轴承用 2 号锂基脂，装封油盘。轴伸处采用唇形密封。',
  '5  油标和放油塞置于右端壁宽度中面。试运转时检查温升及渗漏。',
  '6  地脚孔中心距相邻底板边均为 22。输入轴和输出轴从箱体同侧伸出。',
  '   Ⅰ 轴外接带制动轮联轴器，Ⅲ 轴经联轴器接开式齿轮级主动轴。',
  '7  单位 mm。齿轮、轴承和螺纹按简化画法。制造前复核端隙、密封及工艺。'
 ]):col(213-13*i,t,4.55)
 s.save()
if __name__=='__main__':assembly();sketch()

