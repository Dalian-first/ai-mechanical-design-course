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
ac=465+(1640-L0)/2
alpha=180-57.3*190/ac;u=pi*125*nm/60000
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
for name,d,b,k,length,tip,t,allow in [('电机带轮',38,10,8,63,10,power[0][3],50),('大带轮',30,8,7,56,8,power[1][3],50),('齿轮2',50,14,9,45,0,power[2][3],100),('齿轮4',65,18,11,63,0,power[3][3],100),('联轴器',55,16,10,100,16,power[3][4],100)]:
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
if __name__=='__main__':
 path=Path(__file__).with_name('复算结果.json')
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 for name,val in data.items():
  print(name,val if name!='reverse' else val['life'])
