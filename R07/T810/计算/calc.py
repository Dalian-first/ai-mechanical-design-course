"""题目8 数据10 电动卷扬机，运行本文件即可在同目录生成复算结果。Python 3.10+，仅标准库。
功率kW，长度mm，力N，转速r/min，绳速m/min，齿轮节线速度m/s，转矩N·m，角度内部rad。
课件依据和各试取值详见说明书。程序针对这一组规格，不用于其他负载的直接选型。"""
from math import *
from pathlib import Path
import json
F=13000.;v=14.;D=220.;days=300;hours=10*days*2*8*.15
T=F*D/2000;Pe=F*v/60000
nm=960.;eta=.99**6*.98**2*.95;ew=.97
nw=1000*v/(pi*D);Pd0=Pe/ew/eta
ih=93/23;il=69/22;ir=ih*il;io=88/23;it=ir*io
n=[nm,nm,nm/ih,nm/ir,nm/ir,nm/it]
speed=pi*D*n[-1]/1000;err=(speed/v-1)*100;Pd=Pd0*speed/v
def torque(p,rpm):return 30000*p/(pi*rpm)
power=[]
# 轴：电动机、Ⅰ、Ⅱ、Ⅲ、独立开式小轮轴Ⅳ、卷筒Ⅴ。卷筒支承损失包含于工作机效率
for j,(a,b) in enumerate([(1,1),(.99,.99),(.98,.99),(.98,.99),(.99,.99),(.95,ew)]):
 pin=(power[-1][2] if j else Pd)*a
 pout=pin*b
 power.append([n[j],pin,pout,torque(pin,n[j]),torque(pout,n[j])])
assert abs(power[-1][-1]-T)<1e-7 and abs(err)<5 and 1.2<=ih/il<=1.3
def outer():
 z,Z=23,88;m=5.;b=60.;a=radians(20);d=[z*m,Z*m];da=[q+2*m for q in d];df=[q-2.5*m for q in d]
 eps=sum(q*(tan(acos(Di*cos(a)/Dia))-tan(a)) for q,Di,Dia in zip((z,Z),d,da))/(2*pi)
 ye=.25+.75/eps;T4=power[4][4];ft=2000*T4/d[0];fr=ft*tan(a)
 Y=[(2.69,1.575),(2.204,1.778)]
 # 优先按开式级齿根弯曲设计，其余参数据教材、课件与结构初估
 KF=1.5*1.08*1.20*1.20;KH=1.5*1.08*1.20*1.25
 allow=500*.85/1.6;shlim=1050*.90/1.10
 m0=(2000*KF*T4*ye*max(x*y for x,y in Y)/(.5*z*z*allow))**(1/3)
 sf=[KF*ft*x*y*ye/(b*m) for x,y in Y]
 sh=189.8*sqrt(2/(sin(a)*cos(a)))*sqrt((4-eps)/3)*sqrt(KH*ft*(Z+z)/(b*d[0]*Z))
 assert m0*1.1<m and max(sf)<allow and sh<shlim and gcd(z,Z)==1
 return dict(z=[z,Z],m=m,a=sum(d)/2,b=[65,60],d=d,da=da,df=df,N=[60*hours*k for k in n[-2:]],eps=eps,ye=ye,KF=KF,KH=KH,T4=T4,ft=ft,fr=fr,Y=Y,m0=m0,sf=sf,sh=sh,allow=allow,shlim=shlim,v=pi*d[0]*n[4]/60000)
open_set=outer()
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
 ka=1.40 if 1.50*ft/b<100 else 1.20
 KH=1.50*1.10*ka*1.65; KF=1.50*1.10*ka*1.55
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
def statics(s=-1):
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
 for y,r,d,key in [(0,0,45,0),(39,0,45,0),(39.5,0,50,1),(62,0,50,1),(62,1,50,1),(84.5,0,50,1),(86,0,50,0),(96,0,52,0),(102.5,0,52,0),(140,0,l['df'][0],0),(140,1,l['df'][0],0),(177.5,0,54,0),(201.5,0,45,0),(214,0,45,0)]:
  a,b,m=bending(y,r);t=power[2][3] if (C<y<E or y==C and r or y==E and not r) else 0
  W=pi*d**3/32-(14*5.5*(d-5.5)**2/(2*d) if key else 0)
  sig=hypot(m,.6*t)*1000/W
  vals.append([y,a,b,m,d,W,sig])
 assert vals[-1][3]<1e-7 and max(row[-1] for row in vals)<70
 rs=[hypot(ax,az),hypot(bx,bz)];fa=abs(sum(fy))
 e,Y=lerp(fa/31800,[(.014,.19,2.30),(.028,.22,1.99),(.056,.26,1.71)])
 P=[1.5*(rs[0] if fa/rs[0]<=e else .56*rs[0]+Y*fa),1.5*rs[1]]
 life=[1e6/(60*n[2])*(52800/p)**3 for p in P]
 return dict(R=reactions,forces=[fx,fy,fz],M=moments,vals=vals,rs=rs,e=e,Y=Y,P=P,life=life)
mid=statics();rev=statics(1)
assert min(mid['life'])>hours
keys=[]
for name,d,b,k,length,tip,t in [('电机端',38,10,8,70,10,power[0][3]),('Ⅰ轴伸',30,8,7,70,8,power[1][3]),('齿轮2',50,14,9,45,0,power[2][3]),('齿轮4',65,18,11,63,0,power[3][3]),('Ⅲ轴伸',55,16,10,100,16,power[3][4]),('Ⅳ轴伸',55,16,10,100,16,power[4][3]),('齿轮5',60,18,11,70,0,power[4][4]),('齿轮6',85,22,14,140,0,power[5][3])]:
 stress=4000*t/(k*d*(length-tip));keys.append([name,d,b,k,length,length-tip,t,stress,75]);assert stress<75
dmin=[110*(power[i][1]/n[i])**(1/3)*1.07 for i in (1,2,3,4,5)]
assert all(a<=b for a,b in zip(dmin,[30,45,55,55,85]))
ir0=nm/nw/io;ih0=sqrt(1.29*ir0);il0=ir0/ih0
errors=[100*(1-ih/ih0),100*(1-il/il0)]
# 依次试取 92、68，与相应小轮分别有公因子 23、2；闭式级修正为互质组合并核对实际绳速。
assert max(map(abs,errors))<=5 and round(23*ih0)==92 and round(22*il0)==68
assert gcd(23,92)>1 and gcd(22,68)>1 and gcd(23,93)==gcd(22,69)==1
dn=[d*n[i+1] for i,d in enumerate([35,45,60])]
assert max(dn)<160000 and max(h['v'],l['v'])<12
rated=torque(4,nm);stall=2*rated;couplings=[2*power[i][4] for i in (0,3)]
brake=2*T/it
assert max(couplings[0],stall,140)<1250 and couplings[1]<2500 and nm<3750 and n[3]<3870
assert stall>power[0][3] and Pd0<4 and brake<140
data=dict(dn=dn,pre_ratios=[ih0,il0],errors=errors,eta=eta,nw=nw,Pd0=Pd0,Pd=Pd,io=io,it=it,ir=ir,power=power,speed=speed,err=err,outer=open_set,h=h,l=l,oil=oil,imm=imm,gap=gap,mid=mid,reverse=rev,keys=keys,dmin=dmin)
data.update(task={'F_N':F,'v_mpm':v,'D_mm':D,'T_Nm':T,'work_h':hours,'hours_per_shift':8*.15,'motor_rpm':nm,'eta_work':ew,'eta_drive':eta},
 limits={'contact_MPa':limH,'bending_MPa':limF,'shaft_MPa':70,'speed_pct':5},oil_depth_mm=155-oil,cap_gap_mm=[120-104/2-122/2,140-122/2-152/2],
 coupling_Nm=couplings,brake_static_Nm=brake,rated_Nm=rated,stall_Nm=stall,rope_speed_at_sync=1000*speed/nm)
assert 13.3<=speed<=14.7 and 13.3<=data["rope_speed_at_sync"]<=14.7
assert 0 < min(data['cap_gap_mm'])
# 仅用于比较的静力包络。忽略传动摩擦，以2倍卷筒有效转矩反推各处，非动态制停工况。
km=[1,1,ih,ir,ir,ir,ir,it]
hold=[4000*brake*i/(key[1]*key[3]*key[5]) for key,i in zip(keys,km)]
assert max(hold)<75 and max(k[-2]*2 for k in keys)<75
data.update(hold_key_MPa=hold,steady_2x_key_MPa=[2*k[-2] for k in keys],
 rope_D_at_speed_bounds_mm=[D*bound/speed for bound in (13.3,14.7)],
 shaft_nominal_amplified_MPa=1.5*max(row[-1] for row in mid['vals']),clearance_ext_mm=260-100-97.5)
# 在几何不变的条件下比较开式大齿轮齿数。速度、名义工作转矩与键应力分别回算。
compare=[]
for Z6 in (86,87,88):
 ratio=ir*Z6/23
 vel=pi*D*nm/ratio/1000
 factor=vel/speed
 kstress=2*keys[3][-2]*factor
 compare.append(dict(Z6=Z6,total_ratio=ratio,speed=vel,error_pct=100*(vel/v-1),key4_twice_MPa=kstress))
assert compare[1]['key4_twice_MPa']>75>compare[2]['key4_twice_MPa']
# 堵转时的力矩传递只作上限对比。实际运动过程需给转动惯量、负载及电机力矩曲线。
def peak_check(tm):
 return [key[-2]*tm/power[0][4] for key in keys]
peak_test=65.
assert max(peak_check(peak_test))<75 and peak_test>torque(Pd0,nm)
data.update(working_power_kW=Pe,nominal_ratio=nm/nw,open_tooth_alternatives=compare,
 motor_equivalent_resistance_Nm=torque(Pd0,nm),key_pressure_at_stall_MPa=peak_check(stall),
 trial_motor_limit_Nm=peak_test,key_pressure_at_trial_MPa=peak_check(peak_test),
 key_limit_motor_torque_Nm=min(75/k[-2]*power[0][4] for k in keys),
 rope_D_for_960_to_1000_mm=[D*13.3/speed,D*14.7/data['rope_speed_at_sync']],
 drum_hub_mm=150,open_below_base_mm=open_set['da'][1]/2-175)
data.update(case='T810',revision='R05')
if __name__=='__main__':
 path=Path(__file__).with_name('复算结果.json')
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 print(data['case'],path.name,'所需功率 %.5f kW，实速 %.6f，误差 %+.4f%%'%(Pd,speed,err))
