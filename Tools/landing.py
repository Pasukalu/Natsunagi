"""A south-facing tide stair, a granite harbour beacon and a small net boat."""
from minato import *

def stones():
    # A short breakwater, set *outside* the existing rope guard.
    for j in range(6):
        for i in range(4):
            x=(i-1.5)*.867
            box((x,-.672,-.354-.707*j),(.862,1.263,.696),shade('ddd8c6',.076),'Quay',skip='d')
            if i==0 or i==3:
                box((x,-.038,-.354-.707*j),(.861,.112,.693),shade('bfb69a',.145),'Stone',skip='d')
    for _ in range(14):rnd.random()
    from harbor_access import stair,bridge
    with at((-2.362,0,22.828)):
        stair()
        bridge()
    for i in range(4):
        box(((i-1.5)*.867,-.136,-4.231),(.858,.116,.152),'e3decf','Concrete')
    for j in range(2):
        box((-.655+1.31*j,-.037,-3.745),(1.299,.111,.972),shade('b4ab93',.12),'Stone')
        cyl(((-1)**j*1.384,.148,-3.804),.106,.29,iron,n=9)
        cyl(((-1)**j*1.384,.31,-3.804),.146,.053,ink,n=10)

def lantern_tower():
    # Independent decoration seed. Preserve the positions of boats and ropes.
    before=rnd.getstate();rnd.seed(442617)
    granite='bcb5a5'
    def course(bands,div=4):
        # One continuous section per side, travelling bottom to top.
        # Each profile break owns its reveal. There are no full caps inside
        # the stone stack, second undersides or crossing beams at the mitres.
        for j in range(4):
            with at(y=j*90):
                for (a,lo,lift,_),(b,hi,rise,col) in zip(bands,bands[1:]):
                    p=[];uv=[];tri=[];ns=[]
                    for k,t in enumerate(np.linspace(-1,1,div+1)):
                        u=abs(t)**3.4
                        delta=V((b-a)*t,hi-lo+(rise-lift)*u,a-b)
                        for radius,y,e in ((a,lo,lift),(b,hi,rise)):
                            p.append(V(t*radius,y+e*u,-radius))
                            ns.append(norm(cross(delta,V(radius,3.4*e*abs(t)**2.4*np.sign(t),0))))
                            uv.append((t*radius*.81,(y+e*u-radius*.43)*.94))
                        if k:
                            v=2*k
                            tri.extend([(v-2,v-1,v+1),(v-2,v+1,v)])
                    mesh(p,tri,col,'Stone',uv,ns)
    course([(1.166,-.045,0,''),(1.18,-.007,0,'a39986'),(1.18,.183,0,'a99e87'),
            (1.154,.216,0,granite),(1.05,.216,0,'c4b8a1'),(1.05,.234,0,'7f7567'),
            (1.049,.378,0,'aa9f8a'),(1.028,.402,0,granite),(.958,.402,0,'bfb29b'),
            (.958,.49,0,'ad9e86'),(.932,.512,0,granite),(.786,.512,0,'c1b39b'),
            (.786,.605,0,'9b9384'),(.761,.635,0,'c5bca6'),(.692,.635,0,granite),
            (.434,2.643,0,'c1b9a9'),(.58,2.643,0,'776f61'),(.61,2.68,0,'948a78'),
            (.61,2.735,0,'9f9887'),(.742,2.756,0,'7b735e'),(.756,2.781,0,'9e937d'),
            (.756,2.865,0,granite),(.738,2.888,0,'d2c4a9'),(.681,2.888,0,granite),
            (.681,2.91,0,'897d67'),(.667,2.93,0,'baae94'),(.621,2.93,0,'c6baa4'),
            (.621,3.074,0,'b7ae9a'),(.65,3.086,0,'857961'),(.65,3.123,0,'baaf96'),
            (.626,3.144,0,'d7c6a6'),(.435,3.144,0,'b3aa99')])
    with at((0,1.65,.578),y=180,x=7.33):
        arch((0,0,0),(.496,1.649,.033),.029,'665646',axis='z')
        arch((0,0,-.019),(.465,1.619,.01),.019,'c8b894',axis='z')
        for side in (-1,1):
            for j in (-1,1):orb((side*.208,j*.768,-.03),(.021,.021,.013),brass,n=10,m=6)
        sign((0,0,-.031),.433,1.576,'m_light')
    for a in range(4):
        with at(y=90*a):
            # One post, stepped capital and gilded studs per physical corner.
            pipe((.683,.63,-.683),(.43,2.652,-.43),.019,'948774','Stone',9)
            for size,y,h,col in [(.155,3.173,.058,'8b7d64'),(.138,3.23,.056,'bbae94'),
                                 (.119,3.56,.604,'cdc1a6'),(.142,3.893,.073,'978970'),
                                 (.169,3.945,.047,'b7aa90'),(.204,3.997,.057,'c8ba9b')]:
                box((-.504,y,-.504),(size,h,size),col,'Stone',bevel=.007)
            for x in (-.47,-.202,.202,.47):
                orb((x,3.108,-.655),(.028,.028,.019),'977039','Glaze',10,6)
            face((0,3.584,-.451),X*.905,Y*.901,'ffda8e','Glow',UV)
            for j in (-1,0,1):
                box((.233*j,3.583,-.481),(.026,.885,.041),bark,'Wood',bevel=.003)
            for sign0 in (-1,1):
                box((0,3.583+.269*sign0,-.513),(.917,.033,.029),bark,'Wood',bevel=.003)
                box((0,3.583+.422*sign0,-.496),(.915,.035,.071),nut,'Wood',bevel=.004)
                for x in (-.345,-.115,.115,.345):
                    box((x,3.583+.345*sign0,-.481),(.014,.144,.021),nut,'Wood',bevel=.002)
            for side in (-1,1):
                orb((.505*side,3.89,-.576),(.038,.038,.022),brass,'Glaze',14,7)
    roof=[(.437,4.018,.0,''),(.639,4.018,0,'6b6658'),(.648,4.047,0,'a4967a'),
          (.648,4.091,0,'afa491'),(.677,4.099,0,'696858'),(.69,4.128,0,'8b876f'),
          (.879,4.113,.149,'797863'),(.94,4.142,.169,'93937b'),(.945,4.181,.17,'706f5f'),
          (.937,4.23,.169,'969681'),(.912,4.244,.153,'bfbb9d'),(.799,4.264,.119,'929680'),
          (.667,4.317,.082,'8a907d'),(.528,4.397,.051,'858c7b'),(.408,4.482,.038,'8e927d'),
          (.269,4.601,.011,'8e927f'),(.178,4.701,.0,'9c9f86'),(.097,4.717,0,'b1ad93')]
    course(roof,20)
    for i in range(4):
        with at(y=90*i):
            cord([(r,y+lift+.003,-r) for r,y,lift,col in roof[9:-1]],.021,'737860','Stone',10)
    lathe(O,[(.20,4.656),(.248,4.681),(.263,4.713),(.251,4.747),(.198,4.769),
             (.152,4.78),(.136,4.815),(.154,4.839),(.193,4.894),(.206,4.952),
             (.192,5.008),(.159,5.049),(.108,5.092),(.077,5.142),(.051,5.209),
             (.019,5.272),(0,5.294)],'969781','Stone',32)
    torus((0,4.8,0),.14,.014,'86735a','Glaze',28,8)
    halo((0,3.584,0),4.86,'ffbc5d')
    lamp((0,3.593,.714),5.91,2.27)
    rnd.setstate(before)
    for _ in range(1048):rnd.random()

def boat():
    # A flared bow and almost square transom. All visible boat parts share
    # the same small vertical water motion, including the name panels.
    with at((-6.72,-1.156,-25.139),-5):
        stations=[(-4.44,.671,.636),(-4.255,.891,.726),(-3.972,1.062,.715),(-2.03,1.195,.655),
                  (-.112,1.234,.702),(1.496,1.147,.764),(2.724,.892,.921),(3.675,.566,1.107),(4.577,.037,1.427)]
        # Interpolate non-uniform ribs along the gunwale and flared bow.
        curves=[]
        for j,(a,b) in enumerate(zip(stations,stations[1:])):
            last=stations[max(0,j-1)];nxt=stations[min(len(stations)-1,j+2)]
            x0,x1=a[0],b[0]
            delta=x1-x0
            def rib(k,t):
                d0=(b[k]-last[k])*delta/(x1-last[0])
                d1=(nxt[k]-a[k])*delta/(nxt[0]-x0)
                return a[k]+(b[k]-a[k])*t*t*(3.-2*t)+d0*t*(1-t)**2-d1*t*t*(1-t)
            for t in np.arange(6)/6:curves.append((x0+t*delta,rib(1,t),rib(2,t)))
        stations=curves+[stations[-1]]
        def level(s,d):
            x,w0,h=s
            scale,y=d
            return V(x*(.805+.195*scale),y*h,w0*scale)
        def skin(p,c,flip=False):
            mesh(p,[(0,2,1),(0,3,2)] if flip else QUAD,c,'Trawler',UV)
        for side in [-1,1]:
            for s,t in zip(stations,stations[1:]):
                for lo,hi,tone in [((.624,-.51),(.843,.134),'973833'),((.843,.134),(.94,.559),iv),((.94,.559),(.961,.659),'386497'),((.961,.659),(.989,.883),iv),((.989,.883),(1.03,1.),'263857'),((1.03,1.),(.942,1.028),'d2cbb1'),((.942,1.028),(.833,.418),'aebcb0')]:
                    pts=[level(s,lo),level(s,hi),level(t,hi),level(t,lo)]
                    skin([p*[1,1,side] for p in pts],tone,side==1)
                skin([(s[0]*.964,.339,0),(s[0]*.964,.339,s[1]*.939*side),(t[0]*.964,.339,t[1]*.939*side),(t[0]*.964,.339,0)],'929b88',side==-1)
            for x in [-3.208,(-2.08 if side>0 else -1.249),.872,2.256]:
                # Fit each fender to its own section of the flared hull.
                width,h=(float(np.interp(x,[s[0] for s in stations],[s[k] for s in stations])) for k in (1,2))
                z=(width*1.03+.058)*side
                y=.359
                with at((x,y,z),x=90):
                    torus(O,.224,.061,'2c3a3e','Trawler',n=36,h=12)
                    torus((0,side*.053,0),.24,.008,'425053','Trawler',n=32,h=5)
                # Two spliced loops go around the rubber and over the rail,
                # ending at the cleat inside the boat, not in empty air.
                for k in [-1,1]:
                    knot=[(.05,h+.044,-.123),(.046,h+.05,-.058),(.041,h+.028,.013),
                          (.038,.637,.073),(.035,.585,.078),(.032,.54,.066),
                          (.031,.505,.026),(.031,.508,-.031),(.029,.544,-.067),
                          (.03,.59,-.073),(.043,h+.023,-.071),(.05,h+.044,-.123)]
                    cord([(x+k*u,v,z+side*b) for u,v,b in knot],.0128,'c6a77a','Trawler',8)
                with at((x,h+.043,z-.119*side)):
                    pipe((-.105,0,0),(.105,0,0),.019,'6e7f82','Trawler',10,cap=True)
                    cyl((0,-.033,0),.028,.079,'647678','Trawler',n=10)
        def hull(p,d,c):box(p,d,c,'Trawler')
        def spar(a,b,R,c):pipe(a,b,R,c,'Trawler',n=12,cap=True)
        hull((-4.323,.313,0),(.109,.718,1.354),iv)
        hull((-4.353,.671,0),(.18,.102,1.472),'7a5045')
        hull((-4.504,.381,0),(.446,.713,.493),'48423e')
        hull((-4.635,-.124,0),(.138,.905,.339),ink)
        hull((-4.511,.513,0),(.459,.059,.498),brick)
        for j in range(4):
            x=-1.853+j*.698
            hull((x,.451,0),(.667,.229,1.49),'aab6a9')
            hull((x,.562,0),(.678,.021,1.505),'748584')
            hull((x,.581,0),(.655,.031,1.462),'ede6c8')
            for side in (-1,1):
                hull((x,.524,.755*side),(.147,.041,.023),'647778')
                hull((x,.506,.772*side),(.105,.081,.018),'c4bfaa')
                for x0 in (-.218,.218):
                    hull((x+x0,.599,.63*side),(.079,.011,.086),'adae9e')
                    spar((x+x0,.606,.601*side),(x+x0,.606,.674*side),.009,'596768')
        # Wheelhouse, divided windows, sun visor and safety rails.
        hull((.98,.771,0),(1.752,.829,1.674),iv)
        hull((1.06,1.44,0),(1.645,.643,1.561),'31494d')
        for j in (-1,1):
            for k in range(3):
                x=.242+.802*k
                hull((x,1.451,j*.804),(.084,.693,.082),iv)
            hull((1.05,1.114,.836*j),(1.798,.081,.098),'34415b')
            hull((.991,1.738,.843*j),(1.88,.091,.113),iv)
            hull((1.894,1.434,j*.372),(.112,.677,.071),iv)
            for x in [.328,1.76,2.554,3.391,4.038]:
                z= j*(1.012 if x<2 else 1.016-(x-2)*.346)
                yy=.766+max(0,x-1.6)*.162
                spar((x,yy-.063,z),(x,yy+.404,z),.021,iv)
            cord([(.309,1.17,1.016*j),(1.761,1.192,1.005*j),(2.551,1.317,.838*j),(3.395,1.452,.551*j),(4.051,1.565,.311*j),(4.457,1.581,.01*j)],.022,iv,'Trawler',n=12)
        arch((1.022,1.829,0),(2.191,.11,1.943),.108,iv,'Trawler',n=6)
        arch((1.022,1.901,0),(2.211,.062,1.974),.112,'465678','Trawler',n=6)
        hull((1.18,2.066,.194),(.691,.31,.475),'e2dfc7')
        for j in (-1,1):
            for h in range(4):
                hull((1.179,1.976+h*.051,.194+j*.242),(.551,.022,.013),'718987')
            hull((1.176,2.195,.194+j*.238),(.694,.027,.034),teal)
        hull((1.181,2.234,.195),(.734,.057,.521),'d1dbc9')
        for i in (-1,1):
            with at((.995,.952,.855*i),180 if i==1 else 0):
                sign(O,1.175,.313,'m_boat')
        spar((.444,1.887,0),(.444,3.67,0),.033,iron)
        spar((.444,2.641,-.632),(.444,2.641,.632),.028,iv)
        spar((.97,1.776,.653),(1.298,3.544,.653),.013,iron)
        for j in (-1,1):
            cyl((.445,2.722,.588*j),.069,.137,red if j<0 else jade,'Trawler',10)
            guy=-2.107 if j>0 else -.805
            hull((guy,.718,1.172*j),(.147,.031,.123),'606e77')
            spar((guy,.695,1.172*j),(guy,.781,1.172*j),.022,'616e7c')
            spar((guy,.775,1.172*j),(.441,2.576,.024*j),.009,sand)
        from maru import fitout
        fitout()
        cyl((.444,3.182,0),.102,.117,'fff6cb','Trawler',10)
        for j in range(4):
            x=-3.467+j*.385
            hull((x,.591,-.044),(.345,.436,1.341),'5f748f' if j%2 else 'daa34b')
            hull((x,.82,-.044),(.361,.049,1.386),iv)
            hull((x,.754,.635),(.231,.047,.023),ink)
        # Seat each net float on the lid with the stripe wrapped onto the body.
        # Keep a full float diameter between neighbours even after tilting.
        for k in range(7):
            tilt=(63,77,54,74,65,68,61)[k]
            high=sqrt((.119*sin(radians(tilt)))**2+(.132*cos(radians(tilt)))**2)
            px=-3.443+.181*k
            pz=.473 if k%2==0 else .203
            with at((px,.8445+high,pz),k*23,z=tilt):
                tone=ver if k%2==0 else 'ffdf78'
                orb(O,(.238,.264,.238),tone,'Trawler',24,14)
                lathe(O,[(.119,-.014),(.120,0),(.119,.014)],iv if k%2 else indigo,'Trawler',24)
                for capSide in [-1,1]:
                    cyl((0,capSide*.129,0),.022,.018,'895c40','Trawler',n=14)
                    torus((0,capSide*.137,0),.014,.0035,'cca66d','Trawler',n=14,h=6)
        laid_line([(-1.709+(.287-.012*t)*cos(t*tau),.638+.049*t,-.384+(.284-.013*t)*sin(t*tau)) for t in np.linspace(0,4.44,146)],.026,'ba9264','Trawler',n=12)
        with at((1.015,1.468,-.96),x=90):torus(O,.233,.065,ver,'Trawler',n=40,h=12)
        for k in range(4):
            with at((1.015,1.468,-.96),x=90,y=0):
                with at(y=k*90):hull((.231,0,0),(.138,.137,.087),iv)
    from mooring import build_lines
    build_lines()

def south():
    state=rnd.getstate();rnd.seed(61667)
    with batch('24 South harbour'):
        with at((2.362,0,-22.828)):
            stones()
            with at((0,0,-2.278),-12):lantern_tower()
        boat()
        # Tool lockers, net floats and sorting trays under the seaward eaves.
        with at((-.295,.008,-19.525),0):
            for j in range(3):
                x=(j-1)*.692
                board((x,.444,0),(.675,.87,.594),shade(pine,.132))
                for k in (-1,1):
                    board((x+.161*k,.439,-.318),(.311,.746,.046),teal)
                    for m in range(4):box((x+.16*k,.677-.024*m,-.346),(.183,.012,.018),jade)
                    box((x+.062*k,.409,-.352),(.021,.109,.023),brass)
            board((0,.909,0),(2.118,.077,.685),ash)
            solid((0,.471,0),(2.101,.952,.703),'Harbour lockers')
            trim((-.561,1.714,.221),1.486,.549,.066,'m_nagi',bark,gap=.031)
            from harbour import gear,stacked
            gear()
            lifering((1.112,1.863,.151),0,.352)
        stacked()
    cam('70 South harbour',(-11.318,1.525,-21.871),(-3.75,1.067,-24.723),65)
    cam('71 Summer Maru',(-9.123,1.625,-22.071),(-6.237,.182,-25.014),68)
    cam('72 Harbour light',(-2.006,1.593,-21.18),(2.341,2.532,-25.063),71,dusk=True)
    cam('73 Evening tide',(-10.211,1.554,-21.828),(-3.473,1.221,-24.736),62,True)
    cam('74 Fishing sheds',(-4.797,1.475,-21.714),(.619,1.39,-19.462),64)
    rnd.setstate(state)

