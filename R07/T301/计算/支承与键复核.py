"""补充校核，运行前在同目录运行 calc.py。长度 mm，力 N，转矩 N·m。
径向简支模型，前端定位，C 类输入轴从锥顶向外计 s，定位端取 s=220。
基准解忽略重力。附加解在齿面力之外把主要转件质量换算为集中力。
轴以弯扭合成名义应力筛查，未含应力集中与刚度有限元。"""
from math import *
from pathlib import Path
import json
def factors(r):
 tbl=[(.025,.22,2.),(.040,.24,1.8),(.07,.27,1.6),(.13,.31,1.4),(.25,.37,1.2),(.50,.44,1.)]
 r=max(r,tbl[0][0])
 for (a,b,c),(x,y,z) in zip(tbl,tbl[1:]):
  if a<=r<=x:
   f=(r-a)/(x-a)
   return b+f*(y-b),c+f*(z-c)
 raise ValueError(r)
def solve(G,D):
 i=G['case'];kind=i[0];a=kind in '38';b=kind=='4';c=kind in '56';w=kind=='8'
 h=D['h'];l=D['l'];P=D['power'];span=G['station'];hs=D['task']['work_h']
 assert D['case']=='T'+i and abs(D['err'])<=5
 M=G['m'];s=-1 if w else 1
 fp=1.2 if kind in '34' else 1.25 if c else 1.5
 z1,z2,z3,z4=*h['z'],*l['z']
 assert abs(P[1][0]*z1/z2-P[2][0])<1e-5 and abs(P[2][0]*z3/z4-P[3][0])<1e-5
 # (s, Fx, Fh, 附加力偶N·mm)。当 C 类输入用局部坐标，力偶方向折为同一正号。
 y1,y2=(62,140)if a else (60,208) if b else (227+h['dm'][0]/2,73)
 yp=y1 if not c else h['dm'][1]/2
 N=D['mid'];nt=[y1,y2]if not c else [y2,y1]
 loads=[[(yp,-h['fr'],-s*h['ft'],-s*h['fa']*(h['dm' if c else 'ds'][0]/2))],
   [(t,x,y,m)for t,x,y,m in zip(nt,N['forces'][0],N['forces'][2],N['M'])],
   [(y2,l['fr']*(-1 if b else 1),s*l['ft']*(1 if b else -1),s*l['fa']*l['ds'][1]/2*(1 if b else -1))]]
 if b:loads[0].append((-80,D['belt'][-1],0,0))
 if kind=='6':loads[2].append((406.5,D['chain']['Fp'],0,0))
 F=[h['fa'],abs(N['R'][4]),l['fa']]
 xin,xout=((-81,310) if kind=='3' else (295,310)if w else (-80,415)if b else (298,406.5))
 auxiliary=[[(yp if not c else 166,M[0]),(xin,G['mi'])],[(y2,M[1]),(y1,M[3])],[((span[2][0]+span[2][1])/2,M[2]),(y2,M[4]),(xout,G['mo'])]]
 def shaft(j,grav,other=False):
  cd,d0,d1,width,Cr,C0=G['bearings'][j];speed=P[j+1][0]
  A,B=span[j];L=B-A
  lf=loads[j].copy()
  if other:lf=[(p,x,-v,-u)for p,x,v,u in lf]
  if grav:lf.extend((y,0,-m*9.81,0)for y,m in auxiliary[j])
  bx=sum(m-(y-A)*x for y,x,v,m in lf)/L
  ax=-bx-sum(x for y,x,v,m in lf)
  bh=-sum((y-A)*v for y,x,v,m in lf)/L
  ah=-bh-sum(v for y,x,v,m in lf)
  if j==1 and not grav and not other:assert max(abs(p-q)for p,q in zip(N['R'],[ax,bx,ah,bh]))<1e-6
  ext=lf+[(A,ax,ah,0),(B,bx,bh,0)]
  eq=[sum(q[1]for q in ext),sum(q[2]for q in ext),sum((y-A)*x-m for y,x,v,m in ext),sum((y-A)*v for y,x,v,m in ext)]
  assert max(map(abs,eq))<1e-6
  fr=[hypot(ax,ah),hypot(bx,bh)];fa=F[j]
  e,Y=factors(fa/C0);fix=int(c and j==0)
  pa=[];stat=[];life=[]
  for k,q in enumerate(fr):
   va=fa if k==fix else 0.
   pp=fp*max(q,.56*q+Y*va if va>q*e else q)
   pa.append(pp);stat.append(max(q,.60*q+.5*va))
   life.append(1e6/(60*speed)*(Cr/pp)**3)
  # 齿根截面以齿根圆直径代，不把齿顶直径用作危险轴径；锥齿轮小端取缩小后的齿根圆。
  sections=[list(v)for v in G['shafts'][j]]
  if j<2:
   pitch=[yp,y2][j]
   fd=[h,l][j]['df'][0]
   for g in sections:
    if g[0]<pitch<g[1]:g[2]=fd if not(c and j==0)else min(g[2],fd*(1-h['b']/h['R']))
  tx=sorted([(xin,yp),(y1,y2),(y2,xout)][j])
  all_t=[q[0]for q in ext]+tx
  # 危险截面。端面肩两侧、力/力偶两侧以及键槽端点。
  keyset=[G['keys'][k]for k in [[0],[1],[2,3]][j]]
  for _,t,bb,hh,ll,z,rr in keyset:all_t.extend([t-ll/2,t+ll/2])
  rows=[]
  for y0,y1_,dia in sections:
   for z in sorted({y0,y1_}|{t for t in all_t if y0<t<y1_}):
    for side in (-1,1):
     sig=z+1e-7*side
     if not y0<sig<y1_:continue
     W=pi*dia**3/32
     for _,t,bb,hh,ll,bot,rr in keyset:
      if t-ll/2<=sig<=t+ll/2:
       deep=dia/2-bot
       assert 0<deep<=11,(i,j,dia,t,z,deep)
       W-=bb*deep*(dia-deep)**2/(2*dia)
     mx=sum((z-t)*x+m for t,x,v,m in ext if t<sig)
     mv=sum((z-t)*v for t,x,v,m in ext if t<sig)
     mt=P[j+1][3] if tx[0]<sig<tx[1]else 0
     mm=hypot(mx,mv)/1000
     st=1000*hypot(mm,.6*mt)/W
     rows.append([z,side,dia,W,mx/1000,mv/1000,mm,mt,st])
  critical=max(rows,key=lambda x:x[-1])
  return dict(code=cd,span=[A,B],speed=speed,loads=lf,rx=[ax,bx],rz=[ah,bh],Fa=fa,radial=fr,fix=fix,e=e,Y=Y,fp=fp,Cr=Cr,C0=C0,P=pa,life=life,stat=stat,S0=C0/max(stat),residual=eq,critical=critical,points=rows)
 br=[shaft(j,False)for j in range(3)]
 ad=[shaft(j,True)for j in range(3)]
 alt=[shaft(j,True,True)for j in range(3)]if not c else []
 faces=[]
 for label,d,wid,H,Lk,Le,Tr,sc,allow in D['keys']:
  t1={8:4.,10:5.,14:5.5,16:6.,18:7.,20:7.5,22:9.}[wid]
  # 图样标注的深度以理论圆柱最高点为起点。侧压按有效接触矩，对实际半径积分。
  rlo=sqrt((d/2)**2-(wid/2)**2);rhi=sqrt((d/2)**2-((wid-.05)/2)**2)
  ell=Le-(2 if Lk==Le else 1)
  def pressure(ri,ro):return 2*Tr*1000/(ell*(ro**2-ri**2))
  relief=.45 if wid>=10 else .32
  hub=pressure(rhi+.10,d/2+H-t1-relief-.31)
  sh=pressure(d/2-t1+relief,rlo-.10)
  tau=2000*Tr/(d*ell*wid)
  faces.append([label,t1,ell,relief,sh,hub,allow,tau])
  assert max(sh,hub,sc)<allow and tau<60
  if b and label=='联轴器':
   faces.append(['卷筒端',t1,ell,relief,sh,hub,allow,tau])
 print('轴承最短寿命 h', [round(min(q['life']))for q in ad],'名义弯扭应力 MPa',[round(q['critical'][-1],2)for q in ad],'侧压峰值',round(max(max(q[4:6])for q in faces),2))
 for q in br+ad:
  assert q['S0']>1.5 and q['critical'][-1]<70 and min(q['life'])>=hs,(i,q['code'],q['critical'],q['life'])
 return dict(case=i,weights=auxiliary,base=br,with_mass=ad,flip=alt,keys=faces)
if __name__=='__main__':
 p=Path(__file__).resolve().parent
 read=lambda n:json.loads((p/(n+'.json')).read_text(encoding='utf-8-sig'))
 r=solve(read('几何与质量'),read('复算结果'))
 (p/'补充结果.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf8')

