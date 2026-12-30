"""Seto hills: a ridgeline, wooded folds, shore cliffs and small settlements."""
from coast import *

def cluster(p,index,a):
    # Salt-weathered boathouses, gabled ends, side windows, shutters and steps.
    with at(p,a):
        width=r(2.46,3.55);dep=r(1.93,2.41)
        high=index%3==1
        h=r(1.33,1.53)+.919*high
        c=choice(['f4d8ae','cebb99','c6cdba','c9c0b1'])
        z=-dep*.5;tile=choice(['475b64','465056','566471','93523b'])
        box((0,-.995,.54),(width+.911,2.13,dep+3.98),'aeaa96','Quay',skip='bd')
        box((0,.091,z-.701),(width+.86,.12,1.41),'c8ba9b','Concrete',skip='bd')
        box((0,h/2,0),(width,h,dep),c,'Far',skip='d')
        box((0,.301,z-.044),(width,.318,.083),'6d5847','Far')
        for side in (-1,1):
            with at((0,h+.234,(dep*.25+.055)*side),x=side*24):
                box(O,(width+.343,.142,dep*.6+.192),tile,'Far')
                face((0,.074,0),X*(width+.341),Z*(dep*.6+.19),'aebcc1' if tile!='93523b' else 'e59679','Kawara',UVrect(0,0,1.42,.834))
            with at((side*width/2,0,0),-90*side):
                mesh([(z,h,0),(0,h+.53,0),(-z,h,0)],TRI,c,'Far',n=-Z)
                box((0,h,-.044),(dep+.22,.094,.133),'503d35','Far')
                box((0,.833,-.047),(.853,.649,.116),'483d39','Far')
                face((0,.852,-.117),X*.73,Y*.506,'bcc2ad','LanternWindow',UV)
                box((0,.835,-.134),(.05,.633,.046),nut,'Far')
                if high:box((0,h-.491,-.127),(1.13,.227,.213),nut,'Far')
        box((0,h+.528,0),(width+.45,.152,.146),tile,'Far')
        for k in [-1,0,1]:
            x=k*width*.286
            if k==index%3-1:
                box((x,.653,z-.07),(.605,1.065,.11),'623c2c','Far')
                face((x,.863,z-.144),X*.442,Y*.415,'f5e4bf','LanternWindow',UV)
            else:
                box((x,.835,z-.052),(width*.251,.765,.093),'3a3734','Far')
                face((x,.837,z-.114),X*width*.207,Y*.636,'e8d5bc','LanternWindow',UV)
                box((x,.841,z-.132),(.052,.757,.068),bark,'Far')
            if high:
                box((x,h-.53,z-.067),(width*.265,.661,.102),'505451','Far')
                face((x,h-.52,z-.121),X*width*.215,Y*.504,'ffe3ba','LanternWindow',UV)
                box((x,h-.52,z-.149),(.045,.56,.056),bark,'Far')
                box((x,1.456,z-.34),(.068,.519,.07),'765b46','Far')
        if high:box((0,1.685,z-.345),(width+.17,.066,.082),'664d3b','Far')
        with at((0,1.203,z-.227),x=-11):
            box(O,(width+.17,.101,.563),tile,'Far')
        for side in [-1,1]:
            box((side*(width*.5-.07),h*.5,z-.062),(.12,h,.138),'5a4336','Far')
            box((side*(width*.5-.036),.269,z-1.31),(.089,.596,.111),nut,'Far')
        if index%3!=0:
            x=width*.5+.218
            pipe((x,.146,z-.517),(x,h+.93,z-.517),.041,'604d39','Far',7)
            pipe((x-.367,h+.69,z-.517),(x+.382,h+.69,z-.517),.035,iron,'Far',7)
        for s in (-1,1):
            spr((width*.49*s,.405,z-.549),1.253,.793,3,3,'91a37d')
        if index%3==0:
            for j in range(6):
                box((.4,-.037-.176*j,z-1.337-j*.234),(1.02,.227,.3),'aead94','Concrete')
            for s in (-1,1):
                cyl((.4+.526*s,-.463,z-2.648),.071,1.473,nut,'Far',8)

def ridge(p,w0,h,dep,seed,samples=None):
    state=rnd.getstate()
    rnd.seed(52711+seed)
    with at(p):
        distance=np.linalg.norm(w(O)[[0,2]])
        front=distance<162
        n=min(139,max(45,int((samples or 2*atan2(w0,max(30,distance-25))/.0128)*(1.54 if front else 1.05))))
        rows=19 if front else 12
        spine=rows-5 if front else rows-4
        phase=r(-3.,3.);r1=phase*3.742+1.72
        pt=[];uv=[];tr=[];colors=[]
        # Offset both sides of the watershed. Put most of the samples on the
        # observer's side, especially below the first band of trees.
        base=choice(['598757','5c8c59','658e55','54825a'])
        for j in range(rows+1):
            t=(j-spine)/(spine if j<spine else rows-spine)
            for i in range(n+1):
                u=2*i/n-1
                taper=sqrt(max(.0006,1-u*u))
                a=phase+u*5.843
                ridge=.681+.139*sin(a)+.093*sin(u*11.413+r1)+.053*cos(a*3.73)+.022*sin(57.9*u+r1)
                bend=(.13*sin(5.43*u+phase)+.091*sin(12.1*u+r1))*taper
                fold=u+.035*sin(4.77*u-4.6*t+phase)+.013*sin(11.7*u+t*6.3+r1)
                erosion=.086*sin(13*fold+3.1*t+r1)+.035*cos(31*fold-4.7*t)+.025*sin(65*fold+.73*t+phase)
                ribs=(.048*sin(34.*fold-t*4.51+r1)+.027*cos(83*fold+3.43*t+phase))*sin(pi*abs(t))**.74
                ht=h*taper*(ridge*(1.-abs(t)**1.8)+erosion*(1.-abs(t))+.32*ribs+.006*sin(115*u+t*14)+r(-.009,.009))
                xx=w0*(u+.027*sin(t*3.4+phase+u*4.319)*(1-abs(u)))
                zz=dep*(bend+t*taper*(1+.117*sin(12.7*u+phase)+.041*sin(23.4*u+t)+.01*sin(77*u-t))+ribs*.47)
                if j==0:zz+=dep*.035*sin(u*22.5+phase)
                if j==1:ht+=.14+.44*cos(12*u+r1)**2
                pt.append((xx,ht if 0<j<rows and 0<i<n else -1.92,zz))
                uv.append((u,t))
                colors.append(rgb(base)*(.936+.061*sin(u*14.29-t*8.+phase)+.073*cos(t*11.25+2.3*u+phase)+.059*sin(fold*56+t*6.+phase)))
                if i and j:
                    k=j*(n+1)+i
                    tr.extend([(k-n-2,k-1,k),(k-n-2,k,k-n-1)])
        p0=np.array(pt).reshape(rows+1,n+1,3)
        # Keep shoreline anchors fixed while rounding the triangular crests.
        for _ in range(3):
            rift=p0[1:-1,1:-1,1]
            rift[:]=.48*rift+.16*(p0[1:-1,2:,1]+p0[1:-1,:-2,1])+.10*(p0[2:,1:-1,1]+p0[:-2,1:-1,1])
        n0=unit(np.cross(np.gradient(p0,axis=0),np.gradient(p0,axis=1))).reshape(-1,3)
        mesh(p0.reshape(-1,3),tr,np.array(colors),'Hills',uv,n0)
        if front:
            # Small irregular clumps, on several contours, not a single line
            # of flat cards marching along the crest.
            for row in [spine,spine-2,spine-5,spine-9,2]:
                for k in range(1,n,2 if row==spine else 3):
                    q=p0[row,k]
                    if q[1]<.69 or (row!=spine and r(0,1)<.27):continue
                    wide=r(1.44,3.12)*min(1.,w0/22+.27)
                    with at(q+V(r(-.3,.3),0,-.16),r(-38,38)):
                        height=r(.41,.76)*wide
                        tilt=r(-18,18)
                        tone=choice(['668974','79955f','738960','64856a'])
                        # Only silhouette tufts need a cutout. The lower slopes
                        # are shaded continuously by the forest material.
                        if row==spine:spr((0,-.17*wide,0),wide,height,3,tilt,tone)
            hamlet=seed in (121,204,253,-48,278)
            centre=.42+.19*cos(phase)
            for k in range(1,n,3):
                q=p0[1,k]
                if sin(k*.19+phase)<-.38:continue
                if hamlet and abs(k/n-centre)*w0<11:continue
                ex=r(.59,1.376)
                with at((q[0],r(-1.07,-.71),q[2]-r(.36,1.12)),y=r(-25,25),z=r(-13,11)):
                    with at(y=12*k,x=r(-13,17),z=r(-27,25)):
                        a=orb(O,(ex*2.86,ex*1.51,ex*2.36),shade('9d9881',.153),'Cliff',10,6,.71)
                        a.p+=np.sin(a.p*V(3.4,5.1,2.2))*ex*.067
            if hamlet:
                middle=centre
                offset=int(n*middle)
                last=-1e4
                for m in range(-12,12):
                    idx=offset+m
                    if idx<3 or idx>n-3:continue
                    q=p0[1,idx]
                    if not last+4.17<q[0] or abs(m)*w0/n>9.3:continue
                    if sin(m+phase)<-.76:continue
                    cluster((q[0],-.242+r(.01,.292),q[2]-2.093),m,r(-25,23))
                    last=q[0]
    rnd.setstate(state)


def outcrop(p,d,col):
    # Angular fractures in groups of tilted slabs. Outer layers share a
    # silhouette and smooth normals while the crown breaks into facets.
    with at(p,y=r(-75,79),x=r(-11,16),z=r(-29,26)):
        q=orb(O,d,col,'Cliff',16,9,.692)
        pp=q.p.copy()
        shift=np.array([[3.91,1.73,4.25],[1.07,4.01,2.064],[1.748,3.726,1.53]])
        q.p+=np.sin(pp@shift)*(.046*min(d))+.026*min(d)*np.sin(pp@shift*2.3)
        q.p[:,1]+=min(d)*.049*np.sin(q.p[:,0]*3.1+q.p[:,2]*2.66)
        grid=q.p.reshape(10,17,3)
        a=np.gradient(grid,axis=0);b=np.gradient(grid,axis=1)
        b[:,0]=b[:,-1]=(grid[:,1]-grid[:,-2])*.5
        q.n=unit(.46*q.n+.54*unit(np.cross(a,b)).reshape(-1,3))
        factor=.96+.08*np.sin(q.p[:,0]*6+q.p[:,1]*19+q.p[:,2]*4)
        q.c=np.clip(factor[:,None]*rgb(col),0,255)

def island_reef():
    state=rnd.getstate();rnd.seed(326)
    for j in range(69):
        a=tau*(j+.13)/69
        sz=r(.69,2.34)*(.942+.24*cos(5*a))
        s=1.01+r(-.041,.029)
        pos=V(s*13.37*cos(a),r(-1.14,-.79),s*8.012*sin(a))
        col=choice(['b4b4ab','a6b2b9','d6c8b8','d9d4c4','969fa3'])
        outcrop(pos,V(sz*1.67,sz*1.28,sz*1.64),col)
        if sin(a)<.14:
            for i in range(2):
                n=V(cos(a),0,sin(a));s=r(.4,1.08)
                outcrop(pos+n*sz*r(.49,1.06)+X*r(-.75,.75)-Y*.12,V(1.41*s,.89*s,1.64*s),col)
    for i in range(12):
        a=-.3-i*.237
        outcrop((11.44*cos(a),.34+.38*sin(7*a),6.77*sin(a)),V(2.73,2.948,2.54),choice(['c2bcac','aaaca2','b7c2bb']))
    rnd.setstate(state)
def house_trim():
    # Keeper's porch projects far enough to read even in the telescope.
    with at((5.648,3.896,-.517),y=-9):
        box((0,.006,-2.412),(5.03,.247,1.16),'c8ba9f','Quay')
        for x in [-2.366,-.772,.759,2.366]:
            box((x,1.203,-2.828),(.099,2.204,.113),'674131','Far')
            box((x,.253,-2.828),(.163,.322,.178),'ede6ce','Far')
            for side in [-1,1]:
                if abs(x+side*.43)>2.53:continue
                beam((x,1.83,-2.831),(x+.403*side,2.171,-2.831),.077,'614034','Far')
        box((0,2.201,-2.811),(5.003,.166,.134),'4f3730','Far')
        with at((0,2.364,-2.394),x=-11):
            box(O,(5.24,.121,1.439),'534441','Far')
            face((0,.068,0),X*5.207,Z*1.431,'c4e6e6','Kawara',UVrect(0,0,2.132,.629))
        for i in range(17):
            x=-.724+i*.187
            box((x,.475,-2.896),(.046,.69,.051),rice,'Far')
        box((.766,.827,-2.896),(3.214,.066,.076),nut,'Far')
        for x in [0,1.47]:
            for s in [-1,1]:
                box((x+.324*s,1.5,-1.965),(.039,1.296,.052),rice,'Far')
                box((x+.665*s,1.491,-1.909),(.109,1.512,.139),'577b78','Far')
            box((x,.781,-1.928),(1.226,.121,.279),rice,'Far')
            box((x,.892,-2.034),(.87,.171,.25),'aa482a','Far')
            for k in range(6):
                orb((x+(k-2.5)*.154,1.013,-2.053),(.259,.17,.202),'70834a','Far',7,4)
                orb((x+(k-2.5)*.154,1.083,-2.12),(.106,.09,.099),'eb7962','Far',6,4)
        for x in [-2.227,2.227]:
            pipe((x,.018,-1.985),(x,2.527,-1.985),.048,iron,'Far',7)
            pipe((x,2.519,-1.985),(x,2.485,-2.24),.048,iron,'Far',7)
        for k in range(14):
            x=(k-6.5)*.372
            pipe((x,2.535,-2.129),(x,2.265,-2.442),.083,'4c5654','Far',n=10,cap=True)
        box((1.507,3.687,.268),(.421,1.182,.512),'b96f4c','Far')
        box((1.507,4.216,.268),(.539,.119,.629),iron,'Far')
        pipe((-1.55,3.353,.511),(-1.55,5.07,.511),.028,iron,'Far',n=7)
        for y in [4.628,4.977]:pipe((-1.985,y,.511),(-1.124,y,.511),.026,iron,'Far',n=7)
        with at((-1.468,.083,-3.036)):
            for i in range(9):
                box((0,-.149*i,-.272*i),(1.315,.195,.306),'b8b4a8','Concrete')
                if not i%2:
                    for s in (-1,1):cyl((s*.623,.312-.149*i,-.272*i),.04,.82,rice,'Far',7)
            for s in (-1,1):pipe((s*.623,.722,0),(s*.623,-.47,-2.176),.042,rice,'Far',7)
def lantern_trim():
    # Tapered return bands, projecting sills, ventilator, cap and balustrade.
    for y,rad in [(.57,1.756),(.714,1.736),(9.686,1.152),(9.941,1.224),(10.024,1.406),(10.363,1.674),(12.534,1.397)]:
        torus((0,y,0),rad,.052,'f7eddb' if y<10.1 else '475353','Far',44,6)
    for i in range(24):
        with at(y=i*15):
            pipe((1.649,10.327,0),(1.649,10.722,0),.023,iron,'Far',6)
            if i%2==0:
                cord([(1.382,12.536,0),(1.137,12.788,0),(.988,13.066,0),(.542,13.337,0),(.113,13.47,0)],.026,'7e3f32','Far',5)
                box((1.038,10.471,0),(.09,.21,.105),'aa7f53','Far')
    for k in range(3):
        ht=1.587+3.294*k
        for angle in [0,96,-96]:
            with at(y=angle),at((0,ht,-(1.777-ht*.066)),x=-3.78):
                for s in (-1,1):
                    box((.251*s,0,-.079),(.063,1.044,.127),'eee3cc','Far')
                box((0,.553,-.096),(.641,.093,.205),'f1e6d2','Far')
                box((0,.05,-.096),(.038,.854,.042),'8c9c91','Far')
                box((0,-.216,-.094),(.431,.044,.044),'bfcaca','Far')
    for s in [-1,1]:
        with at(y=s*48):
            pipe((0,.532,-1.8),(0,9.84,-1.19),.032,'8b9083','Far',7)
            for y in [1.,2.83,4.21,6.4,8.63]:
                with at((0,y,-(1.84-y*.066)),x=90):
                    box(O,(.146,.113,.055),'959385','Far')
    for i in range(8):
        torus((0,10.961+.17*i,0),.941,.02,'ffcc69','Glow',32,4)
    cyl((0,13.501,0),.244,.164,'3c4b4e','Far',24,rt=.187)
    for i in range(6):
        with at(y=60*i):box((2.554,-.113,0),(.222,.372,.215),rice,'Far')
    for k in range(16):
        with at(y=16*k+69):
            cyl((2.815,.38,0),.039,.788,iv,'Far',7)
            if k<15:pipe((2.815,.751,0),(2.703,.751,-.775),.041,iv,'Far',7)

