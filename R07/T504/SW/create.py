from common import *
from platform8 import co,WEB,commands
import drive
def create(sw,i):
 f=piece(i)
 assert not f.exists()
 d=new(sw,1)
 try:
  if i<5:
   if not co and i in (0,3):
    import cone8
    cone8.build(sw,d,i)
   else:
    drive.build(sw,d,i)
   if i in WEB:
    import webcut
    webcut.cut(d,i)
   if i in (0,1,2):
    import tool8
    tool8.screwends(d,i)
  elif i==18 or i>=91:
   if i in (97,98):
    import hbody8
    hbody8.build(sw,d,i==98)
   else:
    import extras8
    extras8.build(d,i)
  else:
   import rings
   rings.build(sw,d,i)
  appearance(d,i)
  d.ClearSelection2(True);view(d,7)
  assert d.ForceRebuild3(False)
  measure(d)
  save(d,f)
 finally:close(sw,d)
