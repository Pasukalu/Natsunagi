"""Compare both lagoon meshes, visitor response images and the approved shell timetable."""
from clearance import read, np
from pathlib import Path
from PIL import Image
import hashlib, wave
base=Path(__file__).resolve().parents[1]
root=base/'QA/Tide/Reef'
def check(ok,desc):
    if not ok:raise RuntimeError(desc)
    print('PASS',desc)
plan,g=read()
v,t=g['31 Tide pools','Shoal']
print('island',hashlib.sha256((base/'Work/island.nagi').read_bytes()).hexdigest())
check(len(plan["lagoons"])==2 and len(t)>300000,'Two coves, %d triangles in the shared marine-life mesh'%len(t))
for j,name in enumerate(['Jetty','Harbour']):
    zone=v[v[:,15]>0] if j==0 else v[v[:,15]<0]
    f=zone[(zone[:,7]>=0)&(zone[:,7]<6)]
    identity=f[:,[6,7,11,12,13,14,15]]
    fish,ix,cnt=np.unique(identity,axis=0,return_inverse=True,return_counts=True)
    check(len(fish)==[26,27][j] and len(set(fish[:,3]))==5 and min(cnt)>450,name+' %d individual fish with five school centres'%len(fish))
    shadow=zone[zone[:,7]>=10][:,[6,7,11,12,13,14,15]].copy()
    shadow[:,1]-=10
    check(np.array_equal(np.unique(shadow,axis=0),fish),name+' all contact shadows use the matching swim paths')
    for k,desc in [(2,'eelgrass'),(3,'sea fans and anemones'),(4,'crabs'),(5,'plankton')]:
        units=np.unique(zone[zone[:,7]==-k,13:],axis=0)
        check(len(units)>0,name+' %d %s anchors'%(len(units),desc))
    # Fixed clock and camera isolate the shader response from normal swimming.
    images=[np.asarray(Image.open(root/(name+'Fish'+str(k)+'.png')).convert('RGB'),dtype=np.int16) for k in range(3)]
    for i,verb in [(0,'scatter'),(1,'approach')]:
        changes=np.abs(images[i]-images[i+1]).max(2)
        pixels=(changes>14).sum()
        check(500<pixels<.39*changes.size,name+' '+verb+': %d visibly changed pixels'%pixels)
    rad=np.linspace(0,360,3601)[:,None]
    phase,kind,scale,lane,x,y,z=fish.T
    a=rad*(.438+.031*lane)+lane*1.624
    a=(1-2*(lane%2))*(a+.123*np.sin(a*1.41)+phase+.068*np.sin(phase*3.17+a*1.74))
    X=np.cos(a)*(.84+.137*np.sin(phase*2.73))
    Z=np.sin(a)*(.601+.082*np.cos(phase*3.1))+.134*np.sin(a*2.31+lane)*np.cos(a)
    if j==0:X,Z=Z,-X
    pos=np.stack([X+x,Z+z],axis=-1)
    lo,hi=(np.array([11.45,15.13]),np.array([17.04,24.38])) if j==0 else (np.array([-1.42,-32.98]),np.array([6.29,-27.39]))
    low=np.maximum(0,lo+.34-pos);high=np.maximum(0,pos-hi+.34)
    pos+=low*low/(.34+low)-high*high/(.34+high)
    check(((pos>=lo)&(pos<=hi)).all(),name+' %d patrol positions inside buoy bounds'%(len(rad)*len(fish)))
    check(f[:,1].min()-.034>-1.677 and f[:,1].max()+.034< -1.177,name+' fins clear the seabed and surface during swim stroke')
shells=plan['shells']
check(len(shells)==75 and all(b['angle']-a['angle']>4.86 for a,b in zip(shells,shells[4:])),'75 scheduled shells clear the previous four GPU lanes')
with wave.open(str(base/'Natsunagi/Assets/Nagi/Art/Hanabi.wav'),'rb') as w:
    check(w.getnframes()==w.getframerate()*120 and plan['festival']['width']==120,'120 second sound and visual duration')
print('Failed checks: 0')
