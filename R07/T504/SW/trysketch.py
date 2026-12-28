from common import *
@contextmanager
def prefs(sw):
 old={n:sw.GetUserPreferenceToggle(n) for n in (10,100,101,469)}
 try:
  for n,v in [(10,False),(100,False),(101,True),(469,False)]:sw.SetUserPreferenceToggle(n,v)
  yield
 finally:
  for n,v in old.items():sw.SetUserPreferenceToggle(n,v)
def state(sk):
 return [prop(sk,'GetConstrainedStatus'),sk.RelationManager.GetRelationsCount(0),prop(sk,'GetSketchPointsCount2')]
