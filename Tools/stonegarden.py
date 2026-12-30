"""Close-up stones, real joined Japanese maple limbs, sash buckets and yukimi lanterns."""
from props import *

def natural(p,width,height,depth,cap=.82,wet=0.0,n=13,tone=None):
    # Tilted beds of blue granite. Form is buried enough that the skirt never
    # opens above the moss. Rings taper asynchronously to break the cylinder.
    with at(p,r(0,360) if width==depth else r(-21,21)):
        phase=r(-pi,pi);skew=r(-.16,.16)
        mult=[r(.854,1.168) for i in range(n)]
        shift=np.array([r(-.129,.13),0,r(-.117,.149)])
        vs=[];uv=[];idx=[]
        for j,(hh,rad) in enumerate([(-.34,.657),(.04,.949),(.435,1.),(.769,.833),(.941,.54),(.99,.213)]):
            for k in range(n):
                a=(k+.038*sin(j*1.02+k*3.62))*tau/n
                ext=rad*mult[k]*(1+.147*sin(3*a+phase)+.067*sin(6*a+hh+phase)+r(-.063,.061))
                x=cos(a)*ext*.5+shift[0]*hh
                z=sin(a)*ext*.5+shift[2]*hh
                y=hh+skew*x+rad*(.098*sin(2*a+phase)+r(-.058,.058))
                vs.append((width*x,height*y,depth*z))
                uv.append((cap*max(0.,y-.231)*1.42,wet))
                if j:
                    a0=(j-1)*n+k;b0=(j-1)*n+(k+1)%n
                    idx.extend([(a0,a0+n,b0),(b0,a0+n,b0+n)])
        vs.append((width*shift[0],height,depth*shift[2]))
        uv.append((cap,wet))
        for k in range(n):idx.append((6*n,5*n+(k+1)%n,5*n+k))
        g=np.array(vs[:-1]).reshape(6,n,3)
        if width>.35:
            # Subdivide each stone course horizontally, preserving its
            # silhouette but rounding sharp transitions between facets.
            mid=(g+np.roll(g,-1,axis=1))*.5625-(np.roll(g,1,axis=1)+np.roll(g,-2,axis=1))*.0625
            g=np.stack([g,mid],axis=2).reshape(6,n*2,3)
            st=np.array(uv[:-1]).reshape(6,n,2)
            st=np.stack([st,.5*(st+np.roll(st,-1,axis=1))],axis=2).reshape(-1,2)
            vs=np.vstack([g.reshape(-1,3),vs[-1]]);uv=np.vstack([st,uv[-1]])
            n*=2;idx=[]
            for j in range(5):
                for k in range(n):
                    a=j*n+k;b=j*n+(k+1)%n
                    idx.extend([(a,a+n,b),(b,a+n,b+n)])
            for k in range(n):idx.append((6*n,5*n+(k+1)%n,5*n+k))
        du=np.roll(g,-1,axis=1)-np.roll(g,1,axis=1)
        ns=unit(np.cross(np.gradient(g,axis=0),du)).reshape(-1,3)
        mesh(vs,idx,tone or shade(choice(['837f71','706f60','a49d83','616665','9c9988']),.135),'Roji',uv,np.vstack((ns,Y)))

def stand(p,h,choice0=0,planes=3):
    # Preserve the placement stream for the rest of the garden.
    # Reserve a clear footprint around the stone lanterns; the tallest iris
    # blades used to pierce the glazed paper chamber next to the pond.
    pos=w(p)
    lanterns=((-15.703,-15.163),(-9.16,-11.539),(-9.584,-14.416),(-12.739,-18.519))
    if any((pos[0]-x)**2+(pos[2]-z)**2 < (.328+h*.421)**2 for x,z in lanterns):
        for _ in range(1+3*planes):rnd.random()
        return
    if choice0==1:
        from iris3d import iris
        # The old atlas cluster consumed ten RNG values. Leave existing placement intact.
        for _ in range(1+3*planes):rnd.random()
        iris(p,h*.985,int(abs(pos[0]*2237+pos[2]*3841)))
        return
    for _ in range(1+3*planes):rnd.random()
    from greenery import fern_rosette,meadow,seed_at
    (fern_rosette if choice0==0 else meadow)(p,h,seed_at(p))

def branch(points,radii,col,n=12):
    # Parallel transported cross-sections across knots. Endcaps close both
    # sides so even an oblique view of a fork cannot reveal sky.
    # Cubic tangents keep the forks and roots continuous without the
    # sudden mitred bends of the original straight branch segments.
    src=np.array(points);pts=[];rad=[]
    for j in range(len(src)-1):
        a,b=src[j:j+2]
        da=(b-src[max(0,j-1)])*.5
        db=(src[min(len(src)-1,j+2)]-a)*.5
        for t in (0.,.333333,.666667):
            pts.append(a+(b-a)*(3.-2.*t)*t*t+da*t*(1.-t)**2-db*t*t*(1.-t))
            rad.append(radii[j]*(1-t)+radii[j+1]*t)
    pts.append(src[-1]);rad.append(radii[-1]);radii=rad
    pts=np.array(pts);vs=[];ts=[];uv=[];ns=[];n+=4
    right=None
    length=0
    for k,p in enumerate(pts):
        if k:length+=np.linalg.norm(p-pts[k-1])
        tangent=norm(pts[min(k+1,len(pts)-1)]-pts[max(0,k-1)])
        if right is None:right=norm(cross(tangent,Z if abs(tangent[2])<.92 else X))
        side=norm(cross(right,tangent));right=norm(cross(tangent,side))
        radius=radii[k]
        for j in range(n+1):
            a=j*tau/n
            rot0=cos(a)*right+sin(a)*side
            vs.append(p+rot0*radius*(1+.054*sin(5*a+.4*length)+.035*cos(3*a-.9*length)))
            ns.append(rot0)
            uv.append((j/n,length*1.07))
            if k and j:
                c=len(vs)-1;b=c-1;d=c-n-1;e=d-1
                ts.extend([(e,b,d),(d,b,c)])
    m=(len(pts)-1)*(n+1)
    for j in range(1,n-1):ts.extend([(0,j,j+1),(m,m+j+1,m+j)])
    mesh(vs,ts,col,'Bark',uv,ns)
def trunk(pts,s):
    branch(pts,[.209*s,.162*s,.121*s,.114*s,.075*s,.031*s],'6b422c',17)
    for a in np.linspace(0,tau,9)[:-1]:
        direction=V(cos(a),0,sin(a))*s
        curve=[pts[0]+Y*.411+direction*.038,pts[0]+Y*.136+direction*.164,
               pts[0]+Y*.062+direction*.369,pts[0]-Y*.03+direction*.648]
        branch(curve,[.075*s,.109*s,.063*s,.016*s],'5e402d',8)
def pond_bank():
    # A continuous dark wet core behind the overlapping boulders contains
    # the pool. Its upper lip never shows between a high/low pair.
    band=lathe(O,[(1.982,.003),(1.968,.198),(1.94,.236),(1.753,.24),(1.733,.196),(1.737,.023)],'767469','Roji',54,ell=.814)
    band.uv[:]=(.69,.76)
    for j in range(23):
        a=(j+r(-.106,.117))*tau/23
        radius=r(1.845,2.005)
        q=V(radius*cos(a),.012,radius*.821*sin(a))
        hh=r(.263,.459)+.218*max(0.,sin(3*a+1.27))**7
        with at(q,y=-degrees(a)):
            natural(O,r(.488,.84),hh,r(.811,1.047),r(.38,1.126),.867,14)
            if j%2==1:
                natural((.26,0,.28),.391,r(.152,.259),.477,.973,.824,10)
            if j%3!=0:
                h=r(.47,.792)
                if j in (2,4,8,10,16,20):
                    stand((.256,.124,.194),h,1)
                else:
                    from botanical import fern
                    with at((.256,.147,.194),r(-75,75)):fern(h*1.22)
                    for _ in range(9):rnd.random()
            for k in range(3):
                natural((r(.22,.472),0,r(-.218,.454)),r(.08,.273),r(.049,.155),r(.086,.296),.643,.721,7)
    for j in range(52):
        a=r(0,tau);radius=r(1.26,1.72)
        natural((cos(a)*radius,.032,sin(a)*radius*.821),r(.09,.318),r(.029,.159),r(.133,.294),.23,1.66,8)
def detail_lantern(p,s=1):
    with at(p,33):
        granite='9a9785'
        # Curved bellied legs, thin flanges, a warm washi chamber and a six-sided
        # granite cap whose corners lift, carved from six profile curves.
        def turned(profile,cap=0,col=granite,n=18):
            q=lathe(O,[(rad*s,y*s) for rad,y in profile],col,'Roji',n)
            q.uv[:]=[cap,.056]
        for j in range(3):
            with at(y=j*120):
                with at((.192*s,0,0),z=14):
                    turned([(0,-.055),(.07,-.055),(.071,.016),(.056,.091),(.046,.198),(.071,.3),(.076,.346)],.27,n=8)
        turned([(0,.249),(.19,.248),(.23,.262),(.234,.288),(.257,.296),(.271,.314),(.271,.343),(.239,.356),(.204,.358),(.191,.394),(0,.394)],.24,n=12)
        turned([(.16,.643),(.19,.655),(.196,.684),(.22,.691),(.234,.72),(.207,.735)],.17,n=12)
        cyl((0,.524*s,0),.158*s,.294*s,'ffe5a0','Glow',6)
        for i in range(6):
            with at(y=i*60):
                box((.168*s,.517*s,0),(.047*s,.319*s,.055*s),granite,'Concrete')
                with at((.141*s,.527*s,.082*s),y=-30):
                    for z in (-.028,.028):box((0,0,z*s),(.019*s,.275*s,.013*s),bark)
                    for h in (-.078,.078):box((0,h*s,0),(.024*s,.016*s,.123*s),nut)
        for i in range(6):
            with at(y=i*60):
                profile=[(.073,.892,.002),(.162,.79,.008),(.319,.686,.028),(.431,.65,.059),(.429,.721,.062),
                         (.354,.749,.044),(.256,.801,.019),(.177,.881,.009),(.101,.916,.004)]
                v=[];uv=[];tr=[]
                for k,(rr,y0,lift) in enumerate(profile):
                    for m in range(9):
                        t=m*.25-1
                        v.append((rr*t*.57735*s,(y0+lift*t**4)*s,-rr*s))
                        uv.append((.68 if k>4 else .09,0))
                        if m and k:
                            b=len(v)-1
                            tr.extend([(b-10,b-1,b-9),(b-9,b-1,b)])
                grid=np.array(v).reshape(-1,9,3)
                ns=unit(np.cross(np.gradient(grid,axis=0),np.gradient(grid,axis=1))).reshape(-1,3)
                mesh(v,tr,granite,'Roji',uv,ns)
        turned([(0,.897),(.122,.895),(.136,.927),(.134,.95),(.091,.962),(.072,.99),(.092,1.012),(.102,1.056),(.078,1.108),(.042,1.131),(0,1.206)],.45,n=28)
        for h0,rad in ((.355,.227),(.669,.208),(.945,.133)):
            torus((0,h0*s,0),rad*s,.008*s,granite,'Concrete',n=36,h=6)
        halo((0,.518*s,0),1.044*s)
        lamp((0,.52*s,0),2.356,2.118)

def ground():
    # Three cut lines exactly match the underside of the lane and the two
    # shop rows. There is a single top skin at the painterly moss/stone join.
    for z0,z1,x1 in [(-19.231,-15.114,-9.3615),(-15.114,-15.111,-8.84),(-15.111,-11.122,-9.44),(-11.122,-7.997,-8.8345)]:
        if z1-z0<.01:continue
        x0=-16.88;nx=10;nz=max(1,round((z1-z0)/.786))
        if z0==-15.111:z0=-15.114
        for j in range(nx):
            for k in range(nz):
                x=x0+(j+.5)*(x1-x0)/nx
                z=z0+(k+.5)*(z1-z0)/nz
                face((x,-.002,z),X*((x1-x0)/nx),Z*((z1-z0)/nz),'b0bca1','Gravel')
    for x0,z0,z1 in [(-8.8345,-11.126,-8.025),(-9.3615,-19.226,-15.121)]:
        for j in range(6):
            box((x0,.009,z0+(j+.5)*(z1-z0)/6),(.157,.071,(z1-z0)/6-.013),shade('c8c6b2',.071),'Concrete',skip='d')
