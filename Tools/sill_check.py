"""Check facing rectangles and coverage around both sliding-door sills."""
from clearance import read, np

def check(plan,groups):
    for entry in [s for s in plan['craft'] if s['index']==0]:
        name=entry['n']
        origin=np.asarray(entry['p'])+[0,-1.211,.213]
        def quads(shift):
            for (zone,material),(vertices,indices) in groups.items():
                if not zone.startswith(('21 Kazemachi','42 Aizome','43 Shipyard','Craft '+name)):continue
                if material not in ('Paint','Wood','Glaze'):continue
                offset=shift if zone=='Craft '+name else 0.
                # All planar boards are submitted as (a,b,c), (a,c,d).
                it=indices.astype(np.int64)
                q=np.flatnonzero((it[:-1,0]==it[1:,0])&(it[:-1,1]==it[:-1,0]+1)&(it[:-1,2]==it[:-1,0]+2)&
                                 (it[1:,1]==it[:-1,0]+2)&(it[1:,2]==it[:-1,0]+3))
                if not len(q):continue
                pts=(vertices[it[q,0,None]+np.arange(4),:3]-origin)*[-1,1,-1]+[offset,0,0]
                lo=pts.min(1);hi=pts.max(1)
                for i in np.flatnonzero(((hi>[-.604,.095,-.58])&(lo<[.604,2.215,.356])).all(1)&
                                         ((hi-lo<.00001).sum(1)==1)):
                    axis=np.argmin(hi[i]-lo[i])
                    n=np.cross(pts[i,1]-pts[i,0],pts[i,2]-pts[i,0])
                    yield axis,np.sign(n[axis]),lo[i],hi[i],zone+' '+material
        for slide in (0,1.26):
            surfaces=list(quads(slide))
            tops=[(lo,hi) for ax,sign,lo,hi,_ in surfaces if ax==1 and sign==1 and abs(lo[1]-.2)<1.e-5]
            fail=0;area=0
            for i,(axis,sign,lo,hi,label) in enumerate(surfaces):
                for ax,sg,a,b,other in surfaces[i+1:]:
                    if ax!=axis or sg!=sign or abs(lo[axis]-a[axis])>.00001:continue
                    low=np.maximum(lo,a);high=np.minimum(hi,b)
                    delta=np.delete(high-low,axis)
                    if min(delta)>.00002:
                        fail+=1; area+=np.prod(delta)
                        if fail<6:print('OVERLAP',label,other,low.round(5),high.round(5))
            print(name,'slide',slide,'coincident faces',fail,'area cm2',round(area*10000,2))
            if fail:yield name
            # Allow for the 2mm-high dark transition slat at each join.
            x,z=np.meshgrid(np.arange(-.56,.561,.004),np.arange(-.568,.19,.001))
            cover=np.zeros_like(x,dtype=int)
            for a,b in tops:cover+=((x>=a[0])&(x<=b[0])&(z>=a[2])&(z<=b[2]))
            gaps=cover==0
            for ax,sign,lo,hi,_ in surfaces:
                if ax==1 and sign==1 and .201<lo[1]<.204:
                    gaps&=~((x>=lo[0])&(x<=hi[0])&(z>=lo[2])&(z<=hi[2]))
            if gaps.any() or cover.max()>1:
                print('Uncovered samples',gaps.sum(),'double covered',np.sum(cover>1))
                yield name

if __name__=='__main__':
    raise SystemExit(int(bool(list(check(*read())))))
