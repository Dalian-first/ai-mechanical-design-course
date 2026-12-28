from sheet import *
import hashlib
au=out/'审查'
def put(n,data):(au/(n+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
def cpfile(f,dst):
 dst.mkdir(exist_ok=True)
 g=dst/f.name
 shutil.copyfile(f,g)
 assert f.read_bytes()==g.read_bytes()
def summary(data):
 return [(v['name'],[round(dm['value_mm'],5)for dm in v['dimensions']],Path(v.get('actual','')).parent.name)for v in data]
def inspect(s,i,folder):
 m=folder/model(i).name;drw=m.with_suffix('.SLDDRW')
 doc=load(s,m,2 if i==1 else 1,True)
 try:
  mok=doc.ForceRebuild3(False)
  d=load(s,drw,3,True)
  try:
   ok=d.ForceRebuild3(False);prop(d,'GraphicsRedraw2')
   vs=viewdat(d)
   pp=prop(prop(drawdoc(d),'GetCurrentSheet'),'GetProperties2')
   say('result',i,mok,ok,pp,summary(vs))
   return dict(file=drw.name,digest=hashlib.sha256(drw.read_bytes()).hexdigest(),model_ok=mok,ok=ok,sheet=pp,views=vs)
  finally:close(s,d)
 finally:
  if prop(s,'GetDocumentCount'):close(s,doc)
