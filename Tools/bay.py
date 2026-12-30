"""Free flight and coastal sailing. Three batches, all animated in local shaders.

Each bird or vessel has positions in its own moving frame (+X forward and
+Y up). TEXCOORD0/1/2 hold the course and rigging attributes. No per-frame
transforms, animators or network messages. Call traffic() from the main bake.
"""
from studio import *
from itertools import combinations

OCEAN='10 Horizon'
# x,z of the centre, x,z radii, rad/s, initial phase, size, boot stripe, sail trim
# The first and second courses are also used by the sightseeing telescope.
COURSES=(
    (-3.,51.,18.,13.6,.117,-1.34,1.00,'1e5771','e6683c'),
    (46.,22.,14.,15.,.103,1.33,.92,'4f514f','2b839e'),
    (33.5,64.,11.5,14.,-.137,-2.3,.84,'933c30','dc4433'),
    (-41.,31.,12.5,15.6,-.109,-.82,1.06,'234c5f','e99438'),
    (-43.,-14.,11.,15.,.112,1.96,.91,'482b2b','b45233'),
    (.5,84.,10.,7.9,-.146,.44,.76,'953d2c','e6653d'),
)
# A few small, loose families at different heights and ranges. No ring
# passes through the steel gantries, trees, or the top of the lighthouse.
# centre x,z, height, x,z radii, angular rate, initial phase, number
FLIGHTS=(
    (-.8,29.3,6.8,17.,5.3,.32,-1.41,4),
    (-15.,51.,12.9,15.1,9.6,-.349,-1.99,5),
    (25.6,45.,15.3,19.3,13.1,.301,-.974,4),
    (-30.,3.7,10.6,9.7,18.,-.349,1.68,4),
    (-7.2,-31.8,10.2,16.8,5.7,.317,-1.18,3),
    (32.,-10.,10.8,16.8,12.8,-.33,.47,3),
)

def bird(cx,cz,h,rx,rz,omega,phase):
    plist=groups[OCEAN,'Gulls']
    start=len(plist)
    # Continuous breast, neck and rump. Local cross-sections are shaped
    # from bill to tail rather than a pair of crossing sprites.
    body=[(-.239,.003,.008,.009),(-.145,-.006,.064,.053),
          (-.077,-.003,.082,.071),(.045,0,.083,.079),
          (.121,.017,.066,.057),(.158,.04,.041,.043),(.184,.045,.009,.009)]
    rings=[];col=[];ns=[];tri=[]
    for j,(x,y,d,e) in enumerate(body):
        for k in range(8):
            a=k*tau/8
            rings.append((x,y+cos(a)*e,sin(a)*d))
            ns.append(norm(V((j-2.5)*.217,cos(a),sin(a))))
            col.append(rgb('bac9cf' if cos(a)>.34 and j<4 else 'fefcef'))
            if j:
                i=(j-1)*8+k; n=(j-1)*8+(k+1)%8
                tri.extend([(i,n,i+8),(i+8,n,n+8)])
    mesh(rings,tri,np.asarray(col),'Gulls',n=ns)
    orb((.168,.047,0),(.131,.116,.103),'fffff3','Gulls',9,6)
    pipe((.217,.044,0),(.301,.037,0),.019,'ebac38','Gulls',6,.004,True)
    for side in [-1,1]:
        orb((.19,.061,.046*side),(.017,.017,.011),'192330','Gulls',5,3)
        mesh([(-.05,-.039,.024*side),(-.175,-.051,.056*side),(-.122,-.042,.024*side)],TRI,'c5833b','Gulls',n=-Y)
    for j in range(-3,4):
        p=V(-.276+abs(j)*.008,.006,j*.032)
        mesh([(-.126,-.002,.017*j),p-V(.008,.001,.02),p+V(.005,.001,.02)],TRI,'faf7e5','Gulls',n=Y)
    wings=len(plist)
    # Span, camber, leading edge, trailing edge. The tip is drawn back
    # from the shoulder. The two spanwise joints share boundary vertices.
    sections=[
        (.041,.028,.105,-.094),(.115,.072,.095,-.118),(.224,.125,.063,-.146),
        (.337,.159,.111,-.106),(.429,.156,.074,-.118),(.509,.136,.021,-.141),
        (.584,.092,-.049,-.17),(.64,.059,-.124,-.184),(.692,.018,-.202,-.207)]
    for s in (-1,1):
        def q(k,t):
            z,y,f,b=sections[k]
            return V(f+(b-f)*t,y+.019*sin(t*pi)-.017*t,z*s)
        for i in range(len(sections)-1):
            for a,b in [(0,.26),(.26,.8),(.8,1.)]:
                color='f3f5ee' if a==.8 or a==0 else 'c4d4de'
                if i>=5:color='23394b' if i>=6 or a>.26 else '94aebe'
                pts=[q(i,a),q(i+1,a),q(i+1,b),q(i,b)]
                n=normal(pts)
                mesh(pts,QUAD,color,'Gulls',n=n if n[1]>0 else -n)
            if i>=4:
                # Split primaries, each with a tiny white terminal spot.
                root=q(i,.69);outer=q(i+1,.67)
                point=q(i+1,.985)+V(-.043,-.002,.012*s)
                mesh([root,outer,point],TRI,'344451' if i>4 else '617781','Gulls',n=Y)
                if i in (5,6):
                    mesh([.80*point+.20*root,.76*point+.24*outer,point],TRI,'fffbe9','Gulls',n=Y)
    for idx in range(start,len(plist)):
        p=plist[idx]
        p.lm=(cx,cz)
        p.uv=np.tile((rx,-rz if idx>=wings else rz),(len(p.p),1))
        p.shade=(h,phase,omega)

def flock():
    for cx,cz,alt,rx,rz,omega,phase,count in FLIGHTS:
        for j in range(count):
            # Each member follows its own circuit. The phase offset is kept
            # close enough to see pairs of gulls glide through the same turn.
            bird(cx+r(-.89,.89),cz+r(-.69,.69),alt+r(-.65,1.02),
                 rx+r(-1.39,1.08),rz+r(-.64,.69),omega*(1+r(-.037,.036)),phase+j*.236)

def cloth(corner0, corner1, head, livery, jib):
    # Triangular panels billow between tack, clew and masthead. Painted seams
    # and two woven stripes follow the curved surface across all the panels.
    a,b,c=map(np.asarray,(corner0,corner1,head))
    def vertex(s,t):
        p=(a*(1-s)+b*s)*(1-t)+c*t
        wind=(.27 if jib else .36)*sin(pi*s)*(1.-t)**.84+.09*sin(t*pi)*s
        p=p+Z*wind
        p[1]-=(.078 if jib else .047)*sin(s*pi)*(1-t)
        return p,wind
    ts=[0,.031,.094,.105,.235,.365,.495,.625,.727,.811,.92,1]
    n=24
    def cloth_normal(u,t):
        t=min(t,.998)
        d1=vertex(u+.0001,t)[0]-vertex(u-.0001,t)[0]
        d2=vertex(u,t+.0001)[0]-vertex(u,t-.0001)[0]
        return norm(cross(d2,d1))
    for j in range(len(ts)-1):
        for i in range(n):
            p,amp=zip(*(vertex(u/n,t) for u,t in ((i,ts[j]),(i,ts[j+1]),(i+1,ts[j+1]),(i+1,ts[j]))))
            color=('fff2da' if jib else 'fffaf1')
            if j==1 or (j==8 and not jib):color=livery
            elif j==2:color='e2aa57' if jib else '24566e'
            elif j in (4,6) and not jib:color='f8efdb'
            if i==0 or i==n-1:color=tint(color,.955)
            o=mesh(p,QUAD if j<len(ts)-2 else [(0,1,3)],color,'Sails',n=[cloth_normal(u/n,t) for u,t in ((i,ts[j]),(i,ts[j+1]),(i+1,ts[j+1]),(i+1,ts[j]))])
            o.shade=np.asarray(amp)
    # A fine tape along the foot and an offset seam at each batten.
    for ht in (0,.235,.495,.727):
        ps=[vertex(i/n,ht) for i in range(n+1)]
        for (u,w0),(v,w1) in zip(ps,ps[1:]):
            o=mesh([u-Z*.003,u-Z*.003+Y*.014,v-Z*.003+Y*.014,v-Z*.003],QUAD,'d6c2a0','Sails',n=-Z)
            o.shade=np.array([w0,w0,w1,w1])

def vessel(course):
    cx,cz,rx,rz,omega,phase,scale,trim,livery=course
    batch0=groups[OCEAN,'Sails']; start=len(batch0)
    wakes=groups[OCEAN,'Wake']; start2=len(wakes)
    def box0(p,d,c):box(p,d,c,'Sails',bake=False)
    def rod(a,b,radius,c,n=5):pipe(a,b,radius,c,'Sails',n=n)
    def glow(p,radius,col):
        orb(p,(radius,radius,radius),col,'Sails',7,4)
        batch0[-1].shade=-1.
    # Sectional lines taken around the bow, keel and raised transom.
    form=[(-2.85,.547,.793),(-2.52,.833,.764),(-1.67,1.023,.703),
          (-.65,1.112,.681),(.414,1.127,.685),(1.298,.969,.729),
          (2.119,.666,.812),(2.801,.29,.911),(3.253,.021,1.038)]
    # Four spline samples between each pair of original rib stations.
    ribs=np.array(form)
    form=[]
    for j in range(len(ribs)-1):
        a,b,c,d=ribs[max(0,j-1)],ribs[j],ribs[j+1],ribs[min(len(ribs)-1,j+2)]
        for u in (0,.25,.5,.75):
            form.append(b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a))))
    form.append(ribs[-1])
    strakes=[(-.48,.63,'7e3c33'),(-.023,.89,trim),(.124,.94,'fff5d9'),(.419,.982,trim),
             (.532,.996,'faf1de'),(.75,1.,'eeeee6'),(.884,1.012,trim),(.946,1.01,'c19867'),(1.,.999,None)]
    def sidepoint(index,entry,side):
        x,beam,height=form[index]
        h,t,_=entry
        return V(x*(.89+.11*t),height*h,beam*t*side)
    for s in [-1,1]:
        for j in range(len(form)-1):
            for lo,hi in zip(strakes,strakes[1:]):
                pts=[sidepoint(j,lo,s),sidepoint(j,hi,s),sidepoint(j+1,hi,s),sidepoint(j+1,lo,s)]
                def smooth(k,rib):
                    tangent=sidepoint(min(k+1,len(form)-1),rib,s)-sidepoint(max(k-1,0),rib,s)
                    normal0=norm(cross(tangent,sidepoint(k,hi,s)-sidepoint(k,lo,s)))
                    return normal0 if normal0[2]*s>0 else -normal0
                mesh(pts,QUAD,lo[2],'Sails',n=[smooth(j,lo),smooth(j,hi),smooth(j+1,hi),smooth(j+1,lo)])
            p1=sidepoint(j,strakes[-1],s);p2=sidepoint(j+1,strakes[-1],s)
            mesh([p1,p1*[1,1,0],p2*[1,1,0],p2],QUAD,'cfaa70','Sails',n=Y)
            rod(p1,p2,.021,'fff8e9')
        rails=[]
        for k in (0,4,8,12,16,20,24,28,32):
            base=sidepoint(k,strakes[-1],s)
            top=base+Y*(.391 if k>=24 else .325)
            rails.append(top)
            rod(base,top,.017,'bbc4be')
        for a,b in zip(rails,rails[1:]):rod(a,b,.012,'d7d4c7',4)
        for x in (-1.117,-.474,.163,.801):
            box0((x,1.001,s*.743),(.521,.184,.037),'244556')
            box0((x+.026,1.052,s*.766),(.451,.029,.017),'7fadaf')
        rod((.236,6.86,0),(-.67,.721,s*1.04),.011,'bfb8a0')
        rod((.236,4.11,0),(.512,.716,s*1.041),.011,'c3bcac')
        box0((-2.11,.862,s*.714),(.943,.171,.129),'f4edd7')
        glow((.795,1.277,s*.724),.077,'92ff91' if s>0 else 'ff6a43')
    for lo,hi in zip(strakes,strakes[1:]):
        mesh([sidepoint(0,lo,-1),sidepoint(0,lo,1),sidepoint(0,hi,1),sidepoint(0,hi,-1)],QUAD,lo[2],'Sails',n=-X)
    box0((-.136,.877,0),(2.543,.451,1.467),'f1ead8')
    # Terminate glazing and timber below the eaves. A 2.5 mm gap
    # between overlapping faces flickered when reflected at grazing angles.
    box0((-.152,1.169,0),(2.723,.136,1.632),'fff8ec')
    box0((-.456,1.272,0),(.688,.071,.812),trim)
    box0((1.154,.988,0),(.057,.182,1.219),'395563')
    box0((-1.431,.894,0),(.061,.401,.594),'815940')
    # A recessed panel, a white sill and a brass latch on the aft companionway.
    box0((-1.468,.995,0),(.016,.137,.411),'335461')
    box0((-1.479,.903,0),(.041,.021,.517),'f1d7a9')
    box0((-1.485,.853,.203),(.047,.021,.089),'d9b970')
    box0((-2.626,.832,0),(.153,.132,1.127),'f0dec3')
    box0((-2.41,1.084,0),(.091,.558,.091),'9a7145')
    rod((-2.41,1.346,0),(-1.856,1.346,0),.037,'815033')
    # Mast with a rakish jib, a battened mainsail and a fluttering pennant.
    rod((.233,.924,0),(.19,7.973,0),.039,'805538',7)
    rod((.228,2.017,0),(-2.562,1.857,.243),.038,'805538',6)
    rod((.19,7.665,0),(-2.768,.829,.011),.012,'a5a597')
    rod((.19,7.183,0),(3.109,1.003,.0),.012,'c6bda9')
    rod((.207,4.233,-.75),(.207,4.233,.75),.022,'e8e1cd')
    cloth((.145,2.083,.012),(-2.498,1.927,.241),(.133,7.563,0.),livery,False)
    cloth((.395,1.812,.068),(3.026,1.106,0.),(.289,7.014,0.),livery,True)
    glow((.19,7.994,0.),.086,'fff1be')
    for j in range(5):
        def flag(t,s):
            return (.17-t*.921,7.734+(1-t)*.192*s-.085*t,.081*sin(t*7))
        a=j/5;b=(j+1)/5
        o=mesh([flag(a,-1),flag(a,1),flag(b,1),flag(b,-1)],QUAD,'e43723','Sails',n=Z)
        o.shade=np.array([1+a,1+a,1+b,1+b])
    for o in batch0[start:]:
        o.p*=scale
        o.uv=np.tile((phase,omega),(len(o.p),1));o.lm=(cx,cz)
        rig=o.shade if o.shade is not None else 0.
        o.shade=np.tile((rx,rz,0.),(len(o.p),1))
        o.shade[:,2]=rig

    # Mesh rows use the vessel's recent path rather than rotating the
    # entire wake about the mast at the end of a tack.
    rows=np.linspace(-11.5,3.68,20)
    p=[];idx=[]
    for i,x in enumerate(rows):
        half=1.882+.276*max(0,-x)
        p.extend([(x,0,-half),(x,0,half)])
        k=2*i
        if i:idx.extend([(k-2,k-1,k),(k,k-1,k+1)])
    mesh(p,idx,'eefcff','Wake',n=Y)
    # Only foam is in this batch. water.py takes the moving reflection
    # from the curved sail, actual boot stripes and cabin windows.
    for j,o in enumerate(wakes[start2:]):
        o.uv=np.tile((phase,omega),(len(o.p),1));o.lm=(cx,cz)
        o.shade=(rx,rz,scale if j==0 else -scale)

def traffic():
    state=rnd.getstate()
    try:
        rnd.seed(28162)
        with batch(OCEAN):
            flock()
            for course in COURSES:vessel(course)
    finally:
        rnd.setstate(state)

def test_courses():
    # Continuous ellipse clearance using a dense sampling and a conservative
    # hull radius. Pairwise distance is tested at independent phases.
    a=np.linspace(0,tau,720,endpoint=False)
    routes=[]
    for k,(cx,cz,rx,rz,w,phase,s,_,_) in enumerate(COURSES):
        points=np.array([cx+rx*np.cos(a),cz+rz*np.sin(a)]).T
        assert abs(w)*max(rx,rz)<3.2
        hull=3.6*s
        assert np.all(np.abs(points)<[73.-hull,97.-hull])
        # Pier, station, harbour and the lighthouse's rocky plinth.
        for xmin,xmax,zmin,zmax in [(-17.,11.,-27.,22.),(-45.,-17.,65.,85.),(-20.,37.,-65.,-38.)]:
            clearance=points-np.clip(points,[xmin,zmin],[xmax,zmax])
            margin=np.min(np.linalg.norm(clearance,axis=1))-hull
            assert margin>.7,(k,margin)
        routes.append((points,hull))
    for (a,ha),(b,hb) in combinations(routes,2):
        margin=np.min(np.linalg.norm(a[:,None,:]-b[None,:,:],axis=-1))-ha-hb
        assert margin>.7,margin

if __name__=='__main__':
    test_courses()
    traffic()
    for (group,material),parts in groups.items():
        for o in parts:
            assert np.isfinite(o.p).all() and np.isfinite(o.shade).all()
            assert np.min(np.linalg.norm(o.n,axis=-1))>.5
            assert o.t.min()>=0 and o.t.max()<len(o.p)
            assert o.lm is not None and o.shade is not None
        print(material,sum(len(o.t) for o in parts),'triangles,',sum(len(o.p) for o in parts),'vertices')
