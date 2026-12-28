"""R07 九组公开资料复验。默认离线核对输入、图号、计算和 CAD 文件。"""
from pathlib import Path
import argparse, csv, hashlib, json, math, runpy, shutil, subprocess, sys, tempfile, zipfile
base=Path(__file__).resolve().parent
rules=base.parent/'知识库'/'机械制图规范'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def js(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def command(folder,script,*args):
    subprocess.run([sys.executable,'-B','-X','utf8',str(script),*args],cwd=folder,check=True,stdout=subprocess.DEVNULL)
def compare(a,b):
    if isinstance(a,(float,int)) and isinstance(b,(float,int)):
        assert math.isclose(a,b,abs_tol=5e-9,rel_tol=5e-10)
    elif isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y)
    else:assert a==b
def check(args):
    specs=js(base/'题组与位置.json')
    assert len(specs)==9 and len({x["代号"]for x in specs})==9
    checklists=runpy.run_path(str(rules/'装配图逐项检查.py'))
    if args.measure:measure=runpy.run_path(str(rules/'装配图净距实测.py'))['measure']
    n=0
    for r in specs:
        code=r['代号']
        d=base/code
        drawings=d/'02-CAD图纸'
        checks=drawings/'A0装配图复核'
        red=js(d/'SW/baseline.json')
        assert red['id']==code
        command(d/'SW','rebuild_sw.py','check')
        with tempfile.TemporaryDirectory() as td:
            cp=Path(td)/'calc'
            shutil.copytree(d/'计算',cp)
            if code=='T101':(cp/'复算结果.json').rename(cp/'对照.json')
            command(cp,next(cp.glob('*复算.py')))
            compare(js(cp/'复算结果.json'),js(d/'计算'/'复算结果.json'))
        scan=checklists['rows'](code+'-01','R07',['高速级','低速级'],['输入轴','中间轴','输出轴'],r['局部剖'],'减速器')
        err=checklists['check'](checks/'装配图逐项检查.csv',scan)
        assert not err,err
        n+=len(scan)
        versions=table(checks/'图纸版本核对.csv')
        assert len(versions)==5 and versions[0]['版次']=='R07'
        for it in versions:
            assert int(it['审计错误'])==0
            for fmt in ['DWG','DXF']:
                fp=drawings/('分层'+fmt)/(it['图纸']+'.'+fmt.lower())
                assert sha(fp)==it[fmt+'_SHA256'],fp
        proof=checks/'核验'
        cm=proof/'测量坐标.json'
        data=js(proof/'净距实测.json')
        assert data['图号']==code+'-01' and js(cm)['图号']==code+'-01'
        new=measure(cm) if args.measure else data
        for k in ('交付PDF','CAD试打'):
            z=data[k]
            assert z['文件']==js(cm)[k]
            assert sha(proof/z['文件'])==z['SHA256']
            assert len(z['区段'])==len(new[k]['区段'])==2
            for a,b in zip(z['区段'],new[k]['区段']):
                assert a['对象']==b['对象'] and a['数值检查']==b['数值检查']=='通过'
                assert abs(a['最小净距毫米']-b['最小净距毫米'])<=1/64
        if args.packages:
            z=args.packages/r['压缩包']
            assert sha(z)==r['SHA256'],z
            with zipfile.ZipFile(z) as handle:
                assert handle.testzip() is None
                inf=handle.namelist()
                assert len(inf)==r['文件数'] and len(inf)==len(set(inf))
                assert all(x.startswith(z.stem+'/')and '..'not in Path(x).parts for x in inf)
                assert not any(x.lower().endswith(('.sldprt','.sldasm','.slddrw')) for x in inf)
                for k in ['01-设计说明书/','02-CAD图纸/','03-三维模型/STEP/','03-三维模型/SW/'+code+'/','04-复核/','05-计算与依据/','06-模具与脱模/']:
                    assert any(x.startswith(z.stem+'/'+k) for x in inf)
        print(code,'复算及文件检查通过',len(scan),'项装配图记录')
    assert n==320
    print('9 组计算，45 对 DWG / DXF，320 项装配图记录。图面表达与实际装配仍需按任务书另查。')
if __name__=='__main__':
    if not __debug__:raise SystemExit('请保留 Python 断言。')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--measure',action='store_true',help='按记录点位重新测量两级啮合纸面线间净距')
    cli.add_argument('--packages',type=Path,help='九个下载 ZIP 所在目录')
    check(cli.parse_args())
