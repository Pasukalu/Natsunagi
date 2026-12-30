"""Check final exported mesh edges, including shutter travel and wind allowance.
Uses the same embreex and numpy dependencies as the original generator.
All values refer to render geometry in metres, independent of player collision.
"""
from studio import ROOT,OUT,EmbreeScene,TriangleMesh,np,struct,json
from hashlib import sha256
import sys

def read():
    with (OUT/'island.nagi').open('rb') as f:
        def num(): return struct.unpack('<i',f.read(4))[0]
        def text():return f.read(num()).decode('utf8')
        assert num()==7
        f.seek(num()**2*3,1)
        plan=json.loads(text()); groups={}
        for _ in range(num()):
            area=text();material=text()
            n=num();t=num()
            vert=np.fromfile(f,dtype='<f4',count=n*16).reshape(-1,16)
            idx=np.fromfile(f,dtype='<i4',count=t).reshape(-1,3)
            groups[area,material]=vert,idx
        assert not f.read(1)
    return plan,groups

def region(part,lo,hi):
    v,t=part
    p=v[t,:3]
    return p[np.all((p.min(axis=1)<hi)&(p.max(axis=1)>lo),axis=1)]

def hits(tri,other):
    if not len(other) or not len(tri):return np.empty((0,3))
    s=EmbreeScene()
    model=TriangleMesh(s,np.ascontiguousarray(other,np.float32))
    a=tri.reshape(-1,3)
    vec=(np.roll(tri,1,axis=1)-tri).reshape(-1,3)
    length=np.linalg.norm(vec,axis=1)
    n=vec/np.maximum(length[:,None],.00000001)
    d=s.run(np.ascontiguousarray(a,np.float32),np.ascontiguousarray(n,np.float32),query='DISTANCE')
    valid=(d>1.e-5)&(d<length-1.e-5)
    return a[valid]+n[valid]*d[valid,None]

def overlap(a,b):
    return np.vstack((hits(a,b),hits(b,a)))

def run():
    plan,groups=read()
    print('Natsunagi / geometry and travel / source SHA256',sha256((OUT/'island.nagi').read_bytes()).hexdigest())
    failures=[]
    def check(ok,msg):
        print('PASS' if ok else 'FAIL',msg)
        if not ok:failures.append(msg)
    for name,axis,wall,sill in [('TeaSash',0,2.2,.572),('WestSash',2,-7.6,.58)]:
        v,t=groups['35 '+name,name]
        normal=2-axis
        p=v[:,:3].copy()
        lo,hi=p.min(axis=0)-.022,p.max(axis=0)+.022
        if normal==2: hi[2]=2.11
        else:lo[0]=-7.51
        hi[1]=2.391
        # Exclude threaded headers fastened inside the upper rail.
        t=t[np.all(p[t,1]<2.397,axis=1)]
        obstacles={}
        for (area,m),data in groups.items():
            if area=='Water reflections' or area=='35 '+name or m in ('Halo','Stars','Vapour','Chit'):continue
            q=region(data,lo,hi)
            if len(q):obstacles[area+' / '+m]=q
        print(name,'nearby mesh batches',list(obstacles))
        worst=1000.;bad={}
        for step in np.linspace(0,1,17):
            for wind in (-.012,0,.012):
                xyz=p.copy()
                xyz[:,axis]+=v[:,12]*step
                xyz[:,normal]+=wind
                gap=np.abs(xyz[:,normal]-wall)-.218
                worst=min(worst,gap.min())
                a=xyz[t]
                for title,q in obstacles.items():
                    cut=overlap(a,q)
                    if len(cut):bad[title]=cut[0].round(4).tolist()
        check(worst>.04,f'{name}: {worst*1000:.1f} mm minimum clearance to the plane of the sill, including full +/-12 mm travel allowance')
        check(not bad,f'{name}: 17 draw positions x 3 wind offsets, intersected solid meshes below header: {bad}')
    for (area,m),(v,t) in groups.items():
        if m not in ('Camphor','Komorebi'):continue
        pts=v[:,:3]
        shape=27 if m=='Komorebi' else 9
        leaves=pts.reshape(-1,shape,3)
        root=leaves[:,1]
        spine=leaves[:,14 if shape==27 else 5]-root
        breadth=leaves[:,6 if shape==27 else 3]-leaves[:,22 if shape==27 else 7]
        ratio=np.linalg.norm(np.cross(spine,breadth),axis=1)/np.maximum(np.sum(spine*spine,axis=1),1e-8)
        check(ratio.min()>(.55 if shape==27 else .215),f'{area}: min projected blade width / midrib {ratio.min():.3f}')
        check(len(leaves)>900 and np.isfinite(pts).all() and (np.ptp(leaves,axis=1).max(axis=1)>.035).mean()>.95,
              f'{area}: {len(leaves)} individual non-billboard blades')
        geo=[pts[t]]
        for key in ('Sprig','Bark','Wood'):
            if (area,key) not in groups:continue
            v2,t2=groups[area,key]
            seg=v2[t2,:3]
            geo.append(seg[np.any(seg[:,:,1]>.324,axis=1)])
        tree=np.vstack(geo)
        lo,hi=tree.min(axis=(0,1))-.04,tree.max(axis=(0,1))+.04
        issues={}
        for (zone,mat),data in groups.items():
            if not zone.startswith(('01 ','02 ','21 ','22 ','04 ','03 ','35 ','05 ','19 ','06 ','20 ')) or mat not in ('Wood','Paint','Glass','Kawara','Moonrise','Minato','Bark'):continue
            q=region(data,lo,hi)
            if len(q)==0:continue
            cut=overlap(tree,q)
            cut=cut[cut[:,1]>.32]
            if len(cut):issues[zone+' / '+mat]=(len(cut),cut[0].round(3).tolist())
        check(not issues,area+' canopy vs nearby architecture '+str(issues))
    # Above the lip, the iris and fern beds must leave the paper chambers clear.
    for x,y,z,s in [(-15.703,.223,-15.163,1.064),(-9.16,.011,-11.539,.911),(-9.584,.011,-14.416,.911),(-12.739,.011,-18.519,.911)]:
        c=np.array([x,y,z])
        lamp=region(groups['22 Shione garden','Glow'],c+[-.23,.33,-.23],c+[.23,.72,.23])
        cuts=0
        for (zone,mat),part in groups.items():
            if not zone.startswith('22 Shione garden') or mat not in ['Hotaru','Foliage','Leaf']:continue
            petals=region(part,c+[-.25,.33,-.25],c+[.25,.72,.25])
            cuts+=len(overlap(lamp,petals))
        check(len(lamp)>0 and cuts==0,f'Garden lantern {x}, {z}: {cuts} crossings into paper screen')
    print('Failed checks:',len(failures))
    return bool(failures)

if __name__=='__main__':sys.exit(run())
