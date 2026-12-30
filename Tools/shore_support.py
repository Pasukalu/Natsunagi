"""Sample projected support inside the island safety barriers at 5 cm intervals."""
from pathlib import Path
import json, math
import numpy as np
root=Path(__file__).resolve().parents[1]
from shoreline import outer, divider
p=json.loads((root/'Natsunagi/Assets/Nagi/Editor/Plan.json').read_text(encoding='utf-8-sig'))
names={'Quay','Port and garden paths','Pier','Veranda','Wind garden deck','Summer Maru deck','Summer Maru gangway','Station track bed','Viaduct track bed','Lookout stairs','West pier deck','Harbour sea floor','Jetty sea floor','Jetty ramp','Harbour ramp','Beacon pavement','Net steps lower','Net steps turn','Net steps upper','Floor','Carriage floor','Crossing deck','Crossing approach'}
x,z=np.meshgrid(np.arange(-17.0,17.4,.05),np.arange(-44.14,24.68,.05))
def within(chain):
 hit=np.zeros(x.shape,bool)
 for (a,b),(c,d) in zip(chain,chain[1:]+chain[:1]):
  if b!=d:hit^=((b>z)!=(d>z))&(x<a+(c-a)*(z-b)/(d-b))
 return hit
valid=within(outer)&~within(divider)
x=x[valid];z=z[valid]
support=np.full(x.shape,10000.)
blocked=np.zeros(x.shape,bool)
for s in p['solid']:
 wall=s['n'] in ('Deep water limit','Shallows divider')
 if not wall and s['n'] not in names:continue
 a,_,b=s['p'];l,h,w=s['d']
 c=math.cos(math.radians(s['y']));u=math.sin(math.radians(s['y']))
 dx=abs((x-a)*c-(z-b)*u)-l/2
 dz=abs((x-a)*u+(z-b)*c)-w/2*math.cos(math.radians(s['pitch']))
 dist=np.maximum(dx,0)**2+np.maximum(dz,0)**2
 if wall: blocked|=dist<.19**2
 else:support=np.minimum(support,dist)
mask=(~blocked)&(support>.08**2)
print('samples',(~blocked).sum(),'gap over 8cm',mask.sum(),'max',round(np.sqrt(support[~blocked].max()),4))
if mask.any():print(np.unique(np.stack((x[mask],z[mask]),axis=1).round(0),axis=0)[:14].tolist())
if mask.any(): raise SystemExit(1)

