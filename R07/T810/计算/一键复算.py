"""使用当前文件夹的模型数据重算。只在临时目录运行两份计算脚本，不改写交付文件。"""
from pathlib import Path
import sys, math, json, subprocess, shutil, tempfile, hashlib, os
from math import pi, sin, cos
if not __debug__:raise SystemExit('请不要使用 -O 参数，需要保留校核断言。')
p=Path(__file__).resolve().parent
case='T810'
z,number,unit,force,v,diameter,pitch,work_teeth,life=(8, 10, 'F_N', 13000.0, 14.0, 220.0, 0, 0, 7200)
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def ck(a,b):assert math.isclose(a,b,rel_tol=5.e-10,abs_tol=5.e-9),(a,b)
def compare(a,b):
 if isinstance(a,(int,float))and isinstance(b,(int,float)):return ck(a,b)
 if isinstance(a,dict):
  assert a.keys()==b.keys()
  for k in a:compare(a[k],b[k])
 elif isinstance(a,list):
  assert len(a)==len(b)
  for u,w in zip(a,b):compare(u,w)
 else:assert a==b
def run():
 print(case,'题目',z,'数据',number,'核对题图与传动路线')
 with tempfile.TemporaryDirectory() as tmp:
  dest=Path(tmp)
  for f in ('calc.py','支承与键复核.py','几何与质量.json'):
   target=dest/f;shutil.copyfile(p/f,target)
   assert target.read_bytes()==(p/f).read_bytes()
  for n,out in [('calc.py','复算结果.json'),('支承与键复核.py','补充结果.json')]:
   subprocess.run([sys.executable,'-B','-I','-X','utf8',n],cwd=dest,check=True)
   compare(read(dest/out),read(p/out))
  j=read(dest/'复算结果.json');k=read(dest/'补充结果.json');g=read(dest/'几何与质量.json')
 assert j['case']==case and j['revision']=='R05' and k['case']==g['case']==case[1:]
 t=j['task'];ck(t[unit],force);ck(t['work_h'],life)
 ck(t['v_mpm' if z==8 else 'v_mps'],v)
 if z!=6:
  ck(t['D_mm'],diameter)
  l=pi*diameter
 else:
  ck(t['traction_pitch_mm'],pitch);ck(t['traction_teeth'],work_teeth)
  l=pitch*work_teeth
 effective_force=force*2000/diameter if unit=='T_Nm'else force
 pe=effective_force*(v/60 if z==8 else v)/1000
 ck(j['Pd0'],pe/(t['eta_work']*t['eta_drive']))
 nw=v*1000*(1 if z==8 else 60)/l
 ck(j['nw'],nw)
 ratios=[]
 if z==4:ratios.append(355/(125*0.985))
 else:ratios.append(1.)
 for m in (j['h'],j['l']):
  n1,n2=m['z'];ratios.append(n2/n1)
  assert m['sh']<=j['limits']['contact_MPa']and max(m['sf'])<=j['limits']['bending_MPa']
  if m.get('a'):
   c=m['m']*(n1+n2)/(2*m['a']);assert 0<c<=1
   for ch,dd in zip([n1,n2],m['da']):ck(m['m']*ch/c+2*m['m'],dd)
 if z==8:ratios.append(1)
 if z in [6,8]:
  m=j['outer' if z==8 else 'chain']
  zz1,zz2=m['z'];ratios.append(zz2/zz1)
 else:ratios.append(1.)
 ck(j['ir'],ratios[1]*ratios[2]);ck(j['it'],math.prod(ratios))
 n=t['motor_rpm'];assert len(ratios)+1==len(j['power'])
 for stage,row in enumerate(j['power']):
  if stage:n/=ratios[stage-1]
  ck(n,row[0])
  for m in [1,2]:ck(row[m]*60000/(2*pi*n),row[m+2])
 va=n*l/(1000 if z==8 else 60000);error=(va/v-1)*100
 ck(va,j['speed']);ck(error,j['err']);ck(j['Pd'],va*j['Pd0']/v)
 assert abs(error)<=5 and max(j['Pd'],j['Pd0'])<(4 if z==8 else 5.5)
 print('输出轴转速 %.6f r/min，速度 %.6f %s，偏差 %+.4f%%'%(n,va,'m/min'if z==8 else'm/s',error))
 if z==6:
  # 工作链与传动链的多边形效应分别计算，极值按最不利相位叠加。
  crow=pi/(work_teeth*sin(pi/work_teeth));ext=zz2*sin(pi/zz2)/(zz1*sin(pi/zz1))
  vlo=va*crow*cos(pi/work_teeth)*ext*cos(pi/zz1)
  vhi=va*crow*ext/cos(pi/zz2)
  compare([vlo,vhi],j['polygon_effect']['estimated_bounds_at_960_mps'])
  compare([t['motor_rpm']*.95*v/vlo,t['motor_rpm']*1.05*v/vhi],j['polygon_effect']['theoretical_rpm_range'])
  assert vlo>=.95*v and vhi<=1.05*v
  print('960 r/min 下估算波动边界 %.6f 至 %.6f m/s'%(vlo,vhi))
 assert not g['estimate']and len(k['base'])==len(k['with_mass'])==3
 for qq in k['base']+k['with_mass']:
  assert qq['S0']>1.5 and min(qq['life'])>=life and qq['critical'][-1]<70
 for row in k['keys']:assert max(row[4],row[5])<row[6] and row[7]<60
 print('本组两份计算结果及独立关系式均已核对。')
if __name__=='__main__':run()

