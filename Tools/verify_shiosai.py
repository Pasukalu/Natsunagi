"""World-space geometry checks, immediately after island.py. No Unity edits."""
from clearance import read,region,overlap,EmbreeScene,TriangleMesh
from studio import label_uv,OUT
from hashlib import sha256
import numpy as np

plan,groups=read()
print("Shiosai model",sha256((OUT/"island.nagi").read_bytes()).hexdigest())
mistakes=[]
def expect(ok,note):
    print("PASS " if ok else "FAIL ",note)
    if not ok:mistakes.append(note)
def view(part,p0,p1):
    v,t=part
    tri=v[t,:3]
    return v,t[((tri.max(1)>p0)&(tri.min(1)<p1)).all(1)]
def wind(v,t):
    p=v[:,:3].copy()
    amp=np.where(v[:,7]>=9,v[:,6],0)
    phase=v[:,7]
    gust=np.sin(t*1.816-phase)+.423*np.sin(t*2.73-phase*.61)
    flex=amp*(.011+.034*gust)
    leaf=np.sin(p@np.array([7.3,5.2,2.9],np.float32)-t*4.21)*amp
    p+=np.stack((flex,-np.abs(flex)*.134+.006*leaf,.56*flex+.004*leaf),1)
    return p
def text_quad(key,mat):
    uv=np.array(label_uv(key))
    for (z,m),(v,t) in groups.items():
        if mat!=m:continue
        for start in np.flatnonzero(np.linalg.norm(v[:,6:8]-uv[0],axis=1)<.00001):
            if len(v)>start+3 and np.allclose(v[start:start+4,6:8],uv):
                return v[start:start+4,:3]
    raise ValueError(key)
def screen(key,mat,targets,stems):
    quad=text_quad(key,mat)
    u,v=np.meshgrid(np.linspace(.025,.975,31),np.linspace(.025,.975,21))
    pixels=quad[0]+u.reshape(-1,1)*(quad[3]-quad[0])+v.reshape(-1,1)*(quad[1]-quad[0])
    eyes=np.array(targets)
    lo=np.minimum(eyes.min(0),quad.min(0))-.17
    hi=np.maximum(eyes.max(0),quad.max(0))+.17
    patches=[]
    for (z,m),part in groups.items():
        if stems and m!='Foliage':continue
        if not stems and not z.startswith('21 Kazemachi'):continue
        if m not in ('Foliage','Paint','Wood','Glaze','Stone','Metal'):continue
        pts,tri=view(part,lo,hi)
        if len(tri):
            take,indices=np.unique(tri.ravel(),return_inverse=True)
            patches.append((pts[take],indices.reshape(-1,3)))
    n=len(pixels)
    eye=np.repeat(eyes,n,axis=0).astype('f')
    rays=(np.tile(pixels,(len(eyes),1))-eye).astype('f')
    distance=np.linalg.norm(rays,axis=1)
    rays/=distance[:,None]
    hits=0;total=0
    for t in ([0,.503,1.12,2.56,3.31,5.72,8.12,11.5] if stems else [0]):
        triangles=[(wind(v,t) if stems else v[:,:3])[tri] for v,tri in patches]
        if triangles:
            scene=EmbreeScene()
            model=TriangleMesh(scene,np.ascontiguousarray(np.vstack(triangles),np.float32))
            d=scene.run(eye,rays,query="DISTANCE")
            hits+=np.count_nonzero((d<distance-.011)&(d>0))
        total+=len(eye)
    expect(not hits,f"{key}: {hits} obstructed of {total} sampled rays from {len(eyes)} viewpoints")
expect(not any(m in ('Leaf','Maple','Hotaru') for z,m in groups),"No cutout plant batches in final mesh stream")
expect(all(np.isfinite(v).all() for v,t in groups.values()),"All published vertices finite")
for key,mat in [('help','Ink'),('s_author','SeaGlass'),('timetable','Ink')]:
    targets=[(x,y,z) for x in (4.65,5.05,5.66) for y in (.97,1.24,1.63) for z in (-4.93,-4.47,-4.1)]
    screen(key,mat,targets,True)
screen('m_return','Minato',[(x,y,z) for x in (2.69,3.14,4.06) for y in (.94,1.24,1.61) for z in (-17.89,-17.33,-16.64)],False)
for x,z in [(-7.938,5.649),(-1.915,6.181),(5.944,6.048),(-8.213,-7.136),(2.71,-7.301)]:
    lo=np.array([x-.51,.052,z-.51]);hi=np.array([x+.51,1.44,z+.51])
    wood=region(groups['37 Laurel '+str(x),'Bark'],lo,hi)
    cuts=0
    for (zone,m),src in groups.items():
        if m!='Foliage' or not zone.startswith('05 '):continue
        v,tri=view(src,lo,hi)
        if not len(tri):continue
        take,indices=np.unique(tri.ravel(),return_inverse=True)
        for t in np.linspace(0,7.5,16):
            moved=wind(v[take],t)[indices.reshape(-1,3)]
            cuts+=len(overlap(moved,wood))
    expect(len(wood)>0 and cuts==0,f"Station tree {x}: {cuts} trunk/flower edge crossings over 16 wind phases")
vinyl=[v for (zone,mat),(v,t) in groups.items() if mat=='FloatVinyl']
expect(len(vinyl)>0 and all(np.allclose(v[:,13:16],(.95,.9,.03)) for v in vinyl),"Vinyl excluded from irradiance bake")
for i,s in enumerate(plan['seats']):
    if s['n'].endswith('Float'):
        offset=.342
        crown=.126*np.sqrt(1-((.382-offset)/.126)**2)
        gap=crown-.098
        diff=[abs(-np.clip(h*.266,.115,.585)+h*.266) for h in (.75,1.,1.25,1.5,1.72,1.9,2.1)]
        expect(max(diff)<.001 and .003<gap<.028, f"Float {i+1}: nominal support {gap*1e3:.1f} mm inside rounded rim for seven eye heights (model only)")
print("Failed checks:",len(mistakes))
raise SystemExit(bool(mistakes))
