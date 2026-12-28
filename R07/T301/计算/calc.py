"""带式运输机 题目3 数据1。Python 3.10+，独立复算，无第三方依赖。
长度mm，转矩N·m，力N，角度内部用rad。出处及选取条件见说明书。"""
from math import *
from pathlib import Path
import json
F=2000.;v=2.30;D=330.;hours=300*8*8
T=F*D/2000;nm=1440.;eta=.99**5*.98**2;ew=.96
nw=60000*v/(pi*D);Pe=F*v/1000;Pd0=Pe/ew/eta
ih=91/25;il=68/23;ir=ih*il;it=ir
n=[nm,nm,nm/ih,nm/it,nm/it]
speed=pi*D*n[-1]/60000;err=(speed/v-1)*100
Pd=Pd0*speed/v
# 使用换算常数的精确值
def torque(p,rpm):return 30000*p/(pi*rpm)
power=[]
for j,(a,b) in enumerate([(1,1),(.99,.99),(.98,.99),(.98,.99),(.99,ew)]):
 pin=(power[-1][2] if j else Pd)*a
 pout=pin*b
 power.append([n[j],pin,pout,torque(pin,n[j]),torque(pout,n[j])])
assert abs(power[-1][-1]-T)<1e-7 and abs(err)<5 and 1.2<=ih/il<=1.3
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
 KH=1.25*1.15*ka*1.65; KF=1.25*1.15*ka*1.55
 ZH=sqrt(2*cos(bb)/(cos(at)*sin(at)));Ze=1/sqrt(eps) if eb>=1 else sqrt((4-eps)*(1-eb)/3+eb/eps)
 Zb=1/sqrt(c);Ye=.25+.75/ev;Yb=(1-min(eb,1)*degrees(beta)/120)/c**3
 sh=ZH*189.8*Ze*Zb*sqrt(KH*ft/(b*ds[0])*(Z+z)/Z)
 factors=[];sf=[]
 for q in (z,Z):
  zv=q/c**3
  y,s=lerp(zv,[(23,2.69,1.575),(24,2.65,1.58),(25,2.62,1.59),(26,2.60,1.595),(27,2.57,1.60),(28,2.55,1.61),(70,2.24,1.75),(80,2.22,1.77),(100,2.18,1.79),(150,2.14,1.83)])
  factors.append([zv,y,s]);sf.append(KF*ft/(b*m)*y*s*Ye*Yb)
 return dict(m=m,z=[z,Z],a=a,b=b,beta=dms(beta),at=degrees(at),bb=degrees(bb),ds=ds,da=da,df=df,eps=eps,eb=eb,ev=ev,
             ft=ft,fr=fr,fa=fa,v=vel,N=[60*hours*n[k] for k in (j,j+1)],KH=KH,KF=KF,ZH=ZH,Ze=Ze,Zb=Zb,Ye=Ye,Yb=Yb,sh=sh,sf=sf,factors=factors)
h=stage(1,2,25,91,120,48);l=stage(2,3,23,68,140,70)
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
 for y,r,d,key in [(0,0,45,0),(39,0,45,0),(62,0,50,1),(62,1,50,1),(84.5,0,50,1),(96,0,52,0),(102.5,0,52,0),(140,0,l['df'][0],0),(140,1,l['df'][0],0),(177.5,0,54,0),(201.5,0,45,0),(214,0,45,0)]:
  a,b,m=bending(y,r);t=power[2][3] if C<y<E or y==C and r or y==E and not r else 0
  W=pi*d**3/32-(14*5.5*(d-5.5)**2/(2*d) if key else 0)
  sig=hypot(m,.6*t)*1000/W
  vals.append([y,a,b,m,d,W,sig])
 assert vals[-1][3]<1e-7 and max(row[-1] for row in vals)<70
 rs=[hypot(ax,az),hypot(bx,bz)];fa=abs(sum(fy))
 e,Y=lerp(max(.014,fa/31800),[(.014,.19,2.3),(.028,.22,1.99),(.056,.26,1.71)])
 P=[1.2*(rs[0] if fa/rs[0]<=e else .56*rs[0]+Y*fa),1.2*rs[1]]
 life=[1e6/(60*n[2])*(52800/p)**3 for p in P]
 return dict(R=reactions,forces=[fx,fy,fz],M=moments,vals=vals,rs=rs,e=e,Y=Y,P=P,life=life)
mid=statics();rev=statics(-1)
assert min(mid['life'])>hours
keys=[]
for name,d,b,k,length,tip,t,allow in [('电机端',38,10,8,70,10,power[0][3],100),('Ⅰ轴伸',30,8,7,56,8,power[1][3],100),('齿轮2',50,14,9,45,0,power[2][3],100),('齿轮4',65,18,11,63,0,power[3][3],100),('Ⅲ轴伸',55,16,10,100,16,power[3][4],100),('卷筒端',55,16,10,100,16,power[4][3],100)]:
 stress=4000*t/(k*d*(length-tip));keys.append([name,d,b,k,length,length-tip,t,stress,allow]);assert stress<allow
dmin=[110*(power[i][1]/n[i])**(1/3)*1.07 for i in (1,2,3)]
assert all(a<=b for a,b in zip(dmin,[30,45,55]))
ir0=nm/nw;ih0=sqrt(1.23*ir0);il0=ir0/ih0
errors=[100*(1-ih/ih0),100*(1-il/il0)]
assert max(map(abs,errors))<=5
dn=[d*n[i+1] for i,d in enumerate([35,45,60])]
assert max(dn)<160000 and max(h['v'],l['v'])<12
assert 1.5*power[3][4]<2500 and n[3]<3870
data=dict(dn=dn,pre_ratios=[ih0,il0],errors=errors,eta=eta,nw=nw,Pd0=Pd0,Pd=Pd,it=it,ir=ir,power=power,speed=speed,err=err,h=h,l=l,oil=oil,imm=imm,gap=gap,mid=mid,reverse=rev,keys=keys,dmin=dmin)
data.update(task={'F_N':F,'T_Nm':T,'v_mps':v,'D_mm':D,'work_h':hours,'motor_rpm':nm,'eta_work':ew,'eta_drive':eta},
 limits={'contact_MPa':limH,'bending_MPa':limF,'shaft_MPa':70,'speed_pct':5,'contact_KH_low':l['KH']*(limH/l['sh'])**2},
 oil_depth_mm=155-oil,cap_gap_mm=[120-104/2-122/2,140-122/2-152/2],
 coupling_Nm=1.5*power[3][4],input_coupling_Nm=1.5*power[0][4],
 no_slip_at_sync_mps=pi*D*1500/(60000*ir))
assert 0 < min(data['cap_gap_mm'])
def support(i,pos,fx,fz,M,Fa,cr,c0):
 bx=(M-pos*fx)/L;bz=-pos*fz/L
 fr=[hypot(-fx-bx,-fz-bz),hypot(bx,bz)]
 e,Y=lerp(max(.014,Fa/c0),[(.014,.19,2.3),(.028,.22,1.99),(.056,.26,1.71),(.084,.28,1.55)])
 P=[1.2*(fr[0] if Fa/fr[0]<=e else .56*fr[0]+Y*Fa),1.2*fr[1]]
 life=[1e6/(60*n[i])*(cr/p)**3 for p in P]
 assert min(life)>hours
 return dict(Fr=fr,Fa=Fa,e=e,Y=Y,P=P,life=life)
data['shaftI']=support(1,C,-h['fr'],-h['ft'],-h['ds'][0]/2*h['fa'],h['fa'],33400,19200)
data['shaftIII']=support(3,E,l['fr'],-l['ft'],-l['ds'][1]/2*l['fa'],l['fa'],81800,51800)
data.update(effective_kW=Pe,rated_Nm=torque(5.5,nm),rpm_limits=[nm*v*q/speed for q in (.95,1.05)])
assert Pd0<5.5 and Pd<5.5 and data['no_slip_at_sync_mps']<v*1.05
data.update(case='T301',revision='R05')
if __name__=='__main__':
 path=Path(__file__).with_name('复算结果.json')
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 print(data['case'],path.name,'所需功率 %.5f kW，实速 %.6f，误差 %+.4f%%'%(Pd,speed,err))
