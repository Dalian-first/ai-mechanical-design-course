"""题目 6 数据 2，链式运输机。Python 3.10+ 标准库。运行后写入复算结果.json。
单位 mm、N、N·m、kW、r/min、m/s、MPa。角度中间量为 rad，未舍入数值用于后续运算。
题设的牵引链与箱外滚子链分开。各效率、载荷系数、工作日等选取依据见随附计算说明书。
"""
from math import *
from pathlib import Path
import json
F=9500.;v=.42;zw=8;pitch=80.;days=300;hours=10*days*2*8
nm=960.;Pnom=5.5
ew=.96 # 题中未给，含工作轴轴承，按题设有效拉力作设计假定
eta=.99**4*.97*.98*.96
Pe=F*v/1000;nw=60000*v/(pitch*zw);T=F*pitch*zw/(2000*pi)
Pd0=Pe/(eta*ew);Dw=pitch/sin(pi/zw)
ih=51/19;il=69/22;ir=ih*il;io=77/27;it=ir*io
target=nm/nw;ih0=2.70;il0=target/ih0/io
n=[nm,nm,nm/ih,nm/ir,nm/it]
speed=pitch*zw*n[-1]/60000;err=100*(speed/v-1);Pd=Pd0*speed/v
def torque(p,rpm):return 30000*p/(pi*rpm)
power=[]
for i,(a,b) in enumerate([(1,1),(.99,.99),(.97,.99),(.98,.99),(.96,ew)]):
 pin=Pd if not i else power[-1][2]*a
 pout=pin*b
 power.append([n[i],pin,pout,torque(pin,n[i]),torque(pout,n[i])])
errors=[100*(1-ih/ih0),100*(1-il/il0)]
assert abs(T-power[-1][4])<1e-7 and abs(err)<5
assert 8<=ir<=15 and ih<=3 and 3<=il<=5 and max(map(abs,errors))<=5
assert Pd0<Pnom and Pd<Pnom
def dms(b):
 d,s=divmod(round(degrees(b)*3600),3600);m,s=divmod(s,60);return f'{d}°{m:02d}′{s:02d}″'
def lerp(x,vals):
 for row,r in zip(vals,vals[1:]):
  a,*A=row;b,*B=r
  if a<=x<=b:return [u+(w-u)*(x-a)/(b-a) for u,w in zip(A,B)]
 raise ValueError(x)
def factors(z):
 # 教材第十一版，表10-5，按本方案的当量齿数区间线性插值
 return lerp(z,[(19,2.85,1.54),(20,2.8,1.55),(21,2.76,1.56),(22,2.72,1.57),(23,2.69,1.575),(24,2.65,1.58),(25,2.62,1.59),(26,2.60,1.595),(70,2.24,1.75),(80,2.22,1.77),(90,2.20,1.78),(100,2.18,1.79),(150,2.14,1.83),(200,2.12,1.865)])
limH=1100*.90/1.05;limF=650*.85/1.50
an=radians(20);ZE=189.8
def bevel():
 z,Z=19,51;m=4.;b=30.;u=Z/z
 R=m*hypot(z,Z)/2;phi=b/R;k=1-.5*phi;mm=m*k
 angle=[atan(z/Z),atan(Z/z)];ds=[m*z,m*Z];dm=[d*k for d in ds]
 da=[d+2*m*cos(a) for d,a in zip(ds,angle)]
 df=[d-2.5*m*cos(a) for d,a in zip(ds,angle)]
 zv=[q/cos(a) for q,a in zip((z,Z),angle)]
 aa=[acos(q*cos(an)/(q+2))for q in zv]
 eps=sum(q*(tan(al)-tan(an)) for q,al in zip(zv,aa))/(2*pi)
 ZH=2.5;Ze=sqrt((4-eps)/3);Ye=.25+.75/eps
 tr=power[1][4]*1000
 ft=2*tr/dm[0];fr=ft*tan(an)*cos(angle[0]);fa=ft*tan(an)*sin(angle[0])
 KH=1.25*1.15*1.*1.50;KF=1.25*1.15*1.*1.45
 sh=ZH*ZE*Ze*sqrt(4*KH*tr/(phi*k*k*ds[0]**3*u))
 fac=[[q,*factors(q)] for q in zv]
 sf=[4*KF*tr*y*s*Ye/(phi*k*k*m**3*z*z*hypot(u,1)) for q,y,s in fac]
 v1=pi*dm[0]*n[1]/60000
 assert gcd(z,Z)==1 and 17<=z<=25 and phi<=.30
 return dict(m=m,z=[z,Z],b=b,R=R,phi=phi,k=k,mm=mm,angle=[dms(a)for a in angle],ds=ds,dm=dm,da=da,df=df,eps=eps,ft=ft,fr=fr,fa=fa,v=v1,N=[60*hours*q for q in n[1:3]],KH=KH,KF=KF,ZH=ZH,Ze=Ze,Ye=Ye,factors=fac,sh=sh,sf=sf,need_d=ds[0]*(sh/limH)**(2/3),need_m=m*(max(sf)/limF)**(1/3))
def helical():
 z,Z=22,69;m=3.;a=140.;b=70.
 c=m*(z+Z)/(2*a);beta=acos(c)
 assert gcd(z,Z)==1 and 8<=degrees(beta)<=15 and 20<=z<=40
 at=atan(tan(an)/c);bb=atan(tan(beta)*cos(at))
 ds=[m*q/c for q in (z,Z)];da=[d+2*m for d in ds];df=[d-2.5*m for d in ds]
 eps=sum(q*(tan(acos(d*cos(at)/u))-tan(at)) for q,d,u in zip((z,Z),ds,da))/(2*pi)
 eb=b*sin(beta)/(pi*m);ev=eps/cos(bb)**2
 ft=2000*power[2][4]/ds[0];fr=ft*tan(at);fa=ft*tan(beta)
 vel=pi*ds[0]*n[2]/60000
 KH=1.25*1.1*1.4*1.65;KF=1.25*1.1*1.4*1.55
 ZH=sqrt(2*cos(bb)/(cos(at)*sin(at)));Ze=1/sqrt(eps) if eb>=1 else sqrt((4-eps)*(1-eb)/3+eb/eps)
 Zb=1/sqrt(c);Ye=.25+.75/ev;Yb=(1-min(eb,1)*degrees(beta)/120)/c**3
 sh=ZH*ZE*Ze*Zb*sqrt(KH*ft/(b*ds[0])*(Z+z)/Z)
 fac=[[q/c**3,*factors(q/c**3)]for q in (z,Z)]
 sf=[KF*ft*y*s*Ye*Yb/(b*m)for q,y,s in fac]
 return dict(m=m,z=[z,Z],a=a,b=b,beta=dms(beta),at=degrees(at),bb=degrees(bb),ds=ds,da=da,df=df,eps=eps,eb=eb,ev=ev,
             ft=ft,fr=fr,fa=fa,v=vel,N=[60*hours*k for k in n[2:4]],KH=KH,KF=KF,ZH=ZH,Ze=Ze,Zb=Zb,Ye=Ye,Yb=Yb,sh=sh,sf=sf,factors=fac)
h=bevel();l=helical()
for g in (h,l):assert g['sh']<limH and max(g['sf'])<limF
oil=h['da'][1]/2-2.25*h['m'];imm=[g['da'][1]/2-oil for g in (h,l)]
gap=140-h['da'][1]/2-65/2
assert 155-oil>50 and imm[1]<l['ds'][1]/12 and gap>0

# 俯视 +y 朝输出链轮，+z 向上。电机轴 +x，Ⅱ轴 +y，Ⅲ轴 -y。
# Ⅱ轴的齿轮3与齿轮2在轴向上按 C、D 排列；两圆周力均指向 +z。
A=-163.;B=145.;L=B-A;C=-90.-A;D=64+h['dm'][0]/2-A
fx=[-l['fr'],h['fa']];fy=[-l['fa'],h['fr']];fz=[l['ft'],h['ft']]
moments=[l['ds'][0]*fy[0]/2,-h['dm'][1]*fy[1]/2]
bx=(sum(moments)-C*fx[0]-D*fx[1])/L;ax=-sum(fx)-bx
bz=-(C*fz[0]+D*fz[1])/L;az=-sum(fz)-bz
reactions=[ax,bx,az,bz,-sum(fy)]
def bending(y,right=False):
 mx=ax*y;mz=az*y
 for i,Y in enumerate([C,D]):
  if y>Y or (y==Y and right):mx+=fx[i]*(y-Y)+moments[i];mz+=fz[i]*(y-Y)
 return mx/1000,mz/1000,hypot(mx,mz)/1000
# 轴向座标为自 A 支点起的距离。台阶取较小直径，在齿宽中面分列左右极限。
samples=[(0,0,45,0),(12.5,0,45,0),(35.5,0,54,0),(C,0,l['df'][0],0),(C,1,l['df'][0],0),
 (110.5,0,50,0),(215,0,50,0),(225,0,50,0),(226,0,50,1),(D,0,50,1),(D,1,50,1),(271,0,50,1),(272,0,45,0),(308,0,45,0)]
vals=[]
for y,r,d,key in samples:
 a,b,m=bending(y,r);t=power[2][3] if (C<y<D or y==C and r or y==D and not r) else 0
 W=pi*d**3/32-(14*5.5*(d-5.5)**2/(2*d) if key else 0)
 sig=hypot(m,.6*t)*1000/W
 vals.append([y,a,b,m,d,W,sig])
assert vals[-1][3]<1e-7 and max(row[-1] for row in vals)<70
rs=[hypot(ax,az),hypot(bx,bz)];fa=abs(sum(fy))
e,Y=lerp(max(.014,fa/31800),[(.014,.19,2.3),(.028,.22,1.99),(.056,.26,1.71)])
fd=1.25;P=[fd*(rs[0] if fa/rs[0]<=e else .56*rs[0]+Y*fa),fd*rs[1]]
life=[1e6/(60*n[2])*(52800/p)**3 for p in P]
mid=dict(R=reactions,positions=[0,C,D,L],forces=[fx,fy,fz],M=moments,vals=vals,rs=rs,e=e,Y=Y,P=P,life=life)
assert min(life)>hours
keys=[]
for name,d,b,k,length,tip,t in [('电机端',38,10,8,70,10,power[0][3]),('Ⅰ轴伸',35,10,8,70,10,power[1][3]),('锥齿轮2',50,14,9,45,0,power[2][3]),('齿轮4',65,18,11,63,0,power[3][3]),('小链轮',55,16,10,70,16,power[3][4]),('大链轮',80,22,14,110,0,power[4][3])]:
 stress=4000*t/(k*d*(length-tip));keys.append([name,d,b,k,length,length-tip,t,stress,75]);assert 1.25*stress<75
dmin=[110*(power[i][1]/n[i])**(1/3)*1.07 for i in (1,2,3,4)]
assert all(a<=b for a,b in zip(dmin,[35,45,55,80]))
dn=[d*n[i+1] for i,d in enumerate([40,45,60])]
assert max(dn)<160000 and max(h['v'],l['v'])<12
rated=torque(Pnom,nm);stall=2*rated;coupling=1.5*power[0][4]
assert max(coupling,stall)<1250 and nm<4750
data=dict(dn=dn,pre_ratios=[ih0,il0],errors=errors,eta=eta,nw=nw,Pd0=Pd0,Pd=Pd,io=io,it=it,ir=ir,power=power,speed=speed,err=err,h=h,l=l,oil=oil,imm=imm,gap=gap,mid=mid,keys=keys,dmin=dmin)
data.update(task={'F_N':F,'v_mps':v,'traction_pitch_mm':pitch,'traction_teeth':zw,'T_Nm':T,'work_h':hours,'motor_rpm':nm,'eta_work':ew,'eta_drive':eta},
 limits={'contact_MPa':limH,'bending_MPa':limF,'shaft_MPa':70,'speed_pct':5},oil_depth_mm=155-oil,cap_gap_mm=140-122/2-152/2,
 coupling_Nm=coupling,rated_Nm=rated,stall_Nm=stall,speed_at_sync=1000*speed/nm,traction_pitch_diameter=Dw,eta_work_min=Pe/(Pnom*eta),
 reference_power_kW=Pe,shaft_nominal_amplified_MPa=1.25*max(row[-1] for row in vals))
assert 0 < data['cap_gap_mm'] and v*.95<=speed<=v*1.05

# Ⅲ轴至Ⅳ轴的外置传动链。牵引链轮为Ⅳ轴上的另一只轮，z=8、P=80 mm。
def chain_drive():
 z,Z,p,pt=27,77,25.4,29.29
 zt,Pt=8,80.0
 P3=power[3][2]
 ni=n[3];no=n[4]
 assert abs(no-ni*z/Z)<1e-7 and abs(no*zt*Pt/60000-speed)<1e-8
 KA=1.0;Kz=(19/z)**1.08;Kp=1.70
 Pca=KA*Kz*P3/Kp
 # 《机械设计手册》卷2 6-109。仅用链板疲劳限制分支比较该低转速下的相邻规格。
 def plate(mm):return .003*z**1.08*ni**.9*(mm/25.4)**(3-.0028*mm)
 P12=plate(19.05);P16=plate(p)
 assert Pca<P16 # 按轴孔及布置留余量选16A
 # 教材式(9-17)取偶数节，再取二次方程的大根。
 a0=40*p;g=((Z-z)/(2*pi))**2
 Lp0=2*a0/p+(z+Z)/2+g*p/a0
 Lp=2*round(Lp0/2)
 u=Lp-(z+Z)/2
 amax=p/4*(u+sqrt(u*u-8*g))
 a=round(.997*amax);da_rel=1-a/amax
 d=[p/sin(pi/k) for k in (z,Z)]
 da=[round(p*(.54+1/tan(pi/k))) for k in (z,Z)]
 df=[k-15.88 for k in d]
 wrap=180-2*degrees(asin((d[1]-d[0])/(2*a)))
 assert gcd(Lp,z)==gcd(Lp,Z)==1 and Lp==134 and 0.002<=da_rel<=0.004 and wrap>=120
 vc=ni*z*p/60000
 Fe=1000*P3/vc
 Fp=1.15*Fe
 # H2 表6.2-2、6.2-12和图6.2-7。水平轴、松边垂度暂按2%，取Kf≈6.3。
 q=2*2.60;Fc=q*vc**2;Ff=6.3*q*a*.01
 Fsum=KA*Fe+Fc+Ff;Fu=111200;S=Fu/Fsum
 assert S>=8
 # H2 6-109～6-110。b2是内节外宽，以较小的内宽b1作为有效宽度，
 # 双排按1.7而非2个承载面折算。销径为表列名义计算值，实际需按产品复核。
 d2=7.94;beff=15.75
 pr=Fsum/(Kp*d2*beff)
 c1,c2,c3=5.0,1.27,1.0 # 按规定润滑，图6.2-8曲线3向下取整，表6.2-13，图6.2-9
 wear_limit=.02
 wear_h=91500*(c1*c2*c3/pr)**3*Lp/vc*(z*Z/(z+Z))*wear_limit*p/(3.2*d2)
 # 耐磨寿命估算不能代替疲劳验算。额定功率曲线基准15000 h，计划12000 h换链，达限提前换。
 change_h=12000
 assert change_h<15000 and change_h<wear_h
 return dict(model=f'16A-2-{Lp}',z=[z,Z],p=p,pt=pt,KA=KA,Kz=Kz,Kp=Kp,Pca=Pca,
             P12=P12,P16=P16,a0=a0,Lp0=Lp0,Lp=Lp,L=Lp*p,amax=amax,a=a,wrap=wrap,
             d=d,da=da,df=df,v=vc,Fe=Fe,Fp=Fp,q=q,Fc=Fc,Ff=Ff,Fsum=Fsum,Fu=Fu,S=S,
             pr=pr,c1=c1,c2=c2,c3=c3,wear_limit=wear_limit,wear_h=wear_h,
             change_h=change_h,chains_total=ceil(hours/change_h),working_d=Pt/sin(pi/zt))
chain=chain_drive()


data["chain"]=chain

# 输入轴及输出轴补充验算；A 为固定端，B 为游动端。力矩单位 N·mm。
def support(speed_rpm,span,forces,fa,Cdyn,C0):
 # 轴上外载各项为 (离A位置, 横向力, 垂向力, 对横向力矩的附加项)
 b1=-sum(s*f+M for s,f,g,M in forces)/span;b2=-sum(s*g for s,f,g,M in forces)/span
 a1=-sum(q[1]for q in forces)-b1;a2=-sum(q[2]for q in forces)-b2
 fA=hypot(a1,a2);fB=hypot(b1,b2)
 ee,Y=lerp(max(.014,abs(fa)/C0),[(.014,.19,2.3),(.028,.22,1.99),(.056,.26,1.71)])
 PA=fd*(fA if abs(fa)/fA<=ee else .56*fA+Y*abs(fa));PB=fd*fB
 lives=[1e6/(60*speed_rpm)*(Cdyn/p)**3 for p in (PA,PB)]
 return dict(Fr=[fA,fB],Fa=fa,Rxy=[a1,b1],Rz=[a2,b2],e=ee,Y=Y,P=[PA,PB],life=lives)
d_contact=220-h['dm'][1]/2
sup1=support(n[1],88,[(d_contact,-h['fr'],-h['ft'],h['dm'][0]/2*h['fa'])],h['fa'],40800,24000)
# III 轴，Fy 为正，附加力矩为 -d4*Fy/2；横向取 Fx，等效项须反号。
overhang=243.5-B
sup3=support(n[3],L,[(C,l['fr'],-l['ft'],l['ds'][1]/2*l['fa']),(L+overhang,chain['Fp'],0,0)],l['fa'],81800,51800)
m3=overhang*chain['Fp']/1000
s3=1000*hypot(m3,.6*power[3][3])/(pi*60**3/32)
vmax=pi*Dw*n[4]/60000;vmin=vmax*cos(pi/zw)
data.update(shaftI=sup1,shaftIII=sup3,bending_at_B3_Nm=m3,sigma_B3_MPa=s3,
 speed_range_if_uniform_rpm=[vmin,vmax],bevel_apex=[0,64,0],bevel_large_end=[-102,102,0],
 bevel_midpoint=[-h['dm'][1]/2,64+h['dm'][0]/2,0],bevel_to_shaft_III_gap_mm=gap)
assert max(s3,1.25*s3)<70
assert min(sup1['life']+sup3['life'])>=hours
# 补充敏感性分析。外传动链、牵引链的多边形效应取相位独立的几何包络。
# 这是匀速电机、无弹性及滑动的估算，保留原设计 960 r/min 的所有计算。
z5,z6=chain['z']
g=z6*sin(pi/z6)/(z5*sin(pi/z5))
lower=vmin*g*cos(pi/z5);upper=vmax*g/cos(pi/z6)
rpm_window=[v*.95*nm/lower,v*1.05*nm/upper]
data['polygon_effect']=dict(external_speed_ratio_bounds=[g*cos(pi/z5),g/cos(pi/z6)],
 estimated_bounds_at_960_mps=[lower,upper],theoretical_rpm_range=rpm_window,mean_mps_at_960=speed,
 max_days_for_I=min(sup1['life'])/(10*16))
assert rpm_window[0]<nm<rpm_window[1]
data.update(case='T602',revision='R05')
if __name__=='__main__':
 path=Path(__file__).with_name('复算结果.json')
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 print(data['case'],path.name,'所需功率 %.5f kW，实速 %.6f，误差 %+.4f%%'%(Pd,speed,err))
