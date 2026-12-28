from pathlib import Path
import json,math
from math import *
path=Path(__file__).resolve().parent
case=path.name[-3:]
J=json.loads((path/'load8.json').read_text('utf8'))
assert J['case']=='T'+case
t=case[0];isB=t=='4';isC=t in '56';isA=t in '38'
Id=(1,0,0,0,1,0,0,0,1)
Rev=(-1,0,0,0,1,0,0,0,-1)
Hz=(0,0,-1,0,1,0,1,0,0)
RevHz=(0,0,1,0,1,0,-1,0,0)
def turnz(angle):return (cos(angle),sin(angle),0.,-sin(angle),cos(angle),0.,0.,0.,1.)
def dot(p,R):
 return tuple(round(sum(p[h]*R[h*3+k] for h in range(3)),10) for k in range(3))
def add(p,q):return tuple(x+y for x,y in zip(p,q))
def axial(p,s,R):return add(p,dot((0.,0.,-s),R))
def flip(R):return tuple(v for k in range(0,9,3)for v in dot(Rev[k:k+3],R))
def origin(x,s):return (x,0,-s)
M={};W=[];order=[];cx={}
def put(typ,nm,cmd,p=(0,0,0),R=Id,base='f',mat='45钢',color='98ACBD'):
 if typ not in M:
  sid=len(order)+1
  M[typ]=dict(index=300+sid,n='T'+case+'_W%02d_'%sid+nm,cmd=cmd,m=mat,color=color)
  order.append(typ)
 elif M[typ]['cmd']!=cmd:raise ValueError((typ,nm))
 if typ not in cx:cx[typ]=len(W)
 W.append(dict(typ=typ,base=base,p=p,R=R))
def cylkey(k,b,h,L,bot,cen,roundend,p,R,parent):
 put(k,'键'+str(b)+'x'+str(h)+'x'+str(L),['key',b,h,L,bot,cen,roundend],p,R,parent,color='AB6745')
def coupling(typ,pa,O,R,L,d,L2,d2,lx4=False,brake=False):
 # O 处是箱侧半联轴器起始端，+R 沿轴离开减速器。
 assert d in [30,35,55,60]
 gap=4.
 A=L+L2+gap
 rb=76 if lx4 else 62
 pin=12.4 if lx4 else 10.
 w=41 if lx4 else 33
 OD=97.5 if lx4 else 80.
 cnt=8
 coupler='LX4' if lx4 else('LXZ2' if brake else 'LX3')
 for j,(length,diam,RT,op)in enumerate([(L,d,R,O),(L2,d2,flip(R),axial(O,A,R))]):
  bkey,keytop={30:(8,18.3),35:(10,20.8),38:(10,22.3),55:(16,31.8),60:(18,34.4)}[diam]
  mark=(typ+'半联'+str(diam)) if d==d2 else (typ+'半联'+str(j))
  put(mark,coupler+('制动轮端' if brake and not j else'半联轴器')+'孔'+str(diam),['half',diam,length,OD,w,rb,pin,bkey,keytop,brake and j==0],op,RT,pa,color='4C687A')
  # 钢毂定位螺钉抵键，端部销由法兰盲孔限位
  m0=diam/2+({30:3,35:3,38:3,55:4,60:4}[diam])
  hs=diam/2+17-m0
  if not(brake and not j):
   put('压键'+str(diam),'压键紧定螺钉M8长'+str(int(hs)),['lock',hs],add(op,dot((0,m0,-min(24,(length-w)/2)),RT)),RT,pa,color='7B8991')
 for k in range(cnt):
  a=tau*k/cnt
  put(typ+'销','弹性柱销'+coupler,['pin',pin,2*w+gap-7.],add(O,dot((rb*cos(a),rb*sin(a),-(L-w+3.5)),R)),R,pa,'PA66','414E50')
 return axial(O,A,R)
# 上游
if not isB:
 if t=='3':anchor=origin(0,-40);R=Rev
 if isC:anchor=(-257,0,-227);R=Hz
 if t=='8':anchor=origin(0,254);R=Id
 mo=coupling('I','i',anchor,R,82,35 if isC else 30,82,38,brake=t=='8')
 mR=R;parent='i'
else:
 a=J['belt'][1];mo=origin(a,-40);mR=Id;parent='m'
 for j in (0,1):
  pp=(0,a)[j]
  put('belt'+str(j),('大带轮355','主动带轮125')[j],['pulley',j],origin(pp,-80),Id,('i','m')[j],'HT200','677F8B')
  put('vbpl','带轮轴端挡板',['vplate'],origin(pp,-122),Rev,('i','m')[j],color='44626D')
  put('vbbo','带轮轴端沉头螺钉M10',['vbolt'],origin(pp,-122),Id,('i','m')[j],color='65787D')
 for u in [-22.5,-7.5,7.5,22.5]:
  put('vband','A1640带截面包络',['belt',a],origin(0,-80+u),Id,'f','NBR','303E44')
motor='Y132S4' if t=='3'else('Y132M1-6'if t=='8' else 'Y132M2-6')
mw=140 if t=='3' else 178
put('motor',motor+'机座与风罩安装包络',['motor',mw],mo,mR,'f','HT200','396C88')
put('mshaft','电机轴端38x80',['motorend'],mo,mR,parent,'45钢','8D9CA9')
cylkey('mkey',10,8,63 if isB else 70,14,-40,True,mo,mR,parent)
if t=='8':
 for sg in (-1,1):
  put('brake'+str(sg),'鼓式制动瓦'+('上' if sg>0 else '下')+'开闸位置',['brake',sg],anchor,R,'f','HT200','83513C')
# 下一轴及工作机端，联轴器输入对准减速器轴肩
if t!='6':
 ox,ofs,Lc,d0,kl=(0,344,142,60,125)if isB else ((140,364,84,55,70) if isC else(260,254,112,55,100))
 A0=origin(ox,ofs)
 end=coupling('O','o',A0,Id,Lc,d0,Lc,d0,lx4=True)
 Lout=140 if isB else 85 if isC else 110
 elev=23 if isB else 21.5
 cylkey('dkey',18 if isB else 16,11 if isB else 10,kl,elev,-Lout/2,True,end,Id,'o')
 if t in '345':
  D=J['task']['D_mm']
  put('drum','工作卷筒接口直径'+str(int(D)),['drum',int(D),Lout,d0,kl,elev],end,Id,'o','Q235','5B8E8C')
  for off in [66,642]:
   put('drumbase','外置卷筒支承界面',['support',35,67],axial(end,off,Id),Id,'f','HT200','61737A')
 if t=='8':
  jo=J['outer'];a=jo['a'];x=260+a
  length=135 if case=='802'else 150
  G5=origin(260,690);G6=origin(x,690)
  put('auxshaft','开式小轮轴',['auxshaft',690+end[2]],end,Id,'o')
  put('sp5','开式小齿轮'+str(jo['z'][0]),['straight',0],G5,Id,'o','40Cr','B98446')
  put('sp6','开式大齿轮'+str(jo['z'][1]),['straight',1],G6,Id,'d','40Cr','B98446')
  cylkey('key5',18,11,70,23,0,False,G5,Id,'o')
  cylkey('key6',22,14,length-10,33.5,0,False,G6,Id,'d')
  put('spacer5','小齿轮压紧套',['ring',30,35,23],axial(G5,40,Id),Id,'o')
  put('spacer6','大齿轮压紧套',['ring',42.5,48,22],axial(G6,-length/2-22,Id),Id,'d')
  for nn in [0,1]:
   put('supp5','开式小轮轴支承界面',['support',30,61],axial(G5,[-92,86][nn],Id),Id,'f','HT200','61737A')
  D=int(J['task']['D_mm'])
  put('wdrum','绳鼓工作节径'+str(D),['wdrum',D,length],G6,Id,'d','Q235','5A8D8F')
  put('s6tail','绳鼓游动端支承界面',['support',37.5,75],axial(G6,595,Id),Id,'f','HT200','61737A')
  put('s6datum','绳鼓定心基准座',['datum',42.5,-length/2-45],G6,Id,'f','HT200','61737A')
else:
 c=J['chain'];dist=c['a']
 for j in [0,1]:
  x=140+dist*j;R=Id
  put('ch'+str(j),'双排链轮'+str(c['z'][j]),['sprocket',j],origin(x,406.5),R,'d' if j else 'o','45钢','AB7735')
 put('chainpath','双排链内外链板节线包络',['chain',dist],origin(140,406.5),Id,'f','45钢','465563')
 end=origin(140+dist,406.5)
 put('trax','曳引轴及链轮安装段',['traction'],end,Id,'d','45钢','8D9CA9')
 cylkey('trkey',22,14,110,31,0,False,end,Id,'d')
 put('s6tail','曳引轴承界面',['support',40,71],axial(end,136,Id),Id,'f','HT200','61737A')
 put('s6datum','曳引定心基准座',['datum',45,-110],end,Id,'f','HT200','61737A')


 put('压键35','压键紧定螺钉M8长14',['lock',14],(140,31.5,-437.5),Id,'o',color='7B8991')
 put('链轮压键大','大链轮压键紧定螺钉M8长18',['lock',18],(140+dist,45,-449.5),Id,'d',color='7B8991')
