"""Sliding pair of real pleated panels. The open and closed positions share the
same rail and are interpolated by Enamel. Local +Z is always towards the glass."""
from props import *

def window(origin, yaw0, span, drop, key, label, index):
    saved=rnd.getstate()
    try:
        rnd.seed(233+index)
        with at(origin,yaw0),batch('35 '+key):
            # Rear of the box rail sits 25 cm inside the wall. End brackets meet
            # the top sash. Pleat headers run inside the recessed lower groove.
            board((0,.042,0),(span+.164,.068,.12),nut)
            for side in (-1,1):
                board((0,.007,side*.051),(span+.162,.039,.019),oak)
                arch((side*(span*.5+.084),.032,0),(.029,.087,.132),.01,brass)
                for x in [span*.5-.077,.416]:
                    board((side*x,.046,.174),(.048,.044,.312),bark)
                    box((side*x,.043,.272),(.079,.083,.016),gold)
                # Looped pull cord and a glazed drop. It remains in reach
                # when the leaf is closed. No static straps through moving fabric.
                x=side*(span*.5-.113)
                a=V(x,.017,-.084)
                pipe(a,a+Z*.042,.013,brass,n=8,cap=True)
                for j in (-1,1):
                    cord([a+X*j*.006,a+V(.016*j,-.531,-.011),a+V(0,-1.01,-.015)],.0036,'dbb778',n=5)
                with at(a+V(0,-1.01,-.015)):
                    lathe(O,[(.001,-.099),(.022,-.085),(.024,-.037),(.012,-.011),(.003,.0)],indigo,'Glaze',15)
                    for t in [-.074,-.067,-.036]:
                        cyl((0,t,0),.0244,.0035,gold,n=15,cap=False)
                    orb((0,-.098,0),(.017,.018,.017),'ffc979',n=10,m=6)
                meta.setdefault('comfort',[]).append(dict(n=key+' pull '+str(side),index=index,
                    p=w(a+V(0,-.92,-.015)).tolist(),d=[.26,.72,.168],y=yaw(),label=label))
                # A 9 mm lap with a separate track offset at the center join.
                pt=[];uv=[];tri=[];slide=[];colour=[]
                nx,ny=84,23
                for j in range(ny+1):
                    t=j/ny
                    gather=1-.337*np.exp(-((t-.572)/.178)**2)
                    width=(.55 if index==0 else .47)*gather
                    for i in range(nx+1):
                        u=i/nx
                        wave=u*14*pi+.42*sin(t*pi*1.5+u*7)+.28*t
                        fold=sin(wave)
                        xOpen=side*(span*.5-u*width-.035*(1-gather))
                        xShut=side*(span*.5-u*(span*.5+.0045))
                        depth=(.028+.011*t)*fold+.006*sin(19*u+5*t)+side*.013*u**10
                        y=-drop*t+t*t*(.008*fold+.013*cos(16*u))+.013*(1-t)
                        pt.append((xOpen,y,depth))
                        slide.append((-1,xShut-xOpen))
                        uv.append((u,t))
                        colour.append(rgb('f6f3ef')*(.861-.073*fold))
                        if i and j:
                            b=len(pt)-1
                            tri.extend([(b-nx-2,b-1,b),(b-nx-2,b,b-nx-1)])
                grid=np.array(pt).reshape(ny+1,nx+1,3)
                ns=unit(np.cross(np.gradient(grid,axis=0),np.gradient(grid,axis=1)))*side
                part=mesh(pt,tri,np.array(colour),key,uv,ns.reshape(-1,3))
                part.lm=np.array(slide)
                # 12 mm maximum wind displacement. Keep even the outward peaks
                # at least 40 mm clear of the projecting sill at every animation phase.
                gap=-grid[:,:,2].max()+.35-.218-.012
                assert gap>.04,(key,gap)
    finally:
        rnd.setstate(saved)

