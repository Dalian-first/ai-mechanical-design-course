"""题目 6 数据 3。主程序 calc.py 的独立链速复算和带载调速敏感性分析。
用法：在副本中用 Python 3.10+ 运行 python -B speed_check.py。仅用标准库。
"""
from pathlib import Path
from math import pi, sin, cos, isclose
import json

def solve():
    source = Path(__file__).with_name('复算结果.json')
    data = json.loads(source.read_text('utf-8-sig'))
    t = data['task']
    n, z, p = t['motor_rpm'], t['traction_teeth'], t['traction_pitch_mm']
    v0 = t['v_mps']
    assert (n, z, p, v0, t['F_N']) == (960,8,80,.4,10000)
    a,b = data['chain']['z']
    assert (a,b) == (19,58)
    ratio = 51/19 * 69/22 * b/a
    assert isclose(ratio,data['it'])
    nw = n/ratio
    mean = nw*z*p/60000
    safe_lo, safe_hi = v0*.95, v0*1.05
    g = (b*sin(pi/b))/(a*sin(pi/a))
    lo,hi = g*cos(pi/a), g/cos(pi/b)
    r = p/2000/sin(pi/z)
    top = 2*pi*nw*r/60
    bottom = top*cos(pi/z)
    lower,upper = bottom*lo, top*hi
    limit = bottom*hi
    def case(low,high):
        assert high>=low>0
        return {'motor_rpm':[low,high],'mean_mps':[mean*low/n,mean*high/n],
                'bound_mps':[lower*low/n,upper*high/n],
                'motor_kW_max_at_constant_pull':t['F_N']*mean*high/n/1000/t['eta_work']/t['eta_drive'],
                'bearing_I_B_h_if_load_constant':data['shaftI']['life'][1]*n/high}
    d = dict(target_limits_mps=[safe_lo,safe_hi], ratio=ratio, axle_IV_rpm=nw, radius_m=r,
             average_mps=mean, deviation_pct=(mean/v0-1)*100, uniform_bounds_mps=[bottom,top],
             g=g, external_multiplier=[lo,hi], working_minimum_upper_bound_mps=limit,
             sufficient_rpm_window=[n*safe_lo/lower,n*safe_hi/upper],
             baseline=case(n,n), example=case(978,978), controlled_band=case(977,979))
    assert isclose(mean, data['speed']) and safe_lo<mean<safe_hi
    assert all(isclose(u,v) for u,v in zip(d['baseline']['bound_mps'],data['polygon_effect']['estimated_bounds_at_960_mps']))
    assert limit<safe_lo and lower<safe_lo<upper<safe_hi
    assert safe_lo<d['controlled_band']['bound_mps'][0]<d['controlled_band']['bound_mps'][1]<safe_hi
    assert d['controlled_band']['motor_kW_max_at_constant_pull'] < 5.5
    assert d['controlled_band']['bearing_I_B_h_if_load_constant'] > t['work_h']
    return d

if __name__=='__main__':
    out = json.dumps(solve(),ensure_ascii=False,indent=2)
    Path(__file__).with_name('链速复算.json').write_text(out+'\n',encoding='utf-8')
    print(out)
