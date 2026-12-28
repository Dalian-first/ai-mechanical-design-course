"""带式运输机 题目4 数据1 同轴式二级斜齿圆柱齿轮减速器。Python 3.10+，独立复算，无第三方依赖。
长度mm，转矩N·m，力N，角度内部用rad。出处及选取条件见说明书。"""
from math import *
from pathlib import Path
import json
T=1000.;v=0.70;D=400.;hours=300*8*8
nm=960.;eta=.96*.99**3*.97**2*.99;ew=.96
nw=60000*v/(pi*D);Pe=T*2*pi*nw/60000;Pd0=Pe/ew/eta
ib=355/125/.985; ih=72/23;il=72/23;ir=ih*il;it=ib*ir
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
assert abs(power[-1][-1]-T)<1e-7 and abs(err)<5 and ih==il
L0=2*430+pi*480/2+230**2/(4*430)
# 对不等径带轮，按两公切线直段与两段包角的准确几何长度求实际中心距。
def pitch_len(a):
 return 2*sqrt(a*a-115**2)+pi*240+230*asin(115/a)
lo,hi=400.,500.
for _ in range(64):
 trial=(lo+hi)/2
 if pitch_len(trial)<1640:lo=trial
 else:hi=trial
ac=(lo+hi)/2
assert abs(pitch_len(ac)-1640)<1e-8
alpha=180-2*degrees(asin(115/ac));u=pi*125*nm/60000
pr=(1.82+.1212)*.91*.99;pc=1.2*Pd;minroots=ceil(pc/pr);roots=ceil(1.2*5.5/pr) # 按电机额定功率复核带组余量
assert minroots<=roots==4
F0=500*(2.5-.91)*pc/(.91*roots*u)+.105*u**2;Fp=2*roots*F0*sin(radians(alpha/2))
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
 ka=1.40 if 1.25*ft/b<100 else 1.10
 # 高速级在教材范围内。低速级齿宽系数超表，按修形控制的设计目标另作敏感性分析。
 khb,kfb=[(1.34,1.30),(2.20,2.06)][j-1]
 KH=1.25*1.05*ka*khb; KF=1.25*1.05*ka*kfb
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
h=stage(1,2.5,23,72,120,48);l=stage(2,2.5,23,72,120,86)
assert h["a"]==l["a"]==120 and h["ds"]==l["ds"]
# 取整后的保守预估值，要求齿根也有适当硬化
limH=1500*.95/1.05;limF=900*.90/1.50
for g in (h,l):assert g['sh']<limH and max(g['sf'])<limF
oil=h['da'][1]/2-2.25*h['m']
imm=[g['da'][1]/2-oil for g in (h,l)]
gap=132-119 # 同轴的输入和输出端面之间为隔墙
gap2=120-85-50/2 # 隔墙右端与中间轴之间
assert gap2>=10 and 96-86.5>=9 and 162.5-158>0
assert 150-oil>50 and imm[1]<l['ds'][1]/12 and gap>0
# 中间轴受力，x向右，y沿轴从A到B，z向上。两啮合点均在Ⅱ轴左侧，切向力反向，径向力同向；Fa在节点处附加绕Z力偶。
L=304;C=60;E=208
def statics(s=1):
 fx=[h['fr'],l['fr']];fz=[s*h['ft'],-s*l['ft']]
 fy=[s*h['fa'],-s*l['fa']]
 moments=[-fy[0]*h['ds'][1]/2,-fy[1]*l['ds'][0]/2]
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
 for y,r,d,key in [(0,0,50,0),(37,0,50,0),(38,0,55,1),(60,0,55,1),(60,1,55,1),(83,0,55,1),(84,0,55,0),(94,0,50,0),(162.5,0,50,0),(208,0,l['df'][0],0),(208,1,l['df'][0],0),(253.5,0,50,0),(280.5,0,50,0),(290.5,0,50,0),(304,0,50,0)]:
  a,b,m=bending(y,r);t=power[2][3] if (C<y<E or y==C and r or y==E and not r) else 0
  W=pi*d**3/32-(16*6*(d-6)**2/(2*d) if key else 0)
  sig=hypot(m,.6*t)*1000/W
  vals.append([y,a,b,m,d,W,sig])
 assert vals[-1][3]<1e-7 and max(row[-1] for row in vals)<70
 rs=[hypot(ax,az),hypot(bx,bz)];fa=abs(sum(fy))
 e,Y=lerp(fa/38000,[(.025,.22,2),(.04,.24,1.8),(.07,.27,1.6)])
 P=[1.2*(rs[0] if fa/rs[0]<=e else .56*rs[0]+Y*fa),1.2*rs[1]]
 life=[1e6/(60*n[2])*(61800/p)**3 for p in P]
 return dict(R=reactions,forces=[fx,fy,fz],M=moments,vals=vals,rs=rs,e=e,Y=Y,P=P,life=life)
mid=statics();rev=statics(-1)
assert min(mid['life'])>hours
keys=[]
for name,d,b,k,length,tip,t,allow in [('电机带轮',38,10,8,63,10,power[0][3],50),('大带轮',35,10,8,70,10,power[1][3],50),('齿轮2',55,16,10,45,0,power[2][3],100),('齿轮4',70,20,12,80,0,power[3][3],100),('联轴器',60,18,11,125,18,power[3][4],100)]:
 stress=4000*t/(k*d*(length-tip));keys.append([name,d,b,k,length,length-tip,t,stress,allow]);assert stress<allow
dmin=[110*(power[i][1]/n[i])**(1/3)*1.07 for i in (1,2,3)]
assert all(a<=b for a,b in zip(dmin,[35,50,60]))
ir0=nm/nw/ib;ih0=sqrt(ir0);il0=ir0/ih0
errors=[100*(1-ih/ih0),100*(1-il/il0)]
assert max(map(abs,errors))<=5 and int(23*ih0)==72 and 2.5*(23+73)/(2*cos(radians(8)))>120
dn=[d*n[i+1] for i,d in enumerate([40,50,60])]
assert max(dn)<160000 and max(h['v'],l['v'])<12
assert 1.5*power[3][4]<2500 and n[3]<3870
data=dict(dn=dn,pre_ratios=[ih0,il0],errors=errors,eta=eta,nw=nw,Pd0=Pd0,Pd=Pd,ib=ib,it=it,ir=ir,power=power,speed=speed,err=err,belt=[L0,ac,alpha,u,pr,pc,roots,F0,Fp],h=h,l=l,oil=oil,imm=imm,gap=gap,mid=mid,reverse=rev,keys=keys,dmin=dmin)
data.update(task={'T_Nm':T,'v_mps':v,'D_mm':D,'work_h':hours,'motor_rpm':nm,'eta_work':ew,'eta_drive':eta},
 limits={'contact_MPa':limH,'bending_MPa':limF,'shaft_MPa':70,'speed_pct':5,'contact_KH_low':l['KH']*(limH/l['sh'])**2},
 oil_depth_mm=150-oil,wall_shaft_clearance_mm=gap2,cap_gap_mm=[120-42-57,120-57-57],
 coupling_Nm=1.5*power[3][4],power_if_T_at_input_kW=Pd0*ew,
 no_slip_at_sync_mps=pi*D*1000/(60000*ir*355/125))
assert 0 < min(data['cap_gap_mm'])
# 若低速小轮两端各4mm不计承载，且啮合居中，保守取有效宽度83mm
trim=stage(2,2.5,23,72,120,83)
data.update(trim_b83=trim,limit_KFb_86=2.06*limF/max(l['sf']),limit_KFb_83=2.06*limF/max(trim['sf']))
assert trim['sh']<limH and max(trim['sf'])<limF
# 两轴跨内按各段实心圆截面与刚性简支点建立分段梁。以齿根圆表示一体式齿部，未计轮毂加强与键槽折减。
# 单位为N、mm、rad。按M(y)=R*(y-y0)+Σ[F*(y-yi)+M集中] 分段积分，M/(EI)为相应平面的曲率。
def beam(spans,loads,point,axis):
 y0=spans[0][0];ye=spans[-1][1];lever=ye-y0;young=206000
 ps=[(y,fx,moment) if axis==0 else (y,fz,0) for y,fx,fz,moment in loads]
 rb=sum(m-f*(y-y0) for y,f,m in ps)/lever
 ra=-rb-sum(f for y,f,m in ps)
 def integ(end):
  slope=u=0.
  for a,b,d in spans:
   if a>=end:break
   s=min(b,end)-a
   k=ra+sum(f for y,f,m in ps if y<=a)
   m=ra*(a-y0)+sum(f*(a-y)+mc for y,f,mc in ps if y<=a)
   EI=young*pi*d**4/64
   u+=s*slope+(m*s*s/2+k*s**3/6)/EI
   slope+=(m*s+k*s*s/2)/EI
  return u,slope
 s0=-integ(ye)[0]/lever
 w,t=integ(point)
 return [w+s0*(point-y0),t+s0,ra,rb]
def flexure():
 ii=[(0,37,50),(37,60,55),(60,84,55),(84,94,62),(94,162.5,50),(162.5,208,l['df'][0]),(208,253.5,l['df'][0]),(253.5,280.5,50),(280.5,290.5,60),(290.5,304,50)]
 iii=[(143,154,60),(154,165,80),(165,208,70),(208,250,70),(250,304,60)]
 f2=[(60,h['fr'],h['ft'],mid['M'][0]),(208,l['fr'],-l['ft'],mid['M'][1])]
 f3=[(208,-l['fr'],l['ft'],l['fa']*l['ds'][1]/2)]
 out={}
 for label,spans,loads in [('II',ii,f2),('III',iii,f3)]:
  out[label]=[beam(spans,loads,208,j) for j in [0,1]]
 for j in range(2):
  assert abs(out['II'][j][2]-mid['R'][j*2])<1e-6
 angle=hypot(*[out['II'][j][1]-out['III'][j][1] for j in [0,1]])
 out.update(relative_rad=angle,across_86mm_um=86000*angle)
 return out
data['beam_at_D']=flexure()

data['slip_bound_at_sync']=1-1.05*v/data['no_slip_at_sync_mps']
data['max_rpm_no_slip']=1000*1.05*v/data['no_slip_at_sync_mps']
data['shaft_allow_min_fatigue_MPa']=max(row[-1] for row in mid['vals'])*5
data['belt_wheel_protrusion_min_mm']=355/2+2.75-175
data['gear3_width_lower_bound_mm']=max(86*max(l['sf'])/limF,86*(l['sh']/limH)**2)
assert data["gear3_width_lower_bound_mm"]<83
# 校验 V 带根数、极限速度、轴承和中间轴平衡。取 1.2 倍额定功率校核带组容量，
# 实际拉力仍按所需功率。已知两轮水平布置，带轮力 +x。
rated=5.5
i0=nm/nw
data.update(roots_at_load=minroots,roots_at_rated=roots,rated_belt_power=1.2*rated,
 design_i=i0,initial_i_b=i0/9.8,estimated_large_diameter=125*i0/9.8*.985,
 target_force=2000*T/D,nominal_effective_kW=Pe,working_input_kW=Pe/ew,
 ratio_candidates=[23*ih0,2.5*(23+73)/(2*cos(radians(8)))],
 max_rpm_slip015=nm*1.05*v/speed,actual_speed_limits=[.95*v,1.05*v],
 starting_torque=2*torque(rated,nm),shaft1_moment=Fp*.080)
assert Pd<rated and Pd0<rated and abs(speed*1000/960-data['no_slip_at_sync_mps']*.985)<1e-7
assert abs(sum(mid['forces'][0])+sum(mid['R'][:2]))<1e-6
assert abs(sum(mid['forces'][2])+sum(mid['R'][2:4]))<1e-6
assert abs(sum(mid['forces'][1])+mid['R'][-1])<1e-6
# Ⅰ、Ⅲ轴补算。各端分别假定独自承受轴向力，逐个取较大当量动载荷。
def radial_check(span,loads,fa,cr,c0,rpm):
 bx=sum(m-y*x for y,x,z,m in loads)/span
 bz=-sum(y*z for y,x,z,m in loads)/span
 ax=-bx-sum(q[1] for q in loads);az=-bz-sum(q[2] for q in loads)
 fr=[hypot(ax,az),hypot(bx,bz)]
 e,Y=lerp(fa/c0,[(.025,.22,2),(.04,.24,1.8),(.07,.27,1.6)])
 P=[1.2*max(q,.56*q+Y*fa if fa/q>e else q) for q in fr]
 life=[1e6/(60*rpm)*(cr/q)**3 for q in P]
 assert min(life)>hours
 return dict(Fr=fr,Fa=fa,e=e,Y=Y,R=[ax,bx,az,bz],P=P,life=life)
data['supportI']=radial_check(110,[(-80,Fp,0,0),(60,-h['fr'],-h['ft'],-h['ds'][0]/2*h['fa'])],h['fa'],29500,18000,n[1])
data['supportIII']=radial_check(161,[(65,-l['fr'],l['ft'],l['ds'][1]/2*l['fa'])],l['fa'],47800,32800,n[3])
data['sigmaD_moment_Nm']=hypot(mid['vals'][9][3],.6*power[2][3])
data['estimated_rpm']=1000-(1000-nm)*power[0][3]/torque(rated,nm)
data['speed_est']=speed*data['estimated_rpm']/nm

data.update(case='T401',revision='R05')
if __name__=='__main__':
 path=Path(__file__).with_name('复算结果.json')
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 print(data['case'],path.name,'所需功率 %.5f kW，实速 %.6f，误差 %+.4f%%'%(Pd,speed,err))
