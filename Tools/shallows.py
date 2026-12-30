"""Two buoy-marked coves. The same slope supports PC, VR and short avatars.
The steps are dressed over a single continuous walkable ramp, with no teleport."""
from coast import *
TIDE=-1.177
RING_SEGMENTS=14  # subdivisions per colour panel
RING_SECTION=40
BOTTOM=-1.677
RUN=4.26
def stone(p,d,c='b8b3a3',n=9):
    with at(p,r(-48,51),r(-11,17),r(-19,11)):
        q=orb(O,d,shade(c,.107),'Cliff',n,5,.71)
        q.p+=np.sin(q.p@np.array([[4.3,1.4,7.6],[1.9,3.5,3.8],[2.4,8.2,3.1]]))*(min(d)*.057)

from foreshore import shingle

def shell(p,scale,angle):
    # A scallop has a continuous fluted rim. Both neighbours share the same
    # edge vertices all the way back to the hinge, even on the narrow pleats.
    with at(p,angle):
        tone=choice(['ee8560','eec68b','efa490','fcf3d1'])
        n=16
        q=[O];tris=[];tones=[tint(tone,.71)]
        for j in range(n+1):
            a=-1.13+j*2.26/n
            lip=.83+.168*cos(2*a)+.029*(j%2)
            q.append(V(.62*sin(a)*lip,.133+.048*(j%2),.62*cos(a)*lip)*scale)
            q.append(V(sin(a)*lip,.007+.029*(j%2),cos(a)*lip)*scale)
            tones.extend((tint(tone,.83+.17*(j%2)),tint(tone,.38,'fff0c3')))
            if j:
                i=2*j+1
                tris.extend(((0,i-2,i),(i-2,i-1,i),(i-1,i+1,i)))
        mesh(q,tris,np.asarray(tones),'Paint',n=Y)
        mesh([V(x,.004,z)*scale for x,z in [(-.188,-.093),(-.12,.077),(.128,.077),(.183,-.093)]],QUAD,'fdc29c',n=Y)

def sea_star(p,s,angle,tone):
    # Five asymmetric arms with a pale raised line down the centre of each.
    with at(p,y=angle):
        q=[Y*s*.213];tones=[rgb('ffd389')];tris=[]
        for j in range(5):
            a=j*tau/5
            for da,rd,h,c in [(-.628,.381,.028,tone),(-.166,.61,.062,tone),
                              (.017,.96+.093*sin(12.8*a),.012,'ffce81'),(.166,.622,.044,tone),
                              (.016,.53,.134,'ffd08a')]:
                q.append(V(cos(a+da)*rd,h,sin(a+da)*rd)*s)
                tones.append(rgb(c))
            k=j*5+1;t=(j+1)%5*5+1
            tris.extend(((0,k+4,k),(0,t,k+4),(k,k+4,k+1),(k+1,k+4,k+2),
                         (k+2,k+4,k+3),(k+3,k+4,t)))
        mesh(q,tris,np.asarray(tones),'Paint',n=Y)

from tide_life import schools,nursery

def ring_float(p,heading,colour):
    # Double seam, recessed valve, hand loops and a transparent-looking satin
    # highlight; the seat anchor stays level for headset comfort.
    with at(p,heading):
        NOBAKE.add("FloatVinyl")
        n,m=RING_SEGMENTS,RING_SECTION
        for j in range(12):
            a,b=np.meshgrid((j+np.arange(n+1)/n)*tau/12,np.arange(m+1)*tau/m,indexing='ij')
            u=np.stack([np.cos(a),np.zeros_like(a),np.sin(a)],-1)
            normal=np.cos(b[:,:,None])*u+np.sin(b[:,:,None])*Y
            pts=.382*u+.126*normal
            ids=(np.arange(n)[:,None]*(m+1)+np.arange(m)).reshape(-1,1)
            faces=(ids+np.array([0,1,m+1,m+1,1,m+2])).reshape(-1,3)
            mesh(pts.reshape(-1,3),faces,colour if j%3 else 'fff3cd','FloatVinyl',n=normal.reshape(-1,3))
        # Heat-welded flange outside the wall, clear of the inner curve.
        torus(O,.509,.0023,iv,'FloatVinyl',12*n,7)
        for j in (-1,1):
            grip=[(.106,-.107)]+[(.136+.029*sin(a),-.078-.029*cos(a)) for a in np.linspace(0,pi/2,9)]
            grip+= [(vy,-vz) for vy,vz in reversed(grip)]
            cord([(j*(.419+.33*(vy-.106)),vy,vz) for vy,vz in grip],.014,iv,'FloatVinyl',14)
            for d in (-1,1):
                with at((j*.422,.114,d*.107),x=d*6,z=-j*23):
                    orb(O,(.064,.012,.072),iv,'FloatVinyl',n=24,m=10)
        cyl((0,.129,-.389),.019,.018,jade,'FloatVinyl',n=22)
        torus((0,.124,-.389),.025,.004,iv,'FloatVinyl',26,7)
        torus((0,.138,-.389),.015,.002,iv,'FloatVinyl',n=12,h=4)
        seat((0,.098,0),'漂浮座 · Float',(0,-.452,.835),.819)

def tide_sign(name):
    # Face into the approach, above the existing 1.06 m harbour lantern.
    # Leave 71 cm to the stair centreline at head height for either route.
    with at((1.064 if name=='Jetty' else 1.132,1.423,-.121),22):
        trim(O,.726,.305,.047,'s_dip',nut,gap=.017)
        board((0,-.643,.064),(.082,1.632,.079),plank)
        box((0,-1.358,.064),(.105,.156,.099),iron)
        for t in (-1,1):
            board((0,t*.149,0),(.747,.017,.065),oak)
            for u in (-1,1):
                pipe((.351*u,t*.131,-.024),(.351*u,t*.131,-.029),.0066,brass,n=7,cap=True)
        # A recessed strip below the eave keeps the lettering legible at
        # night without stacking a second lantern on top of the pier lamps.
        box((0,.173,.007),(.769,.032,.159),ebony)
        box((0,.192,.007),(.773,.009,.16),brass)
        box((0,.154,-.056),(.625,.009,.019),'ffe4ad','Glow',skip='ub')
        lamp((0,.092,-.106),.62,1.624)

def tide_garden(x0,x1,start,end,harbour):
    from foreshore import skerry as stone
    state=rnd.getstate()
    rnd.seed(1315 if harbour else 1834)
    # Curved granite shoulders outside the swimming lane. Let a few rocks
    # break the surface and descend in runs of smaller submerged neighbours.
    # The skerries are deliberately absent from the fishing boat's mooring.
    for side,x in [(-1,x0),(1,x1)]:
        for j in range(7):
            z=start+(j+.451+r(-.31,.28))*(end-start)/7
            span=r(.69,1.53)
            h=(.31+1.04*(.5+.5*cos(j*1.34+.76*side)))*r(.87,1.25)
            dx=side*(.286+.52*span+.16*cos(2.23*j))
            stone((x+dx,BOTTOM-.011,z),(span,h,span*r(.8,1.52)),
                  choice(['919484','c0c1ad','d1bca0','d4cdbd']),n=8)
            if j in (0,1,4,6):
                stone((x+.28*side,BOTTOM-.036,z+.32),(.747,r(.43,.83),.686),'c4b797',n=7)
        for j in range(4):
            z=end+r(.397,1.169)
            x2=x-side*(.3+.575*j+r(-.183,.212))
            h=r(.412,1.367) if j==0 else r(.23,.867)
            stone((x2,BOTTOM-.033,z),(r(.824,1.46),h,r(.69,1.094)),'c5bda1',n=8)
    for j in range(6):
        x=r(x0+.527,x1-.576);z=r(start+.76,end-.609)
        sea_star((x,BOTTOM-.009,z),r(.082,.132),r(-180,180),choice(['c66039','d7532a','db7841']))
    rnd.setstate(state)

def eelgrass(x0,x1,start,end):
    # Thin tapered blades fan out around the submerged stones. The root
    # is anchored below the bed, and the lightest paint sits on the tips.
    for j in range(31):
        side=1 if j%2 else -1
        x=(x0 if side<0 else x1)-side*r(.021,.487)
        z=r(start+.13,end-.12)
        with at((x,BOTTOM-.017,z)):
            for k in range(5):
                with at(y=k*137.5+r(-19,19)):
                    h=r(.117,.37)
                    s=r(.009,.021)
                    tip=r(.059,.124)
                    from greenery import blade
                    blade(V(0,0,.016),V(.012,h,tip),s,Y-Z,
                          choice(['85af62','659653','a8b362','618c4d']),k,'grass',6)

def cove(origin,yaw0,width,depth,name):
    # Local +Z descends the stair at either landing.
    with at(origin,yaw0):
        x0,x1=width
        start=RUN-.017
        end=start+depth
        slope=degrees(atan2(-BOTTOM,RUN))
        mid=V(0,BOTTOM*.5,RUN*.5)
        solid(mid-rot(x=slope)@Y*.105,(1.776,.21,sqrt(RUN**2+BOTTOM**2)+.064),name+' ramp',pitch=slope)
        for j in range(11):
            k=(j+.5)/11
            h=k*BOTTOM
            z=k*RUN
            with at((0,h,z)):
                if name=='Jetty':
                    for side in (-1,1):
                        board((0,-.043,.094*side),(1.709,.084,.183),shade('bb8150',.117),skip='d')
                        for x in [-.634,.634]:disk((x,.0006,.094*side),.012,iron,sides=7)
                else:
                    for x in [-.435,.435]:
                        box((x,-.142,0),(.867,.284,.387),shade('f4eddb',.082),'Concrete',skip='d')
                for i in [-1,1]:
                    box((.737*i,.003,-.123),(.143,.005,.034),gold if j%2 else iv)
                if j in (1,5,9):
                    box((0,.002,-.165),(1.667,.006,.023),tint(tt,1.1))
        for i in (-1,1):
            a=V(.85*i,.841,0);b=V(.85*i,.841+BOTTOM,RUN)
            for k in range(5):
                q=(b-a)*k/4+a
                pipe(q-Y*.971,q,.028,'bed0bd','Glaze',11)
                cyl(q-Y*.831,.056,.038,iron,n=12)
                cyl(q,.037,.073,brass,'Glaze',14)
                solid(q-Y*.472,(.109,1.024,.105),name+' side')
            cord([a-Y*.19-Z*.16,a-Y*.039-Z*.126,a,b,b+Z*.087-Y*.05,b+Z*.092-Y*.564],.032,'bfc1b7','Glaze',11)
            beam(a-Y*.976,b-Y*.976,.103,nut,'Wood',.165)
            if name!='Jetty':
                for k in range(6):
                    top=BOTTOM*(k+.95)/6
                    box((i*.693,(top-1.88)/2,RUN*(k+.5)/6),(.268,1.88+top,RUN/6-.005),'d8d6bc','Quay',skip='d')
            # Continuous rail, split at the landing for a full turning circle.
            solid(mid+X*i*.843+Y*.437,(.09,1.014,4.125),name+' handrail',pitch=slope)
        tide_sign(name)
        cx=(x0+x1)*.5;cz=(start+end)*.5
        solid((cx,BOTTOM-.14,cz),(x1-x0,.28,depth+.026),name+' sea floor')
        # Overshoot the buoy line, then fade the see-through surf into open water.
        face((cx,BOTTOM-.009,cz),X*(x1-x0+4.18),Z*(depth+4.18),'fbf2cd','Seabed',UV,bake=False)
        for j in range(74):
            x=r(x0+.256,x1-.2);z=r(start+.28,end-.29)
            if j%4==0:
                shell((x,BOTTOM-.009,z),r(.067,.125),r(-180,180))
            else:
                size=r(.026,.159)
                shingle((x,BOTTOM-.009,z),size,shade(choice(['839e8d','c5c0a7','a89782','a3906c','c5a282']),.116),j)
        # Buoys, soft ropes and rock gardens make the limit legible underwater.
        def line(a,b):
            dist=np.linalg.norm(b-a)
            if dist<.15:return
            ang=-degrees(atan2((b-a)[2],(b-a)[0]))
            with at((a+b)*.5,y=ang):
                solid((0,-.102,0),(dist+.016,1.625,.084),name+' buoy line')
                n=max(1,round(dist/.693))
                def point(t):
                    f=pi*t
                    x=(t-.5)*dist
                    return V(x,.039+.016*sin(3.8*x)*sin(f),min(.093,.012*dist)*sin(f)*sin(1.832*x+.5))
                cord([point(t/(2*n)) for t in range(2*n+1)],.011,'e8c584',n=9)
                for j in range(n):
                    with at(point((j+.5)/n),y=5.3*cos(j*2.1),z=90+3.8*sin(2.*j)):
                        orb(O,(.124,.227,.124),'fff5d3' if j%2 else 'ff7137','Glaze',16,9)
                        cyl(O,.063,.031,'df4e24' if j%2 else 'fff9d2',n=16,cap=False)
        for x in [x0,x1]:
            line(V(x,TIDE,start),V(x,TIDE,end))
            for z in [start,end]:
                cyl((x,TIDE-.208,z),.066,.894,nut,'Wood',n=9)
                cyl((x,TIDE+.205,z),.071,.105,iv,n=9)
        tide_garden(x0,x1,start,end,name=='Harbour')
        line(V(x0,TIDE,end),V(x1,TIDE,end))
        line(V(x0,TIDE,start),V(-.85,TIDE,start))
        if name=='Harbour':
            # Leave a second gate at the foot of the new descent.
            line(V(.85,TIDE,start),V(6.118,TIDE,start))
            cyl((6.118,TIDE-.208,start),.058,.874,nut,'Wood',n=18)
            cyl((6.118,TIDE+.205,start),.061,.105,iv,n=18)
        else:line(V(.85,TIDE,start),V(x1,TIDE,start))
        if name=='Jetty':
            # Facing the setting sun. Both exit points land in knee-deep water.
            ring_float((-2.69,TIDE+.028,6.553),-68,'e75039')
            ring_float((-2.611,TIDE+.028,8.107),-79,'4164ad')
        else:
            ring_float((5.851,TIDE+.028,6.298),27,'eeb13f')
            ring_float((4.391,TIDE+.028,6.196),-16,'cc5240')
        schools(name)
        nursery(name)
        eelgrass(x0,x1,start,end)
        meta.setdefault('lagoons',[]).append(dict(n=name,p=w((0,0,0)).tolist(),y=yaw(),
                        d=[x0,x1,start,end],points=[w((0,0,-.47)).tolist(),w((0,BOTTOM,start+.48)).tolist(),
                        w((cx,BOTTOM,cz)).tolist(),w((x1-.92,BOTTOM,end-1.)).tolist()]))
def pools():
    state=rnd.getstate();rnd.seed(15513)
    with batch('31 Tide pools'):
        cove((6.893,0,20.837),90,(-3.854,6.034),6.23,'Jetty')
        cove((5.611,0,-22.837),180,(-.974,7.342),6.253,'Harbour')
    rnd.setstate(state)

