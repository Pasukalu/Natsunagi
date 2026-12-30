"""Shione no niwa, a little garden looking west over the water.
Stepping stones, maple, bamboo spout, a low lantern and a sheltered engawa.
The animation runs on the GPU. All static pieces share the existing meshes.
"""
from minato import *
from spring import pour
from niwa import path_stones,bamboo_tube,lash,iris,shingle
from komorebi import spray3d,prune
from stonegarden import natural,trunk,branch,pond_bank,ground,detail_lantern,stand

def grove(p,s,rot0):
    # Each dark branch forks into finer sprays which carry the leaves.
    title='36 Acer '+str(p[0])
    with batch(title),at(p,rot0):
        pts=np.array([(0,0,0),(-.05,.51,.029),(.147,1.11,.025),(.1,1.46,.004),(.276,2.037,-.211),(.364,2.607,-.369)])*s
        trunk(pts,s)
        spray3d(pts[-1],s*1.269,round(-p[0]*1300))
        spray3d(pts[4],s*1.051,round(-p[0]*1719))
        for j in range(8):
            angle=j*137.52
            if p[0]<-15:angle=[159,26,92,203,55,115,8,187][j]-rot0
            height=(1.84+.149*j)*s
            length=r(1.176,1.927)*s
            root=pts[2+j//3]
            with at(root,angle):
                k=height-root[1]
                t=V(.516*length,k*.798,.092)
                u=V(.93*length,k,-.038)
                branch([O-.066*norm(t),t*.49+V(.021,-.042,.078),t,u],[.077*s,.052*s,.035*s,.013*s],'613d2e',9)
                for side in [-1,1]:
                    end=V(length*r(.771,1.091),k+r(.054,.461),.391*s*side)
                    branch([t,(t+end)*.5+V(.045,-.031,.036),end],[.024*s,.016*s,.006*s],'61412a',6)
                    seed=round(-p[0]*1000)*100+j*4+side
                    # Keep the established seeded layout for the surrounding rockery.
                    for _ in range(14):rnd.random()
                    spray3d(end,s*1.17,seed)
                spray3d(u,s*1.04,seed+1)
        solid((0,.937,0),(.344,1.907,.361),'Japanese maple')
    prune(title,p)

def yukimi(p,s=1):
    detail_lantern(p,s)
    with at(p):
        for y0,y1,w0,name in [(0,.39,.463,'Stone lantern'),(.39,.675,.322,'Lantern chamber'),(.675,.764,.713,'Lantern eaves'),(.764,.9,.421,'Lantern crown'),(.9,1.198,.181,'Lantern finial')]:
            solid((0,.5*(y0+y1)*s,0),(w0*s,(y1-y0)*s,w0*s),name)

def bamboo(a,b,rad=.053):
    bamboo_tube(a,b,rad)

def basin(p,ang=0):
    with at(p,ang):
        col='807c68'
        # A hammered stone lip, hollow and wide enough to see the water.
        bowl=lathe(O,[(.283,.013),(.363,.083),(.473,.329),(.464,.444),(.432,.465),(.351,.461),(.333,.441),(.313,.272),(0,.241)],col,'Roji',48,ell=.92)
        bowl.uv[:]=(.48,.83)
        for k in range(9):
            with at(y=k*38.35):
                natural((.392,.388,.016),.136,.068,.167,.98,.73,9)
                if k%3==1:stand((.488,.085,0),.487,0)
        disk((0,.426,0),.335,'5b9688','Basin',sides=40,ell=.92)
        bamboo((-.096,.019,.511),(-.096,1.115,.511),.069)
        bamboo((-.095,.966,.576),(-.095,.874,.051),.052)
        lash((-.096,.809,.511),.077)
        lash((-.096,.221,.511),.077)
        pour((-.095,.853,.056),(-.095,.426,-.043),.014,'basinFall')
        for i,(x,z) in enumerate(((.12,.113),(.214,-.001),(.125,-.154),(-.209,-.143))):
            with at((x,.434,z),y=i*115):
                for j in range(4):
                    with at(y=j*90):
                        q=V(.026+r(-.024,.026),.012,.029)
                        with at(q,x=54):
                            spr(O,.137,.125,i%2,13,iv)
                        petal(q,.049,choice([iv,'b796dc','8597e3']))
        # Rest the dipper across two parallel bamboo supports.
        for z in (-.307,-.201):pipe((-.392,.48,z),(.313,.48,z),.009,sand,'Wood',7,cap=True)
        with at((-.249,.491,-.262),-16):
            from foundry import ladle
            ladle()
            lathe(O,[(0,0),(.071,.003),(.075,.091),(.07,.091),(.065,.015),(0,.013)],ash,'Wood',32)
            for y in (.022,.078):torus((0,y,0),.074,.0031,brass,n=32,h=6)
            pipe((.06,.041,0),(.524,.006,0),.012,ash,'Wood',16,cap=True)
        solid((0,.224,0),(.836,.452,.752),'Stone water basin')

def veranda():
    # A low, shaded ledge. Sit facing the path, feet above the gravel.
    with at((-13.434,0,-9.911),180):
        for i in range(13):
            board((0,.332,-1.104+i*.185),(5.593,.093,.18),shade('b07646',.099),skip='d')
        board((0,.237,1.194),(5.605,.159,.093),nut)
        solid((0,.183,0),(5.607,.376,2.424),'Garden veranda')
        for x in (-2.664,-.886,.886,2.664):
            for z in (-1.024,.992):
                board((x,.182,z),(.135,.364,.129),bark)
                box((x,.087,z),(.239,.174,.248),iron)
        for x in [-2.65,2.65]:
            for z in [-1.024,.992]:
                board((x,1.441,z),(.131,2.888,.147),nut,block='Veranda pillar')
                box((x,.539,z),(.153,.334,.164),iron)
                beam((x,2.084,z),(x*.79,2.551,z),.073,oak)
            board((x,2.621,0),(.12,.151,2.763),bark)
            cedar_screen((x,1.393,-1.052),.43,1.942,.098,nut,iv)
        for z in [-1.02,1.012]:board((0,2.643,z),(5.786,.166,.139),bark)
        # Screen with a round view of the sea, woodwork layered before plaster.
        for x in [-1.938,1.938]:
            cedar_screen((x,1.479,-1.008),1.231,2.161,.123,nut,'e4d2ac')
            board((x,.515,-.984),(1.242,.247,.132),nut)
        solid((0,1.416,-1.021),(5.411,2.199,.135),'Garden rear screens')
        with at((0,1.522,-1.06),x=-90):
            for j in range(40):
                a=j*tau/40;b=(j+1)*tau/40
                def pt(th,s):
                    u=cos(th);v=sin(th)
                    mult=s if s else min(1.365/max(.0001,abs(u)),1.096/max(.0001,abs(v)))
                    return (u*mult,0,v*mult)
                mesh([pt(a,0),pt(b,0),pt(b,.862),pt(a,.862)],[(0,2,1),(0,3,2),(0,1,2),(0,2,3)],plaster,'Paint',n=-Y)
            torus(O,.869,.049,nut,'Wood',n=48,h=8)
            for z in [-.437,-.347]:
                l=sqrt(.869**2-z*z)
                box((0,-.011,z),(2*l,.047,.029),nut,'Wood')
            for x in [-.341,.341]:
                box((x,-.009,-.385),(.021,.04,.145),nut,'Wood')
        kawara((0,3.392,0),5.895,1.766,.711,True)
        for x in [-2.133,2.162]:
            sudare((x*.914,2.572,1.102),.847,.779)
            furin((x*.647,2.558,1.159),7 if x>0 else 6,.388,.955,21)
        # Pair of separate cushions, stitched piping and low tea table.
        for side in (-1,1):
            x=side*.998
            pad=orb((x,.433,.825),(.746,.111,.657),jade if side>0 else 'a94c31','Linen',n=36,m=12,exp=.41)
            rim=pad.p.reshape(13,37,3)[6]
            # Return from world space into the 180 degree local veranda.
            cord((rim-w(O))*V(-1,1,-1),.0048,'e6bc85','Linen',n=6)
            seat((x,.493,.838),'縁側 · Sit',(x,.064,1.813),.759)
        arch((0,.589,.653),(.877,.066,.703),.054,oak,'Wood')
        for x in [-.338,.338]:
            board((x,.471,.647),(.064,.184,.574),bark)
        solid((0,.506,.653),(.853,.241,.688),'Veranda reading table')
        with at((.046,.623,.719),171):
            box(O,(.258,.008,.348),bark,'Wood')
            with at((0,.0047,0),x=90):sign(O,.251,.337,'m_letter')
            pipe((.137,.012,-.086),(.166,.012,.087),.0055,red,n=6,cap=True)
        from yunomi import garden_cups
        garden_cups()
        for x in (-2.027,2.03):
            lantern((x,.556,.746),1.016)
            lamp((x,1.956,.248),2.727,1.38)
        with at((-2.65,1.514,1.099),180):
            trim(O,.305,.91,.073,'m_house',nut,gap=.018)
        lamp((0,2.593,.903),3.733,.986)

from suiren import carp,lily,feeder

def pond():
    feeder()
    with at((-14.293,0,-16.417)):
        # All cards are below the glass surface. Projected highlights leave a
        # clear window into the shallows from the path.
        cyl((0,.011,0),1.976,.025,'284537',n=68,ell=.816)
        disk((0,.026,0),1.901,'547468','Gravel',sides=64,ell=.826)
        pond_bank()
        for j in range(65):
            a=r(0,tau);d=sqrt(r(.0,1.))*1.692
            w0=r(.065,.322)
            o=orb((cos(a)*d,.041,sin(a)*d*.828),(w0,.053,w0*.72),shade(choice(['6a8068','99a58a','486a63']),.116),'Roji',n=13,m=6)
            o.uv[:]=(.12,1.66)
        disk((0,.209,0),1.906,'408070','Pool',sides=96,ell=.813)
        for j in range(5):
            with at((0,.112,0)):
                carp(j,[1,.856,.961,.687,.849][j])
        for k in range(13):
            # Keep the feeding bay open. Alternate the inshore stems.
            a=(-1.84+.224*k if k<7 else 1.586+.251*(k-7))
            d=1.244+.177*(k%2)+r(-.022,.022)
            with at((cos(a)*d,.211+r(0,.003),sin(a)*d*.826),r(0,350)):
                rad=r(.104,.144)
                lily(rad,k)
                # Preserve the original border planting stream.
                r(.789,1.211)
        # Keep the knees clear of the water and prevent dropped props disappearing.
        for i in range(3):
            with at(y=i*60):
                solid((0,.095,0),(2.907,.309,1.284),'Garden pond')
        for xx in (-1.45,1.45):solid((xx,.132,0),(.688,.353,1.579),'Pond bank')
        yukimi((-1.41,.223,1.254),1.064)
    with at((-15.277,.02,-17.831),y=47):
        bamboo((0,0,0),(0,.653,0),.059)
        bamboo((0,.567,-.089),(0,.493,.507),.043)
        lash((0,.421,0),.066)
        pour((0,.471,.502),(0,.189,.607),.015,'pondFall')

def court():
    # Gravel bed, mossy islands, two distinct walking routes.
    ground()
    centres=[(-9.392,-13.017),(-10.364,-13.073),(-11.193,-12.946),(-11.946,-12.677),(-12.637,-12.829),(-13.422,-12.907),(-14.171,-12.804),(-14.73,-13.459),
                (-11.683,-13.826),(-11.197,-14.715),(-11.14,-15.672),(-10.969,-16.593),(-10.948,-17.564),
                (-10.971,-18.491),(-10.868,-19.121),(-12.449,-11.773),(-13.436,-11.771),(-14.437,-11.757)]
    path_stones(centres)
    # Preserve the established sequence for all subsequent garden planting.
    for _ in range(175*len(centres)):rnd.random()
    for j in range(136):
        x=r(-16.54,-9.367);z=r(-19.238,-11.144)
        if (x+14.293)**2+(z+16.417)**2<3.87:continue
        r(.062,.394);r(.028,.067);choice(['9b945f','798e49','8b8f57','aea37d']);rnd.random()
    # Tufts, shed maple leaves and pale gravel soften the border of the path.
    for j in range(203):
        x=r(-16.39,-9.339);z=r(-19.122,-11.244)
        if (x+14.293)**2+1.28*(z+16.417)**2<3.88:continue
        if min(abs(z+12.983),abs(x+11.134))<.548:continue
        with at((x,.001,z),y=r(-45,45)):
            for k in range(7):
                with at((r(-.049,.057),0,r(-.047,.049)),y=k*51.42):
                    h=r(.039,.172);q=r(.026,.088)
                    from greenery import blade
                    blade(O,V(0,h,q),.0092,Y-Z,choice(['708931','9da943','4c7026','8eab55']),k,'grass',5)
    for j in range(48):
        r(-16,-9.186);r(-14.42,-11.44);r(0,360);choice(range(4))
    for j,(x,z,h) in enumerate([(-13.10,-14.91,.60),(-14.28,-14.62,.49),(-15.88,-15.83,.55),(-12.38,-17.47,.54),(-14.38,-18.06,.59),(-12.24,-14.27,.46)]):
        iris((x,.061,z),h,490+j)
    for x,z,s in [(-16.123,-11.987,.971),(-9.63,-17.646,1.194),(-10.032,-9.565,.97)]:
        grove((x,0,z),s,r(0,360))
        for j in range(8):
            a=j*tau/8
            with at((x+.531*cos(a),0,z+.389*sin(a))):
                natural(O,.537,r(.134,.248),.471,.876,.22,11)
                if j%2:stand((0,.103,0),r(.476,.706),1 if j==3 else 0)
                if j in (2,6):stand((0,.082,0),.509,2)
    # Dense, low borders frame sightlines, not the middle of the walk.
    for x,z in [(-15.901,-18.805),(-15.398,-18.779),(-16.064,-13.692),(-15.749,-11.744),(-9.09,-15.537),(-9.572,-15.667),(-9.816,-16.349),(-9.497,-18.485),(-10.163,-18.629),(-9.223,-10.744),(-10.224,-11.469),(-8.484,-10.963)]:
        plants((x,.04,z),r(.744,1.253),0 if rnd.random()<.57 else 1)
        stand((x+.154,.075,z-.146),r(.528,.977),choice([2,1,0]))
    for i in range(34):
        x=r(-16.45,-9.52);z=r(-19.065,-11.36)
        if min(abs(z+12.954),abs(x+11.19))<.68:continue
        if ((x+14.293)**2+1.38*(z+16.417)**2)<4.31:continue
        stand((x,.017,z),r(.29,.661),choice([0,0,1,2,2]))
    for xx,zz in [(-9.16,-11.539),(-9.584,-14.416),(-12.739,-18.519)]:
        yukimi((xx,.011,zz),.911)

    basin((-15.533,0,-12.931),-78)
    pond()
    veranda()
    # Kinked bamboo screen and wattle tie points along the side of the shop.
    with at((-8.846,0,-17.502),90):
        for x in [-1.708,-.060,1.687]:
            bamboo((x,0,0),(x,1.956,0),.067)
        for j in range(15):
            y=.189+.104*j
            pipe((-1.873,y,0),(1.886,y,0),.048,shade('b4995e'),'Wood',n=16,cap=True)
            for k in range(5):
                x=-1.492+k*.701+.076*sin(j*4+k)
                pipe((x-.011,y,0),(x+.009,y,0),.051,'987b47','Wood',12)
        for x in [-1.708,-.06,1.687]:
            for y in [.317,1.126,1.607]:
                for j in [-1,1]:pipe((x-.062,y-.073*j,-.065),(x+.062,y+.073*j,-.065),.013,soot,n=5)
        solid((0,.931,0),(3.676,1.844,.123),'Bamboo fence')
    # Pebbles form a dry strip along the wall with a central walkable opening.
    for x,z in [(-10.32,-11.75),(-14.881,-11.498),(-15.782,-14.235),(-9.926,-14.917),(-12.29,-18.548)]:
        for j in range(11):
            size=r(.064,.167)
            shingle((x+r(-.249,.308),.006,z+r(-.302,.304)),size,random.Random(3905+j));rnd.random()

def shione():
    state=rnd.getstate();rnd.seed(66431)
    with batch('22 Shione garden'):
        court()
    path('Garden stepping stones',(-10.172,-13.072),(-11.515,-12.849),(-12.548,-12.783),(-13.467,-12.874),(-14.765,-12.803))
    path('Pond to south quay',(-11.568,-12.706),(-11.593,-13.776),(-11.191,-14.676),(-10.933,-17.524),(-10.869,-19.373),(-10.342,-20.857))
    cam('56 Garden gate',(-8.401,1.466,-13.281),(-12.512,1.316,-12.648),69)
    cam('57 Shione veranda',(-11.318,1.404,-14.687),(-13.447,1.391,-10.659),64)
    cam('58 Water basin',(-14.399,1.189,-13.538),(-15.532,.509,-12.842),48)
    cam('59 A letter from Mio',(-13.295,.982,-11.067),(-13.475,.624,-10.64),48)
    cam('60 Koi',(-12.298,1.568,-15.696),(-14.348,.192,-16.539),61)
    cam('61 Stone lanterns',(-11.202,1.32,-17.971),(-13.78,1.219,-11.762),64,True)
    cam('62 Rest here',(-14.491,1.169,-10.688),(-12.64,1.189,-15.695),69)
    cam('63 Garden dusk',(-10.483,1.56,-17.976),(-14.674,1.212,-12.645),64,dusk=True)
    rnd.setstate(state)
