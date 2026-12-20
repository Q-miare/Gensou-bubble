"""Attach the guide to stable road IDs. Rooms inherit their entrance's route."""
import json
from pathlib import Path
from math import dist
INSIDE={
'scarlet':'clock library scarlet-clock-02 rope-clock-01 library-scarlet-01 library-scarlet-02',
'scarletGate':'mist-docks-03 docks-scarlet-01',
'eientei':'corridor bamboo-eientei-02 bamboo-eientei-04 pharma-eientei-01',
'yume':'cave','shinsen':'sen sen-shinsen-01 sen-shinsen-02',
'ship':'hold springcloud-ship-02 ship-hold-01',
'villa':'kasen','sky':'heaven','hakugyoku':'stairs sakura winter stairs-hakugyoku-02 sakura-hakugyoku-04',
'garden':'haniwa animal-garden-02 haniwa-garden-02',
'blood':'oil','oldM':'pan','ellen':'oldShip','hallM':'oldSilent','doorW':'door1 door4','doorE':'door2 door3',
'torifune':'ama green torifune-green-01','hakurei':'torii-hakurei-01 torii-hakurei-02 eastSpring-hakurei-02 hakurei-boundary-01 hakurei-boundary-02',
'kourin':'grass-kourin-01','muenzuka':'saishi-muenzuka-03','kappa':'kappa-genbu-01',
'fall':'fall-frog-01 tengu-fall-02','mountain':'mountain-wind-01','mine':'mine-casino-01',
'moriya':'rope-moriya-03 moriya-autumn-01','sanct':'maze-sanct-03','asama':'asama-autumn-01',
'temple':'farm-temple-01 temple-paddy-01','summit':'heaven-summit-01','castle':'party-castle-02 castle-storm-02',
'palace':'kyuto-palace-02 palace-firepit-01 palace-blood-01','hokkai':'hokkai-makai-02','wheel':'dream-wheel-02',
'dream':'kaian-dream-03','moon':'watatsuki-moon-02','capital':'capital-school2-01 capital-school2-02',
'rail':'kyoto-rail-02 rail-tokyo-02','hell':'hell-hellway-02','shore':'beastway-shore-03',
'oldShrine':'oldE oldHill oldSky','makaiE':'mSpace illusion','air':'summer storm party','sea':'moon-sea-03 near-sea-03',
}
NEAR={'gateN-grass-01':'vN','honey-sun-02':'sun','mistgate-makai-01':'makai',
'larva':'magic','forestline':'mountain','roof':'tengu','autumn':'moriya','maze':'sanct','lilypath':'lily',
'springcloud':'ship','mStreet':'oldM','reima':'hallM','redstar':'dream','near':'sea',
'ruins':'oldM','fallen':'oldM','snow':'oldM','dreamM':'hallM','lakeM':'hallM','oldH':'oldShrine','oldHok':'oldShrine','oldFire':'hallM',
'peony-cliff-02':'cliff','maze-sanct-01':'sanct','cave-sen-02':'shinsen','watatsuki-near-04':'sea','check-capital-01':'capital'}
def restore(P):
 book=json.loads((Path(__file__).resolve().parents[1]/'inputs/catalog.json').read_text(encoding='utf8'))
 def entry(k):
  return {f:v for f,v in book[k].items() if f not in ('zone','kind')}
 used=set()
 for k,p in P.items():
  if not p.get('cite'):
   assert p['kind']=='gain'
   p.pop('note',None)
   continue
  p.update(entry(k));used.add(k)
 for key,items in INSIDE.items():
  P[key]['inside']=[entry(s) for s in items.split()]
  used.update(items.split())
 for key in 'tower old-kyuto-03 mGate'.split():
  parent={'tower':'aW','old-kyuto-03':'kyutoE','mGate':'makaiE'}[key]
  P[parent].update({k:v for k,v in entry(key).items() if k!='id'})
  used.add(key)
 for k,d in book.items():
  if k in used:continue
  target=NEAR.get(k,k.split('-')[0])
  p=P[target]
  candidates=[s for s in P.values() if not s.get('cite') and s['zone']==p['zone'] and not s.get('note')]
  def score(s):return dist(p['xy'],s['xy'])+.2*(len(s['links'])==2)
  if candidates and score(min(candidates,key=score))<15:
   n=min(candidates,key=score)
   n.update({f:v for f,v in entry(k).items() if f!='id'})
   n['kind']='property' if d['kind']=='property' else 'event'
   n['guideId']=k
  else:p.setdefault('inside',[]).append(entry(k))
 print('GUIDE',sum(bool(n.get('cite')) for n in P.values()),'on board,',sum(len(n.get('inside',[])) for n in P.values()),'related')
