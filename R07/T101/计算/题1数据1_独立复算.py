"""带式运输机 题目1 数据1。Python 3.10+，独立复算，无第三方依赖。
长度mm，转矩N·m，力N，角度内部用rad。出处及选取条件见说明书。"""
from math import *
from pathlib import Path
import json
T=800.;v=0.70;D=300.;hours=300*8*10
nm=1440.;eta=.96*.99**3*.97**2*.99;ew=.96
nw=60000*v/(pi*D);Pe=T*2*pi*nw/60000;Pd0=Pe/ew/eta
ib=315/125/.985; ih=93/23;il=69/22;ir=ih*il;it=ib*ir
n=[nm,nm/ib,nm/ib/ih,nm/it,nm/it]
speed=pi*D*n[-1]/60000;err=(speed/v-1)*100
Pd=Pd0*speed/v
# 使用换算常数的精确值
def torque(p,rpm):return 30000*p/(pi*rpm)
power=[]
for j,(a,b) in enumerate([(1,1),(.96,.99),(.97,.99),(.97,.99),(.99,ew)]):
 pin=(power[-1][2] if j else Pd)*a
 pout=pin*b
 power.append([n[j],pin,pout,torque(pin,n[j]),torque(pout,n[j])])
assert abs(power[-1][-1]-T)<1e-7 and abs(err)<5 and 1.2<=ih/il<=1.3
L0=2*465+pi*440/2+190**2/(4*465)
approx=465+(1640-L0)/2
def lengthV(a):return 2*sqrt(a*a-95**2)+220*pi+190*asin(95/a)
ac=approx
for _ in range(6):ac+=(1640-lengthV(ac))/(2*sqrt(1-(95/ac)**2))
assert abs(lengthV(ac)-1640)<1e-7
phi=asin(95/ac)
alpha=180-2*degrees(phi);u=pi*125*nm/60000
pr=(2.536+.1788)*.93*.99;pc=1.2*Pd;roots=ceil(pc/pr)
F0=500*(2.5-.93)*pc/(.93*roots*u)+.105*u**2;Fp=2*roots*F0*sin(radians(alpha/2))
assert roots<=5 and 400<=ac<=500 and alpha>120
def dms(b):
 d,s=divmod(round(degrees(b)*3600),3600);m,s=divmod(s,60);return f'{d}°{m:02d}′{s:02d}″'
def lerp(x,vals):
 for row,r in zip(vals,vals[1:]):
  a,*A=row;b,*B=r
  if a<=x<=b:return [u+(w-u)*(x-a)/(b-a) for u,w in zip(A,B)]
 raise ValueError(x)
def stage(j,m,z,Z,a,b):
 c=m*(z+Z)/(2*a);beta=acos(c);an=radians(20)
 assert gcd(z,Z)==1 and 8<=degrees(beta)<=15
 at=atan(tan(an)/c);bb=atan(tan(beta)*cos(at))
 ds=[m*q/c for q in (z,Z)]
 da=[d+2*m for d in ds];df=[d-2.5*m for d in ds]
 eps=sum(q*(tan(acos(d*cos(at)/a1))-tan(at)) for q,d,a1 in zip([z,Z],ds,da))/(2*pi)
 eb=b*sin(beta)/(pi*m);ev=eps/cos(bb)**2
 t=power[j][4];ft=2000*t/ds[0];fr=ft*tan(at);fa=ft*tan(beta)
 vel=pi*ds[0]*n[j]/60000
 # 教材式10-17至10-24，综合系数按说明书列明的假设
 ka=1.40 if 1.25*ft/b<100 else 1.20
 KH=1.25*1.08*ka*1.65; KF=1.25*1.08*ka*1.55
 ZH=sqrt(2*cos(bb)/(cos(at)*sin(at)));Ze=1/sqrt(eps) if eb>=1 else sqrt((4-eps)*(1-eb)/3+eb/eps)
 Zb=1/sqrt(c);Ye=.25+.75/ev;Yb=(1-min(eb,1)*degrees(beta)/120)/c**3
 sh=ZH*189.8*Ze*Zb*sqrt(KH*ft/(b*ds[0])*(Z+z)/Z)
 factors=[];sf=[]
 for q in (z,Z):
  zv=q/c**3
  y,s=lerp(zv,[(23,2.69,1.575),(24,2.65,1.58),(25,2.62,1.59),(26,2.60,1.595),(70,2.24,1.75),(80,2.22,1.77),(100,2.18,1.79),(150,2.14,1.83)])
  factors.append([zv,y,s]);sf.append(KF*ft/(b*m)*y*s*Ye*Yb)
 return dict(m=m,z=[z,Z],a=a,b=b,beta=dms(beta),at=degrees(at),bb=degrees(bb),ds=ds,da=da,df=df,eps=eps,eb=eb,ev=ev,
             ft=ft,fr=fr,fa=fa,v=vel,N=[60*hours*n[k] for k in (j,j+1)],KH=KH,KF=KF,ZH=ZH,Ze=Ze,Zb=Zb,Ye=Ye,Yb=Yb,sh=sh,sf=sf,factors=factors)
h=stage(1,2,23,93,120,48);l=stage(2,3,22,69,140,70)
# 取整后的保守预估值，要求齿根也有适当硬化
limH=1100*.90/1.05;limF=650*.85/1.50
for g in (h,l):assert g['sh']<limH and max(g['sf'])<limF
oil=h['da'][1]/2-2.25*h['m']
imm=[g['da'][1]/2-oil for g in (h,l)]
gap=140-h['da'][1]/2-68/2
assert 155-oil>50 and imm[1]<l['ds'][1]/12 and gap>0
# 中间轴受力，x向右，y沿轴从A到B，z向上。切向力同向；Fa在节点处附加绕Z力偶。
L=214;C=62;E=140
def statics(s=1):
 fx=[h['fr'],-l['fr']];fz=[s*h['ft'],s*l['ft']]
 fy=[s*h['fa'],-s*l['fa']]
 moments=[-fy[0]*h['ds'][1]/2,fy[1]*l['ds'][0]/2]
 bx=(sum(moments)-C*fx[0]-E*fx[1])/L;ax=-sum(fx)-bx
 bz=-(C*fz[0]+E*fz[1])/L;az=-sum(fz)-bz
 reactions=[ax,bx,az,bz,-sum(fy)]
 # 正负取使简支梁左侧反力贡献为 R*y，结果为N·m
 def bending(y,right):
  mx=ax*y;mz=az*y
  for i,Y in enumerate([C,E]):
   if y>Y or (y==Y and right):mx+=fx[i]*(y-Y)+moments[i];mz+=fz[i]*(y-Y)
  return mx/1000,mz/1000,hypot(mx,mz)/1000
 vals=[]
 for y,r,d,key in [(0,0,45,0),(39,0,45,0),(62,0,50,1),(62,1,50,1),(86,0,50,1),(96,0,52,0),(102.5,0,52,0),(140,0,l['df'][0],0),(140,1,l['df'][0],0),(177.5,0,54,0),(201.5,0,45,0),(214,0,45,0)]:
  a,b,m=bending(y,r);t=power[2][3] if C<=y<=E else 0
  W=pi*d**3/32-(14*5.5*(d-5.5)**2/(2*d) if key else 0)
  sig=hypot(m,.6*t)*1000/W
  vals.append([y,a,b,m,d,W,sig])
 assert vals[-1][3]<1e-7 and max(row[-1] for row in vals)<70
 rs=[hypot(ax,az),hypot(bx,bz)];fa=abs(sum(fy))
 e,Y=lerp(fa/31800,[(.025,.22,2),(.04,.24,1.8),(.07,.27,1.6)])
 P=[1.2*(rs[0] if fa/rs[0]<=e else .56*rs[0]+Y*fa),1.2*rs[1]]
 life=[1e6/(60*n[2])*(52800/p)**3 for p in P]
 return dict(R=reactions,forces=[fx,fy,fz],M=moments,vals=vals,rs=rs,e=e,Y=Y,P=P,life=life)
mid=statics();rev=statics(-1)
assert min(mid['life'])>hours
keys=[]
for name,d,b,k,length,tip,t,allow in [('电机带轮',38,10,8,63,10,power[0][3],100),('大带轮',30,8,7,56,8,power[1][3],100),('齿轮2',50,14,9,45,0,power[2][3],100),('齿轮4',65,18,11,63,0,power[3][3],100),('联轴器',55,16,10,100,16,power[3][4],100)]:
 stress=4000*t/(k*d*(length-tip));keys.append([name,d,b,k,length,length-tip,t,stress,allow]);assert stress<allow
dmin=[110*(power[i][1]/n[i])**(1/3)*1.07 for i in (1,2,3)]
assert all(a<=b for a,b in zip(dmin,[30,45,55]))
ir0=nm/nw/ib;ih0=sqrt(1.29*ir0);il0=ir0/ih0
errors=[100*(1-ih/ih0),100*(1-il/il0)]
assert max(map(abs,errors))<=5 and round(23*ih0)==93 and round(22*il0)==69
dn=[d*n[i+1] for i,d in enumerate([35,45,60])]
assert max(dn)<160000 and max(h['v'],l['v'])<12
assert 1.5*power[3][4]<2500 and n[3]<3870
data=dict(dn=dn,pre_ratios=[ih0,il0],errors=errors,eta=eta,nw=nw,Pd0=Pd0,Pd=Pd,ib=ib,it=it,ir=ir,power=power,speed=speed,err=err,belt=[L0,ac,alpha,u,pr,pc,roots,F0,Fp],h=h,l=l,oil=oil,imm=imm,gap=gap,mid=mid,reverse=rev,keys=keys,dmin=dmin)
data.update(task={'T_Nm':T,'v_mps':v,'D_mm':D,'work_h':hours,'motor_rpm':nm,'eta_work':ew,'eta_drive':eta},
 limits={'contact_MPa':limH,'bending_MPa':limF,'shaft_MPa':70,'speed_pct':5,'contact_KH_low':l['KH']*(limH/l['sh'])**2},
 oil_depth_mm=155-oil,cap_gap_mm=[120-104/2-122/2,140-122/2-152/2],
 coupling_Nm=1.5*power[3][4],power_if_T_at_input_kW=Pd0*ew,
 no_slip_at_sync_mps=pi*D*1500/(60000*ir*315/125))
assert 0 < min(data['cap_gap_mm'])

# 扩展校核。右手系 x 为三轴排列方向，s 自 A 端指向 B 端，h 向上。
mh=360.;mx=sqrt(ac*ac-mh*mh);theta=atan2(mh,mx)
def support(i,sign=1,weight=0,band_err=0):
 """按课内名义力和可选附加载荷估算。weight=(N,作用点s)的数组。"""
 code,Cr,C0=[(6307,33400,19200),(6309,52800,31800),(6312,81800,51800)][i]
 f=[] # s, fx, fs, fh, x偏心。齿面轴向分量折算附加力偶为x*fs
 if i==0:
  f=[[-75,Fp*cos(theta)-band_err*sin(theta),0,Fp*sin(theta)+band_err*cos(theta),0],
     [62,-h['fr'],-sign*h['fa'],-sign*h['ft'],h['ds'][0]/2]]
 if i==1:
  f=[[62,h['fr'],sign*h['fa'],sign*h['ft'],-h['ds'][1]/2],
     [140,-l['fr'],-sign*l['fa'],sign*l['ft'],l['ds'][0]/2]]
 if i==2:
  f=[[140,l['fr'],sign*l['fa'],-sign*l['ft'],-l['ds'][1]/2]]
 if weight:
  for g,s in weight:f.append([s,0,0,-g,0])
 Bx=sum(fs*x-fx*s for s,fx,fs,fh,x in f)/214;Ax=-sum(q[1]for q in f)-Bx
 Bh=-sum(s*fh for s,fx,fs,fh,x in f)/214;Ah=-sum(q[3]for q in f)-Bh
 As=-sum(q[2]for q in f)
 a=hypot(Ax,Ah);b=hypot(Bx,Bh)
 rel=abs(As)/C0
 e0,y0=lerp(max(.025,rel),[(.025,.22,2),(.04,.24,1.8),(.07,.27,1.6),(.13,.31,1.4),(.25,.37,1.2),(.50,.44,1)])
 x,y=(1,0)if abs(As)<=a*e0 else (.56,y0)
 P=[1.2*(x*a+y*abs(As)),1.2*b];life=[1e6/(60*n[i+1])*(Cr/p)**3 for p in P]
 stat=[max(a,.6*a+.5*abs(As)),b]
 stations=[[(0,35,0,0),(35.5,35,0,0),(62,h['df'][0],0,0),(88.5,40,0,0),(190.5,40,0,0),(203.5,35,0,0),(-40,30,0,0),(-47,30,8,4)],
 [(0,45,0,0),(39,45,0,0),(62,50,14,5.5),(86,50,14,5.5),(96,52,0,0),(102.5,52,0,0),(140,l['df'][0],0,0),(177.5,54,0,0),(201.5,45,0,0)],
 [(0,60,0,0),(35,60,0,0),(95,68,0,0),(105,65,0,0),(140,65,18,7),(171.6,65,18,7),(173,60.8,0,0),(178,60.8,0,0),(197.5,60,0,0),(214,60,0,0),(254,55,0,0),(259,55,16,6),(309,55,16,6)]][i]
 curve=[]
 for s,d,kw,depth in stations:
  for right in (False,True):
   m1=Ax*max(0,s)+Bx*max(0,s-214)
   m2=Ah*max(0,s)+Bh*max(0,s-214)
   for j,fx,fs,fh,arm in f:
    if j<s or (j==s and right):
     m1+=fx*(s-j)+fs*arm;m2+=fh*(s-j)
   Tspan=[(-75,62),(62,140),(140,309)][i]
   torqueNm=power[i+1][3] if Tspan[0]<=s<=Tspan[1] else 0
   W=pi*d**3/32-kw*depth*(d-depth)**2/(2*d)
   stress=hypot(hypot(m1,m2),.6*torqueNm*1000)/W
   curve.append([s,int(right),d,m1/1000,m2/1000,hypot(m1,m2)/1000,torqueNm,W,stress])
 return dict(code=code,C=Cr,C0=C0,loads=f,reactions=[Ax,Bx,Ah,Bh,As],radial=[a,b],rel=rel,e=e0,X=x,Y=y,P=P,Lh=life,P0=stat,static_sf=C0/max(stat),both_sides=curve,critical=max(curve,key=lambda z:z[-1]))
br=[support(i)for i in range(3)]
assert all(abs(a-b)<1e-6 for a,b in zip(br[1]['Lh'],mid['life']))
assert all(min(r['Lh'])>hours and r['critical'][-1]<70 for r in br)
# 自重补充灵敏度工况，从 SW 模型分组后取整。从动带轮组按 190 N，输出半联轴器组按 130 N。
wsets=[[(190,-75),(36,82)],[(58,112),(60,62)],[(110,149),(118,140),(130,330)]]
perturb=1000*pc/u*sin(phi)
adverse=[[support(i,d,q,bi*perturb)for d in (1,-1)for bi in ((1,-1) if i==0 else (0,))]for i,q in enumerate(wsets)]
limits=[dict(minLh=min(min(b['Lh'])for b in seq),maxStress=max(b['critical'][-1]for b in seq),minStatic=min(b['static_sf']for b in seq)) for seq in adverse]
# 普通平键。T11A 表 6-2 按 0.5h；H2 表 5.3-2 另按 0.4h 比较。
# 下面的名义侧面模型是有边缘减薄的灵敏度复算，不代替手册。键工作面视为平面。
seatchecks=[]
for row,t1 in zip(keys,[5.,4.,5.5,7.,6.]):
 label,d,b,H,Lk,Le,Tr,sc,allow=row
 rlo=sqrt((d/2)**2-(b/2)**2)
 rhi=sqrt((d/2)**2-((b-.05)/2)**2)
 ell=Le-(2 if Lk==Le else 1)
 def side_pressure(ri,ro):return 2*Tr*1000/(ell*(ro**2-ri**2))
 # 对槽底深度、键高分别预留 0.20、0.11，槽口去毛刺径向不超过 0.10。
 relief=.45 if b>=10 else .32
 hub=side_pressure(rhi+.10,d/2+H-t1-relief-.31)
 shaft=side_pressure(d/2-t1+relief,rlo-.10)
 stress40=1.25*sc
 # 对比试算，名义尺寸但键边 0.60，槽口 0.40，方头键端部各减 1。
 loose=2*Tr*1000/((Le-(2 if Lk==Le else 0))*((rlo-.40)**2-(d/2-t1+.60)**2))
 seatchecks.append(dict(part=label,t=t1,l=ell,edge=relief,k04_MPa=stress40,shaft_MPa=shaft,hub_MPa=hub,abuse_shaft_MPa=loose))
 assert max(shaft,hub,stress40)<100
data['key_faces']=seatchecks
def inverseBelt(H=360):
 return [(x,hypot(x,H),lengthV(hypot(x,H)))for x in (243,mx,346)]
def sheaveLoad(v0):
 dp=2*pi*.15*v0/60
 return dp
def contact(g):
 # 中心距取整后两端无变位。公法线长度为法向齿厚减薄后的名义值。
 out=[]
 for n0 in g['z']:
  at=radians(g['at']);an=pi/9
  beta=acos(g['m']*sum(g['z'])/(2*g['a']))
  k=floor(n0*(tan(at)-at)/(tan(an)-an)/9+1)
  wk=g['m']*cos(an)*(pi*(k-.5)+n0*(tan(at)-at))-.14*cos(beta)*cos(an)
  out.append([n0,k,wk])
 return out
def checkWide(g):
 return g['eps']+g['eb']
margins=dict(adjustment=inverseBelt(),L_exact=lengthV(ac),theta_deg=degrees(theta),centres=[mx,mh],alpha_deg=alpha,
 centre_target=[ac-1640*.015,ac+1640*.02],motor_torque=torque(5.5,1440),operating_torque=power[0][3],ratio_order=ih/il,
 value_if_sync_slip=pi*.300*1500/it/60,value_if_rated_noslip=pi*.300*1440/(ir*315/125)/60,load_ratio=Pd0/5.5,
 formula_centre=approx,W_gears=[contact(g) for g in [h,l]],sum_eps=[checkWide(g)for g in [h,l]],oil_bottom=155-oil,
 oil_window=-94,oil_ref=-oil,roller_pull=T/(D/2000),Fa_residual=mid['R'][-1])
assert margins['adjustment'][0][1]<margins['centre_target'][0] and margins['adjustment'][-1][1]>margins['centre_target'][1]
data.update(supplement=dict(bearings=br,sensitivity=limits,weighted_loads=wsets,perturb=perturb,cases=adverse,design=margins))


if __name__=='__main__':
 path=Path(__file__).with_name('复算结果.json')
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 for name,val in data.items():
  print(name,val if name not in ("mid","reverse","h","l","supplement")else "...")
