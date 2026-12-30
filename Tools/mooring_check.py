"""Validate the two dense rope meshes on the actual exported quay under Moored.cginc motion."""
from clearance import read,region,overlap
import numpy as np
from math import cos,sin
from mooring import origin,lines,layout,RAD
def float_aboard(v,h):
    q=v.astype(float)-origin
    k=np.clip((-22.94-v[...,2])/.87,0,1)
    for j,l,t in [(1,2,.043*sin(1.789*h+.03)+.011*cos(1.434*h)),(0,1,.019*sin(1.426*h-.27)+.006*sin(h*2.133+.5)),(0,2,.0094*sin(.519*h))]:
        q[...,j],q[...,l]=q[...,j]*cos(t)-q[...,l]*sin(t),q[...,j]*sin(t)+q[...,l]*cos(t)
    q+=origin+np.array([.039*sin(.773*h),.064*sin(h*1.434+1.29)+.021*sin(h*2.133-.73),.077*sin(.631*h-1.99)])
    return np.ascontiguousarray(v+(q-v)*(k*k*(3-2*k)*.098)[...,None],np.float32)
def check():
    plan,groups=read()
    v,t=groups['24 South harbour','Trawler']
    isline=(v[:,11]==-7)&(v[:,8]==170)
    copper=(v[:,8]==227)&(v[:,9]==196)&(v[:,10]==144)
    model=v[t[(~isline[t]&~copper[t]).all(axis=1)],:3]
    for spec in lines:
        name,_,_,_,_=spec
        a,b,g,angle,points,*_=layout(spec)
        mask=isline&((v[:,0]<-6) if name=='stern' else (v[:,0]>-6))
        p=v[mask,:3].reshape(-1,15,3)
        assert len(p)==len(points)
        assert abs(p[:,:14].mean(1)-np.array(points)).max()<2e-5
        assert abs(np.linalg.norm(p-np.array(points)[:,None],axis=-1)-RAD).max()<2e-5
        mesh=v[t[mask[t].all(axis=1)],:3]
        assert len(mesh)==(len(points)-1)*14*2
        lo=mesh.min((0,1))-.05;hi=mesh.max((0,1))+.05
        fixed=[]
        for k,group in groups.items():
            if k[1]=='Trawler' or not k[0].startswith(('20 ','24 ','23 ','27 ')):continue
            sub=region(group,lo,hi)
            if len(sub):fixed.append(sub)
        fixed=np.vstack(fixed)
        hull=model[np.all((model.min(axis=1)<hi)&(model.max(axis=1)>lo),axis=1)]
        over=mesh.reshape(-1,3);over=over[(over[:,2]>=-22.858)&(over[:,2]<=-22.586)]
        gap=over[:,1].min()-.0205
        print('%s / %d triangles / min gap to stone curb %.1f mm'%(name,len(mesh),gap*1000))
        assert gap>.14 and mesh[:,:,0].max()<-2.06
        for h in [None,*np.linspace(0,90,64)]:
            active=float_aboard(mesh,h) if h is not None else mesh
            floating=float_aboard(hull,h) if h is not None else hull
            for target,other in [('quay and fittings',fixed),('boat and fittings',floating)]:
                pts=overlap(active,other)
                if len(pts):raise RuntimeError((name,h,target,len(pts),pts.min(0),pts.max(0)))
        print('PASS   65 poses with no rope intersections against %d fixed and %d moving triangles, clear stair passage.'%(len(fixed),len(hull)))
    # The 16 spliced fender ropes must stay in front of the vertical wall.
    all_v=[v[(v[:,8:11]==[176,138,98]).all(1),:3] for k,(v,t) in groups.items() if k[0].startswith('20 Fishing') and k[1]=='Paint']
    ends=np.vstack(all_v)
    assert len(ends)==16*13*10 and ends[:,2].max()< -22.844 and ends[:,1].max()<-.085
    print('PASS   All 16 fender lashings outside wall and below curb.')
if __name__=='__main__':check()
