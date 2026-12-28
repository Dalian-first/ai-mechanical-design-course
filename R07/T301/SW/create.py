from common import *
import drive,housing
def create(sw,i):
 f=piece(i)
 if f.exists():
  d=load(sw,f,1,False)
  try:
   appearance(d,i);e=iv();w=iv()
   if not d.Save3(1,e,w):raise ValueError('save material')
  finally:close(sw,d)
  return
 d=new(sw,1)
 try:
  if i<5:
   drive.build(sw,d,i)
   if i in (3,4):
    import webcut
    webcut.cut(d,i)
   if i in (0,2):
    import stop
    stop.build(sw,d,i)
  elif i in (114,150):
   import seal
   seal.build(sw,d,i)
  elif i in (158,159):
   import stop
   stop.build(sw,d,i)
  elif i in range(5,91):
   import rings
   rings.build(sw,d,i)
  elif i in [97,98]: housing.build(sw,d,i==98)
  else:
   import aux_parts
   aux_parts.build(sw,d,i)
  appearance(d,i)
  d.ClearSelection2(True);view(d,7)
  say('rebuild',d.ForceRebuild3(False))
  measure(d)
  save(d,f)
 finally:close(sw,d)
