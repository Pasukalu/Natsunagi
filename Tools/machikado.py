"""Three things left outside after the shower in Kazemachi.

Use the shop's existing batches. Everything is authored in metres. The bicycle,
umbrella rack and citrus board each have their own local frame. Enter and leave
with the generator's random stream and the neighbouring buildings unchanged.
"""
from props import *

_red='b92e22'
_red_lit='d04427'
_metal='afada0'
_nickel='dedace'
_rubber='302d29'
_leather='6a3d28'
_thread='f1d6a6'


def _wheel(rear):
    # A bicycle wheel lies in XY here, with the axle pointing along Z.
    with at(x=-90):
        torus(O,.319,.022,_rubber,n=36,h=8)
        lathe(O,[(.295,-.013),(.303,-.016),(.304,.016),(.295,.013),(.295,-.013)],_metal,'Glaze',36)
        for side in [-1,1]:
            # The tyre sidewall is a narrow slanted band with no independent cap.
            with at(O,x=0 if side==1 else 180):
                lathe(O,[(.319,.0223),(.312,.0219),(.304,.0171)],'f4dfb4','Paint',36)
            cyl((0,.038*side,0),.035,.009,_metal,n=10)
        cyl(O,.022,.082,iron,n=10,cap=False)
    for k in range(24):
        side=1 if k%2 else -1
        angle=tau*k/24
        shift=angle+(.89 if k%4>1 else -.89)
        p=V(.032*cos(shift),.032*sin(shift),.038*side)
        q=V(.297*cos(angle),.297*sin(angle),.008*side)
        pipe(p,q,.00145,_metal,n=4)
    # Curved stamped-steel mudguard, rolled along its outer edges.
    positions=[];normals=[];tri=[]
    arc=18
    amin,amax=((.51,3.47) if rear else (.74,2.971))
    for j in range(arc+1):
        a=amin+(amax-amin)*j/arc
        axis=V(cos(a),sin(a),0)
        for i in range(5):
            bend=(i-2)*.615
            positions.append(axis*(.342+.036*cos(bend))+Z*(.036*sin(bend)))
            normals.append(axis*cos(bend)+Z*sin(bend))
            if i and j:
                b=j*5+i
                tri.extend([(b-6,b-1,b),(b-6,b,b-5)])
    mesh(positions,tri,_red,'Glaze',n=normals)
    for side in [-1,1]:
        cord([positions[j*5+(4 if side>0 else 0)] for j in range(arc+1)],.004,brick,n=4)
        a=amax-.282
        pipe((0,0,side*.058),(.355*cos(a),.355*sin(a),side*.031),.005,_metal,n=5)
    if rear:
        with at((-.376,.051,0),z=-5):
            box(O,(.026,.072,.057),_rubber)
            orb((-.016,0,0),(.019,.066,.047),'ff4b29','Glaze',n=9,m=5)


def _drive():
    # Near side of the chain guard, with a real crank through each end.
    for p,r0 in [((-.535,.342,-.064),.061),((-.064,.321,-.064),.105)]:
        with at(p,x=-90):
            cyl(O,r0,.038,'a12b21',n=20)
            cyl((0,.023,0),r0*.86,.008,_red_lit,n=20)
            cyl((0,.033,0),.019,.028,_nickel,n=10)
    with at((-.301,.334,-.066),z=-2.45):
        arch(O,(.486,.108,.033),.022,_red,axis='z',n=3)
        box((0,.021,-.017),(.379,.006,.003),'eaa958')
        box((0,.007,-.017),(.376,.002,.003),iv)
    for i in [-1,1]:
        q=V(-.064+.112*i,.321+.089*i,.108*i)
        pipe((-.064,.321,.108*i),q,.013,_metal,'Glaze',7,rt=.009,cap=True)
        pipe(q,q+Z*.078*i,.009,iron,n=6)
        box(q+Z*.052*i,(.066,.021,.093),_rubber)
        for side in [-1,1]:
            box(q+Z*.099*i+X*(.019*side),(.021,.01,.004),'d37e22')
    # The stand's two feet meet the paving either side of the rear tyre.
    for z in (-1,1):
        a=V(-.547,.338,z*.082);b=V(-.726,.011,z*.164)
        pipe(a,b,.011,iron,n=6)
        pipe(b,b+X*.081,.011,_rubber,n=6,cap=True)
    pipe((-.726,.011,-.164),(-.726,.011,.164),.011,iron,n=6)


def _front_basket():
    """Flared wire basket and a tied packet of island post."""
    def corner(sx,sz,t):
        return V(.661+sx*(.124+.039*t),.785+.222*t,sz*(.126+.061*t))
    def hoop(t,rad,c):
        cord([corner(a,b,t) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))],rad,c,n=5)
    arch((.661,.785,0),(.259,.015,.261),.021,iron,n=3)
    hoop(.99,.007,iron);hoop(.917,.0047,_metal);hoop(.297,.004,iron)
    for s in [-1,1]:
        for j in range(9):
            k=j*.25-1
            pipe(corner(k,s,0),corner(k,s,.99),.0023,iron,n=4)
            if j not in (0,8):
                pipe(corner(s,k,0),corner(s,k,.99),.0023,iron,n=4)
        pipe((.544,.342,.058*s),(.738,.787,.081*s),.007,_metal,n=5)
    beam((.425,.937,0),(.529,.929,0),.033,iron,'Paint')
    with at((.661,.793,-.013),y=5):
        # Two small folded kraft parcels. Twine crosses the outer wrap.
        for i in range(2):
            p=V(0,.061+i*.114,0)
            with at(p,(-1)**i*5):
                box(O,(.217,.113,.212),'d4a05b' if not i else 'e2bd85','Linen')
                box(O,(.224,.118,.004),_thread)
                box(O,(.005,.118,.217),_thread)
        with at((0,.236,0),y=9,x=90):
            box(O,(.198,.14,.008),iv)
            sign((0,0,-.0048),.195,.136,'airmail')
    # Ribbed headlight with a warm opal lens, below the basket.
    beam((.741,.773,0),(.741,.687,0),.014,iron,'Paint')
    with at((.752,.693,0),z=-90):
        lathe(O,[(0,-.082),(.029,-.051),(.049,.003),(.052,.017),(.045,.023)],iron,'Glaze',14)
        cyl((0,.022,0),.052,.013,_metal,'Glaze',14,cap=False)
        orb((0,.025,0),(.094,.038,.094),iv,'Glaze',n=12,m=6)


def _postbag():
    for s in (-1,1):
        for x in (-.706,-.393):
            pipe((-.535,.342,s*.064),(x,.751,s*.093),.007,iron,n=6)
        pipe((-.797,.751,s*.096),(-.163,.751,s*.096),.009,iron,n=6)
    for j in range(5):
        pipe((-.766+.116*j,.747,-.098),(-.766+.116*j,.747,.098),.007,iron,n=5)
    with at((-.553,.768,0)):
        # Red waterproof canvas pannier with a returning flap, leather guards,
        # cast brass latches and a small postal enamel plate on each face.
        arch((0,.141,0),(.452,.282,.356),.035,_red,'Linen',n=3)
        arch((0,.249,0),(.471,.086,.372),.044,_red_lit,'Linen',n=3)
        arch((0,.219,0),(.474,.009,.375),.043,brick,n=3)
        arch((0,.019,0),(.462,.032,.367),.035,_leather,n=3)
        for side in [-1,1]:
            with at(y=180 if side==1 else 0):
                sign((0,.133,-.18),.192,.095,'plate')
                for x in [-.151,.151]:
                    box((x,.185,-.191),(.029,.193,.009),_leather)
                    box((x,.154,-.197),(.038,.039,.007),gold)
                    box((x,.154,-.201),(.024,.026,.004),_leather)
                    box((x,.155,-.206),(.005,.027,.005),gold)
                    orb((x,.104,-.197),(.01,.01,.006),gold,n=7,m=4)
        for x in [-.151,.151]:box((x,.293,0),(.029,.008,.386),_leather)
        cord([(-.066,.293,0),(-.059,.324,0),(.059,.324,0),(.066,.293,0)],.009,_leather,n=6)


def _post_cycle():
    for x in (-.535,.544):
        with at((x,.342,0)):_wheel(x<0)
    # Double step-through frame, leading fork and rear stays.
    for s in [-1,1]:
        for p in [(-.064,.321,0),(-.164,.744,0)]:
            pipe((-.535,.342,s*.054),p,.012,_red,'Glaze',7)
        cord([(.544,.342,s*.054),(.517,.374,s*.052),(.467,.575,s*.045),
              (.424,.728,s*.034),(.416,.75,0)],.014,_red,'Glaze',n=7)
    pipe((-.064,.321,0),(-.19,.819,0),.021,_red,'Glaze',10)
    pipe((-.19,.819,0),(-.212,.918,0),.015,_metal,'Glaze',9)
    cord([(-.063,.329,0),(.046,.334,0),(.142,.358,0),(.2,.42,0),
          (.263,.513,0),(.349,.668,0),(.412,.737,0)],.023,_red,'Glaze',n=10)
    cord([(-.092,.441,0),(.041,.445,0),(.095,.462,0),(.17,.521,0),
          (.311,.745,0),(.398,.803,0)],.013,_red_lit,'Glaze',n=8)
    for low,high,r0,c in [(.71,.887,.029,_red),(.72,.746,.031,_metal),
                             (.848,.879,.031,_metal),(.88,1.061,.016,_nickel)]:
        pipe((.418-.215*(low-.71),low,0),(.418-.215*(high-.71),high,0),r0,c,'Glaze',10,cap=True)
    # Saddle nose points towards the basket, and the leather has a sewn welt.
    with at((-.189,.921,0)):
        soft((-.031,0,0),(.201,.062,.159),_leather,n=16,m=6,exp=.65)
        soft((.056,-.003,0),(.151,.048,.073),_leather,n=12,m=6,exp=.62)
        for s in [-1,1]:
            pipe((-.084,-.03,.049*s),(-.025,-.078,.014*s),.007,iron,n=5)
            cord([(-.11,-.008,.061*s),(-.051,-.007,.079*s),(.013,-.008,.075*s),(.06,-.008,.034*s),(.124,-.009,.03*s)],.0019,sand,n=4)
    # Swept bars, handbrake cables and a brass bell.
    for s in [-1,1]:
        cord([(.342,1.061,0),(.35,1.063,s*.084),(.348,1.076,s*.147),
              (.306,1.08,s*.219),(.258,1.078,s*.244),(.142,1.069,s*.263)],.012,_nickel,'Glaze',n=8)
        pipe((.274,1.078,s*.241),(.128,1.067,s*.266),.019,_leather,'Linen',9,cap=True)
        pipe((.274,1.078,s*.241),(.266,1.077,s*.242),.02,brass,n=9)
        cord([(.282,1.064,s*.244),(.261,1.038,s*.241),(.166,1.014,s*.251)],.006,_metal,n=6)
        cord([(.28,1.056,s*.241),(.389,1.025,s*.218),(.438,.904,s*.192),(.419,.793,s*.12),
              (.389,.716,s*.08),(.47,.583,s*.061)],.0035,_rubber,n=4)
    cyl((.322,1.09,-.193),.03,.012,iron,n=10)
    orb((.322,1.108,-.193),(.064,.043,.064),gold,'Glaze',n=12,m=6)
    _front_basket()
    _drive()
    _postbag()
    # A solid core keeps the central lane unobstructed. The thin bars and
    # basket don't create individual obstructions for passing avatars.
    solid((0,.46,0),(1.731,.911,.368),'Mail bicycle')


def _umbrella(length,col,trim_color):
    """Folded eight-panel umbrella with a hooked cane handle and a snap tab."""
    h=length
    pipe((0,0,0),(0,.099,0),.006,_rubber,n=7,rt=.009,cap=True)
    pipe((0,h-.247,0),(0,h-.074,0),.0065,_metal,n=7)
    pipe((0,h-.195,0),(0,h-.155,0),.011,brass,n=8)
    # The folded profile twists from ferrule to tie. The outer edge of each
    # gore dips down in the middle and the tip of every spoke projects above it.
    profile=[(.086,.009),(.117,.016),(.34,.032),(.48,.031),(.594,.044),(.679,.061)]
    pts=[];tri=[];ns=[]
    for j,(y,radius) in enumerate(profile):
        for i in range(24):
            theta=tau*i/24+.938*y
            a=radius*[1.,.645,.88][i%3]
            yy=(y-.086)*(h-.291)/.593+.086
            if j==len(profile)-1 and i%3:yy-=.041 if i%3==1 else .026
            pts.append((a*cos(theta),yy,a*sin(theta)))
            theta+=(-.66,.81,.13)[i%3]
            ns.append(norm(V(cos(theta),-.073,sin(theta))))
            if j:
                a=(j-1)*24+i;b=(j-1)*24+(i+1)%24
                tri.extend([(a,a+24,b),(b,a+24,b+24)])
    mesh(pts,tri,col,'Linen',n=ns)
    rim=pts[-24:]
    for i in range(0,24,3):
        p=np.array(rim[i])
        pipe(p,p+Y*.014,.0029,_nickel,n=5,cap=True)
        for k in range(i,i+3):
            a=np.array(rim[k]);b=np.array(rim[(k+1)%24]);d=V(1.017,1,1.017)
            edge=[a,b,b*d-Y*.008,a*d-Y*.008]
            mesh(edge,QUAD,trim_color,'Linen')
            mesh([a,(0,h-.256,0),b],TRI,tint(col,.629),'Linen')
    band=.086+(.48-.086)*(h-.291)/.593
    cyl((0,band,0),.033,.032,trim_color,'Linen',16)
    orb((0,band,-.033),(.013,.013,.006),brass,'Glaze',n=7,m=4)
    hook=[(0,h-.164,0),(0,h-.067,0)]
    for j in range(11):
        a=pi*j/10
        hook.append((.046*(1-cos(a)),h-.055+.046*sin(a),0))
    hook.append((.092,h-.093,0))
    cord(hook,.0123,_leather,'Wood',n=8)
    cyl((.092,h-.094,0),.0125,.009,brass,'Glaze',9)


def _kasatate():
    # A dry cedar rail above a dark iron drip tray, sitting entirely on
    # the eastern third of the indigo dyer's stone-and-wood threshold.
    arch((0,.023,0),(.33,.046,.26),.018,ink,n=3)
    arch((0,.047,0),(.292,.004,.222),.014,'675d52',n=3)
    for s in (-1,1):
        for z in (-.116,.116):
            board((s*.145,.228,z),(.024,.422,.024),nut)
            box((s*.145,.438,z),(.027,.017,.027),brass)
        for y in (.119,.4):
            board((0,y,s*.116),(.316,.049,.021),ash)
            board((s*.144,y,0),(.021,.049,.211),oak)
            for x in [-.129,.129]:
                orb((x,y,s*.13),(.009,.009,.003),brass,n=6,m=4)
    box((0,.398,0),(.013,.017,.238),ink)
    box((0,.398,0),(.297,.021,.013),ink)
    # The longer yellow umbrella echoes the yellow umbrella in the first
    # diary illustration. Shorter pearl and vermilion umbrellas flank it.
    for x,z,h,c,t,ya,xa,za in [(-.071,-.055,.841,'d84b35',iv,-26,4,3),
                              (.069,-.053,.925,'f5b73b','98542b',33,5,-3),
                              (-.056,.054,.882,'ebdfbf','554239',167,-4,4)]:
        with at((x,.05,z),y=ya,x=xa,z=za):
            _umbrella(h,c,t)
    solid((0,.219,0),(.329,.436,.259),'Umbrella rack')


def _syrup_labels():
    # Wrap the swallow maker's emblem around the exposed side of each syrup
    # jar. The printed width follows the cylinder's arc, not its chord.
    key='m_swallow'
    uv=label_uv(key)
    _,_,pw,ph=labels[key]
    width=.063
    height=width*(ph-2)/(pw-2)
    for j in range(3):
        for k in range(5):
            x=.378+k*.144;h=1.219+j*.229+.073
            with at((x,h,-.007),y=16*sin(k*2.17+j*3.9)):
                pts=[];normals=[];coords=[];tr=[]
                for i in range(7):
                    a=(i/6-.5)*width/.0485
                    n=V(sin(a),0,-cos(a))
                    for v in range(2):
                        pts.append(.0485*n+Y*height*(v-.5))
                        normals.append(n)
                        coords.append((uv[0][0]+(uv[2][0]-uv[0][0])*i/6,uv[v][1]))
                    if i:tr.extend([(2*i-2,2*i-1,2*i+1),(2*i-2,2*i+1,2*i)])
                mesh(pts,tr,white,'Minato',coords,normals)
                meta.setdefault('printChecks',[]).append(dict(tag=key,physical=[width,height],pixels=[pw-2,ph-2]))
                cyl((0,.074,0),.044,.008,'e8b469',n=12,cap=False)
                cyl((0,.094,0),.024,.007,'6e4837',n=10,cap=False)


def _citrus(p,angle):
    with at(p,y=angle,x=-37):
        # Cross section of a freshly cut lemon. Citrus segments deliberately
        # stop short of one another to show the fine white membranes.
        lathe(O,[(0,-.043),(.021,-.037),(.036,-.021),(.041,-.005),(.04,.001)],'efae28','Glaze',18)
        disk((0,.001,0),.04,'ffdd53','Glaze',20)
        disk((0,.0015,0),.0365,'fff6cd','Glaze',20)
        for i in range(9):
            a=i*tau/9
            q=lambda t,d:V(cos(t)*d,.002,sin(t)*d)
            mesh([q(a+.288,.004),q(a+.66,.032),q(a+.339,.034),q(a+.025,.032)],QUAD,
                 ['ffdc5f','ffcf42','ffd432'][i%3],'Glaze',n=Y)
        for j in [1,6]:
            with at(y=360*j/9):
                orb((.012,.0026,0),(.007,.001,.003),'fffae0','Glaze',n=6,m=4)


def _ice_counter():
    _syrup_labels()
    # Cutting board at the far right end, behind the little scarlet banner.
    with at((1.206,.972,-.235),y=9):
        arch(O+Y*.012,(.468,.025,.293),.026,'cf945a','Wood',n=4)
        for x in (-.151,.151):
            box((x,.018,0),(.012,.011,.296),nut,'Wood')
        _citrus((-.065,.069,-.04),19)
        _citrus((.033,.069,-.056),-12)
        for x,z in [(-.132,.064),(-.031,.061),(.072,.061)]:
            with at((x,.066,z),y=29+x*171,z=8):
                orb(O,(.112,.079,.082),'f5c035','Glaze',n=12,m=7)
                orb((-.052,0,0),(.018,.018,.021),'e8ad34',n=7,m=4)
                from greenery import blade
                blade(V(.051,.005,0),V(-.034,.056,0),.018,Y,'68853c',x,'citrus',8)
        # Small paring knife, spine against the edge and rivets on the tang.
        with at((.166,.032,.005),74):
            arch((.078,0,0),(.112,.013,.022),.009,bark,'Wood',n=3)
            for x in [.045,.113]:disk((x,.007,0),.0028,_metal,sides=7)
            mesh([(-.119,0,.021),(.029,0,.019),(.029,0,-.011),(-.078,0,-.009)],QUAD,_metal,'Glaze',n=Y)
            mesh([(-.119,0,.021),(-.078,0,-.009),(.029,0,-.011),(.029,-.001,-.018),(-.071,-.001,-.018)],
                 [(0,1,4),(1,2,3),(1,3,4)],_nickel,'Glaze',n=Y)
def machikado():
    state=rnd.getstate()
    try:
        rnd.seed(1457)
        with batch('21 Kazemachi'):
            with at((2.24,.001,-17.114),y=-87):
                _post_cycle()
            with at((1.046,.205,-14.67),y=180):
                _kasatate()
            with at((.789,0,-11.296)):
                _ice_counter()
        cam('121 Mail round',(4.397,1.159,-16.14),(2.217,.616,-17.151),48)
        cam('122 Setouchi lemon',(2.31,1.485,-12.75),(1.542,1.259,-11.48),54)
    finally:
        rnd.setstate(state)
