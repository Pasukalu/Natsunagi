"""Small craft and shop articles, with world scale in metres."""
from props import *
import studio
from contextlib import contextmanager
@contextmanager
def seeded(seed):
    state=rnd.getstate()
    try:
        rnd.seed(seed);yield
    finally:rnd.setstate(state)

def register(name,center,size,text):
    meta['pickups'].append(dict(n='Hold '+name,p=w(center).tolist(),d=list(size),y=yaw(),label=text))

def curtain(x,y,z,width,height,tone,j,long):
    # The printed face and the hem now use *one* folded textile.
    with at((x,y,z)):
        steps=22; rows=12 if long else 7
        pts=[];tr=[];uv=[];ns=[];cs=[]
        phase=1.938*j
        def cloth(u,v):
            folds=sin(12.566*u+phase+.43*v)+.58*sin(21.98*u-.87*phase-.26*v)
            bend=.014*folds*(.23+.77*v)+.021*sin(4.22*u+phase)*v
            return V(width*(u-.5)+.009*sin(v*pi*.77+phase)*v,
                     -height*v+(.004*folds+.007*cos(phase+5*u))*v*v,
                     -.012-bend-.015*v*v)
        for a in range(rows+1):
            for k in range(steps+1):
                u=k/steps;v=a/rows
                pts.append(cloth(u,v))
                ns.append(norm(cross(cloth(u+.001,v)-cloth(u-.001,v),cloth(u,v+.001)-cloth(u,v-.001))))
                uv.append((u,v))
                cs.append(rgb(tone)*(.951+.069*cos(12.566*u+phase+.43*v)+.024*sin(21.98*u-.87*phase)+.048*v))
                if a*k:
                    b=len(pts)-1;c=b-steps-1
                    tr.extend(((c-1,c,b),(c-1,b,b-1)))
        mesh(pts,tr,np.asarray(cs),'Aizome' if long else 'Akane',uv,ns)
        for side in (-1,1):
            with at((side*width*.346,.009,0),z=90):
                torus(O,.022,.0045,brass,'Glaze',16,6)
                pipe((-.013,-.003,-.021),(-.035,-.003,-.021),.0036,gold,n=6)
def facade(width,h,kind):
    # Shadow gaps at the wall sill and stone blocks, pegged joints and coved brackets.
    with seeded(831+kind):
        n=round(width/.623)
        for i in range(n):
            x=(i+.5)*width/n-width*.5
            box((x,.119,-.066),(width/n-.007,.224,.054),shade('ada58d',.13),'Concrete',skip='bdu')
        board((0,.245,-.093),(width+.07,.037,.066),bark,skip='b')
        for side in [-1,1]:
            x=side*(width/2-.04)
            box((x,.156,-.097),(.16,.245,.043),'5a5144',skip='b')
            for y in (.124,.202,1.149,2.183):
                pipe((x,y,-.122),(x,y,-.13),.012,brass,'Glaze',9,cap=True)
            for hh,d in [(2.274,.234),(2.358,.368),(2.446,.518)]:
                board((x-side*.132,hh,-d/2),(.114,.076,d),nut)
                board((x-side*.132,hh,-d-.003),(.123,.063,.018),ash)
        if kind in (0,2):
            for side in (-1,1):
                with at((side*width*.254,(h+2.883)*.5,-.118)):
                    for k in range(-7,8):
                        if k%7==0:continue
                        x=k*width*.0286
                        board((x,-(h-3.388)/2+.203,-.294),(.029,.404,.037),shade('75462c',.16),skip='du')
                    board((0,-(h-3.388)/2+.455,-.295),(width*.448,.021,.085),ash)
                    for k in (-1,0,1):
                        box((k*width*.202,-(h-3.388)/2+.402,-.337),(.05,.057,.013),brass,'Glaze')
        # Each joinery joint is a small physical step in front of the next plane.
        for dx in (-.44,-.13,.17,.46):
            x=dx*width
            for y in (.427,.627,.808):
                pipe((x,y,-.074),(x,y,-.081),.0056,'523524',n=7,cap=True)

def leaf(p,length,halfwidth,angle,lift=0,tone='55863c',mat='Paint'):
    with at(p,y=angle,z=lift):
        pts=[];ns=[];cs=[];tr=[];vein=[]
        for j in range(9):
            u=j/8; a=pi*u
            hh=.17*sin(a)-.048*u+.047*sin(2*a)
            vein.append(V(length*u,length*hh,0))
            for k in range(3):
                side=k-1
                pts.append(vein[-1]+V(0,-abs(side)*.039*length*sin(a),side*halfwidth*(sin(a)**.81)))
                ns.append(norm(V(-.46*cos(a),1,side*.252)))
                cs.append(rgb(tone)*(.78+.22*u+.135*(k==1)+.063*cos(a*3+side)))
                if j*k:
                    b=len(pts)-1
                    tr.extend(((b-4,b-1,b),(b-4,b,b-3)))
        mesh(pts,tr+[(a,c,b) for a,b,c in tr],np.array(cs),mat,n=ns)
        cord([q+Y*length*.003 for q in vein[:8]],.008*length,'b7bb60',mat,n=4)

def mikan(s,leafy,variant):
    with at(mat=np.eye(3)*s):
        # Sunken stem, lobed peel and a five-point calyx.
        pr=[(0,-.038),(.008,-.041),(.022,-.039),(.033,-.034),(.043,-.023),(.048,-.009),(.049,.002),(.047,.015),(.041,.027),(.031,.036),(.019,.041),(.011,.040),(.005,.036),(0,.035)]
        q=lathe(O,pr,'ffffff','Peel',24)
        cc=[]; tone=['ff9f17','ffaa1c','ffb526','f88a0d','ffa522'][variant%5]
        for j,(rad,y) in enumerate(pr):
            for k in range(25):
                a=tau*k/24
                f=.87+.124*(y+.041)/.082+.038*sin(9*a+.4*j)
                cc.append(rgb(tone)*f+[0,8*cos(2*a)+4*j/13,0])
                q.p[j*25+k]+=studio.M@V(cos(a),0,sin(a))*rad*.014*sin(10*a+.07*j)
        q.c=np.clip(cc,0,255)
        for j in range(5):
            with at(y=j*72):
                orb((.006,.039,0),(.014,.003,.007),'638136',n=6,m=4)
        cyl((0,.043,0),.0037,.01,'75752b',n=8,rt=.0028)
        if leafy:leaf((0,.044,0),.062,.014,r(0,360),r(-8,28),'457d37')
def citrus_box():
    # Keep a small set of real fruit on a bed of straw.
    with seeded(122):
        board((0,.152,0),(.547,.028,.337),oak)
        arch((0,.165,0),(.561,.013,.334),.022,'c99a57','Linen',n=3)
        for j in range(36):
            x=r(-.256,.253);z=r(-.133,.138)
            with at((x,.173,z),r(-179,179)):
                cord([V(-.027,0,.01),V(0,.003,0),V(.024,.005,.006)],.0019,shade('eac680',.16),n=4)
        for k in range(3):
            for i in range(5):
                s=r(.94,1.056)
                with at(((i-2)*.103+r(-.003,.003),.172+.041*s,(k-1)*.104+r(-.004,.004)),r(1,360),r(-10,10),r(-14,14)):
                    mikan(s,((i+2*k)%3==0),i+k)
        for j,(x,z) in enumerate(((-.147,.054),(-.046,.056),(.109,.048),(.052,-.055))):
            with at((x,.274,z),y=j*85,z=13-j*7):
                if j==3:
                    register('Island mikan',O,(.101,.084,.101),'拿起蜜柑 · Mikan')
                    with batch('Hold Island mikan'):mikan(1.045,True,1)
                else:mikan(1.016,j!=1,j+3)
        for side in [-1,1]:
            for y in (.043,.118,.195):
                with at((side*.273,y,-.196),x=-90):
                    cyl(O,.0045,.006,'8d7152','Glaze',n=8)
            board((0,.236,side*.181),(.603,.009,.026),shade('c6935e'))
        box((0,.122,-.197),(.293,.109,.004),'f4c67b')
        sign((0,.123,-.201),.283,.102,'m_crate')


def swirl(p,width=.033,height=.05,hue='fff2d9',n=22,m=10):
    """Twisted piping bag with six flutes and a bent peak."""
    with at(p):
        v=[];c=[];t=[];st=[]
        for j in range(m+1):
            u=j/m
            rad=width*(1-u**1.46)**.86*(.89+.16*sin(pi*u*1.87))
            off=width*.351*u**4
            for k in range(n+1):
                a=tau*k/n
                curl=6*a-8.6*u
                b=rad*(1+.129*cos(curl)+.039*sin(curl*2))
                v.append((b*cos(a)+off,height*u,b*sin(a)+off*.35))
                c.append(rgb(hue)*(.885+.072*cos(curl)+.09*u))
                st.append((k/n,u))
                if k*j:
                    f=len(v)-1;h=f-n-1
                    t.extend(((h-1,f-1,h),(h,f-1,f)))
        g=np.asarray(v).reshape(m+1,n+1,3)
        dh=np.gradient(g,axis=0);da=np.gradient(g,axis=1)
        da[:,0,:]=da[:,-1,:]=(g[:,1]-g[:,-2])*.5
        ns=unit(np.cross(dh,da));ns[-1,:,:]=Y
        mesh(v,t,np.clip(c,0,255),'Cream',st,n=ns.reshape(-1,3))

def berry(p,scale=1,lean=0,angle=0):
    # Tapered fresh berry with embedded seeds and a leafy calyx.
    with at(p,y=angle,x=lean):
        profile=[(0,0),(.014,.001),(.021,.004),(.023,.012),(.022,.021),(.017,.034),(.012,.042),(.007,.048),(.003,.05),(0,.0505)]
        o=lathe(O,[(a*scale,b*scale) for a,b in profile],'ed3934','Anmitsu',22,ell=.93)
        o.c=np.repeat([rgb('ee2322')*(.79+.26*h/.05)+V(7,17,11)*h/.05 for a,h in profile],23,axis=0).clip(0,255)
        for j,(r0,h) in enumerate(((.0227,.011),(.021,.023),(.016,.034),(.011,.042))):
            for i in range(9-j):
                theta=tau*(i+.49*(j%2))/(9-j)
                a=V(cos(theta)*r0,h,sin(theta)*r0*.93)*scale
                with at(a,y=90-degrees(theta),x=-j*9):
                    orb(O,V(.00155,.00293,.00113)*scale,'ffcb74','Cream',5,3)
        for j in range(5):
            with at(y=j*72):
                orb((.011*scale,.0009*scale,0),V(.023,.0041,.0105)*scale,'548837','Cream',7,4)

def parfait():
    # Stacked glass courses. Every shell empties in order and the utensil stays.
    with at((.042,.974,-.303),y=7):
        with batch('Hold Strawberry parfait'):
            register('Strawberry parfait',(0,.137,0),(.187,.269,.187),'拿起草莓巴菲 · Parfait')
            p=[(0,.002),(.049,.002),(.056,.004),(.057,.0065),(.055,.009),(.033,.013),(.018,.017),(.011,.024),(.0095,.041),(.010,.057),(.013,.063),(.023,.069),(.042,.075),(.058,.086),(.073,.105),(.081,.122),(.091,.146),(.097,.159),(.097,.162),(.095,.1635),(.092,.161),(.089,.154),(.080,.132),(.069,.108),(.053,.089),(.033,.078),(.015,.075),(0,.075)]
            lathe(O,p,'cbf1ff','Glass',48)
            for y,r0,s in [(.008,.054,.00095),(.061,.011,.0014),(.068,.02,.001),(.161,.095,.00165)]:
                torus((0,y,0),r0,s,'fff1b9','Glaze',40,6)
            for j in range(12):
                with at(y=j*30):
                    cord([(.028,.070,0),(.053,.082,0),(.069,.1,0),(.081,.122,0),(.09,.143,0)],.00153,sky,'Glass',n=5)
            with at((.029,.085,.031),y=-13,z=-20,x=9):
                orb(O+Y*.024,(.03,.047,.007),'c4d5de','Glaze',14,7)
                lathe(O,[(.004,.035),(.0032,.085),(.0038,.216),(.006,.243),(.0061,.259),(.003,.266),(0,.267)],'dbc58a','Glaze',12,ell=.53)
                orb((0,.249,0),(.009,.022,.007),'876148','Glaze',9,6)
        with batch('Float Parfait 1'):
            lathe(O,[(0,.0755),(.022,.076),(.039,.082),(.052,.09),(.062,.101),(.067,.108),(0,.111)],'b71c36','Anmitsu',32)
            lathe(O,[(.066,.108),(.07,.114),(.072,.119),(.071,.12),(0,.121)],'ffd9bd','Cream',32)
            for j in range(22):
                with at(y=j*360/22):
                    orb((.057,.105,0),(.011,.013+.004*cos(j),.012),'e54e44' if j%3 else 'f3a343','Anmitsu',7,4,.68)
        with batch('Float Parfait 2'):
            lathe(O,[(0,.1195),(.071,.12),(.075,.131),(.081,.139),(.084,.149),(.082,.154),(0,.156)],'fff1ca','Cream',32)
            for j in range(13):
                with at(y=j*360/13):
                    orb((.069,.14,0),(.019,.036,.028),'ff7453' if j%2 else 'e63534','Anmitsu',12,7)
                    if not j%2:orb((.077,.14,0),(.004,.022,.014),'ffc0a2','Cream',9,6)
            lathe(O,[(.08,.148),(.087,.154),(.086,.158),(0,.159)],'da3944','Anmitsu',36)
        with batch('Float Parfait 3'):
            lathe(O,[(0,.158),(.087,.159),(.088,.168),(.079,.179),(.056,.186),(0,.189)],'fff0cd','Cream',36)
            for j in range(9):
                a=tau*j/9
                with at(y=j*40.):
                    swirl((.068,.166,0),.026,.039,'fff9e6',18,8)
            # Cross-hatched fan wafer, baked edges and embossed handle.
            with at((-.046,.226,.017),y=16,z=26,x=11):
                arch(O,(.052,.134,.0075),.007,'edaf5c','Cream',axis='z',n=5)
                for k in range(-6,7):
                    for s in [-1,1]:
                        y=k*.012
                        lo=max(-.023,-.061-y);hi=min(.023,.061-y)
                        if hi>lo:
                            pipe((lo*s,y+lo,-.004),(hi*s,y+hi,-.004),.001,'ffe19e','Cream',5)
            with at((.006,.199,-.014)):
                scoop=orb(O,(.132,.112,.127),'ffb7aa','Cream',32,17)
                # Soft scoop ridges with a strawberry ribbon running down one side.
                u=scoop.uv[:,0]*tau;v=scoop.uv[:,1]
                scoop.p+=scoop.n*(.0012*np.cos(v*28+u*3)+.0006*np.sin(13*u+v*17))[:,None]
                for j in range(4):
                    a=-.75-j*.55
                    cord([V(.066*cos(a+.073*sin(7*t))*sin(t),.055*cos(t),.064*sin(a+.073*sin(7*t))*sin(t)) for t in np.linspace(.34,1.23+j*.134,10)],.0023 if j%2 else .0036,'db3343','Anmitsu',7)
                for j in range(34):
                    a=j*2.399;t=r(.2,1.641)
                    orb((.066*cos(a)*sin(t),.056*cos(t),.0635*sin(a)*sin(t)),(.006,.004,.005),choice(['ee715e','fff3cd','ffc875']),'Cream',6,3)
        with batch('Float Parfait 4'):
            swirl((0,.242,-.008),.035,.044,'fffae6',30,14)
            berry((-.035,.239,-.017),1.05,-22,40)
            berry((.033,.235,.004),.91,31,32)
            for j in range(3):
                leaf((-.008,.254,.019),.058,.016,17+j*48,42-6*j,'47994f','Cream')
            for j in range(3):
                a=4.12+j*.55
                orb((.051*cos(a),.233,.051*sin(a)),(.022,.022,.022),'43427b','Anmitsu',12,7)
            orb((-.002,.291,-.011),(.034,.033,.033),'b71226','Anmitsu',18,10)
            cord([(-.002,.305,-.011),(.003,.319,-.01),(.014,.334,-.006),(.027,.342,.003)],.00137,'6e7325','Cream',6)
        # A hand-turned dark coaster remains in the shop.
        lathe(O,[(0,-.002),(.07,-.002),(.074,0),(.073,.00125),(.066,.00125),(0,.00125)],'733227','Wood',32)
        torus((0,.0021,0),.0675,.00085,gold,'Glaze',34,4)


def moving(name,p=O):
    meta.setdefault('rig',[]).append(dict(n=name,p=w(p).tolist(),y=yaw()))
    return batch(name)

def ice_machine():
    red='c23123';ox='77241e';cream='ffecbd';steel='94b1b8';black='3a2921';metal='da9951'
    # Enameled stepped plinth with gilding, cast feet, drip plate and fasteners.
    for side in (-1,1):
        for z in (-.113,.113):
            cyl((.183*side,.006,z),.032,.012,black,n=14)
            with at((side*.189,.046,z)):
                cyl(O,.012,.01,metal,'Glaze',12)
                cyl(Y*.006,.008,.008,steel,'Glaze',6)
    for width,depth,top,h,tone in [(.497,.349,.024,.022,ox),(.501,.353,.029,.005,metal),(.488,.341,.041,.013,red),(.471,.321,.046,.005,'e8563a')]:
        arch((0,top-h/2,0),(width,h,depth),.051,tone,'Glaze',n=6)
    lathe(O,[(.125,.045),(.130,.05),(.129,.057),(.125,.061),(.121,.056),(.084,.052),(0,.052)],steel,'Glaze',40)
    for a in range(3):torus((0,.053+.001*a,0),.079+.012*a,.0018,'3a4852',n=32,h=4)
    solid((0,.026,0),(.256,.052,.256),'Shaver plate')
    for side in (-1,1):
        with at((.191*side,0,.006)):
            lathe(O,[(.041,.046),(.042,.053),(.029,.068),(.028,.09),(.024,.1),(.019,.122),(.016,.342),(.021,.365),(.024,.378),(.033,.396),(.029,.413),(.029,.473)],red,'Glaze',24)
            for y,rad in [(.066,.031),(.086,.029),(.107,.024),(.227,.022),(.261,.022),(.379,.026),(.415,.032)]:
                lathe(O,[(rad-.003,y-.006),(rad,y-.004),(rad,y+.004),(rad-.002,y+.006)],metal,'Glaze',24)
            for a in range(7):
                with at(y=360*a/7):
                    pipe((.02,.113,0),(.017,.219,0),.0015,'f16c42','Glaze',5)
            cord([(0,.36,0),(-.008*side,.385,0),(-.031*side,.409,0),(-.066*side,.419,0),(-.096*side,.426,0)],.012,red,'Glaze',9)
            beam((0,.253,0),(-.082*side,.274,0),.021,ox,'Glaze',.038)
            with at((0,.248,-.022),x=-90):cyl(O,.011,.013,metal,'Glaze',6)
    # Stationary planing head, teeth and ice block pressed by a fluted ram.
    for y,rad,h,tone in [(.251,.144,.014,black),(.264,.157,.015,red),(.274,.16,.005,metal),(.281,.151,.009,steel)]:
        cyl((0,y,0),rad,h,tone,'Glaze',40)
    for i in range(18):
        with at(y=20*i):
            pipe((.123,.27,0),(.123,.244,0),.0055,steel,'Glaze',6,rt=.004,cap=True)
    with moving('Kori block',(0,.285,0)):
        lathe(O,[(.119,.285),(.123,.292),(.123,.387),(.117,.398)],'c6e7ee','Cream',42)
        lathe(O,[(.125,.286),(.125,.398)],'ffffff','Glass',36)
        for t in range(10):
            with at(y=t*36):
                for u in (-1,1):
                    cord([(.1236,.328,-.023*u),(.124,.34,0),(.1236,.352,.007*u)],.0025,'f6ffff','Cream',n=5)
    # Press head and threaded shaft.
    for width,h,d,y,tone in [(.432,.012,.219,.448,ox),(.451,.051,.233,.479,red),(.455,.005,.238,.507,metal),(.44,.01,.22,.514,red)]:
        arch((0,y,0),(width,h,d),.054,tone,'Glaze',n=6)
    for side in (-1,1):
        cyl((.19*side,.525,0),.019,.018,metal,'Glaze',8,rt=.015)
        for dx in range(3):
            arch((side*(.118+dx*.018),.481,-.117),(.007,.024,.005),.003,cream,'Glaze',axis='z',n=3)
    arch((0,.481,-.122),(.186,.048,.014),.013,metal,'Glaze',axis='z',n=5)
    for side in (-1,1):orb((side*.079,.481,-.131),(.006,.006,.005),cream,'Glaze',8,4)
    sign((0,.481,-.132),.135,.038,'m_sweets')
    cyl((0,.535,0),.035,.029,red,'Glaze',24,rt=.023)
    torus((0,.549,0),.023,.004,metal,'Glaze',26)
    with moving('Kori spindle',(0,.437,0)):
        for y,rad,h,tone in [(.406,.145,.017,steel),(.419,.132,.013,red),(.437,.052,.026,metal)]:
            cyl((0,y,0),rad,h,tone,'Glaze',40)
        cyl((0,.47,0),.019,.086,steel,'Glaze',24)
        cyl((0,.566,0),.0135,.157,steel,'Glaze',20)
        cord([(cos(t)*.014,.53+.112*t/(tau*9),sin(t)*.014) for t in np.linspace(0,9*tau,122)],.0025,metal,'Glaze',5)
        pipe((-.078,.652,0),(.078,.652,0),.009,metal,'Glaze',12,cap=True)
        for s in [-1,1]:orb((.074*s,.652,0),(.044,.024,.024),'59291c','Wood',12,6)
    pipe((.19,.48,0),(.287,.48,0),.022,steel,'Glaze',18)
    pivot=(.282,.48,0)
    # A single axis, used for both the collider and the moving wheel.
    with moving('Kori wheel',pivot),at(pivot),at(z=90):
        lathe(O,[(.161,-.014),(.166,-.019),(.185,-.019),(.192,-.012),(.192,.012),(.185,.019),(.166,.019),(.161,.014),(.161,-.014)],red,'Glaze',56)
        for side in [-1,1]:
            torus((0,.019*side,0),.178,.0027,metal,'Glaze',52,5)
        for j in range(6):
            with at(y=j*60):
                cord([(.023,0,.0),(.055,0,.012),(.087,0,.017),(.129,0,.011),(.167,0,0)],.0105,red,'Glaze',10)
                cyl((.146,0,.006),.014,.024,red,'Glaze',n=10)
                cyl((.145,-.014,.006),.006,.008,metal,'Glaze',n=8)
        cyl(O,.039,.069,red,'Glaze',n=28)
        cyl((0,-.033,0),.033,.012,metal,'Glaze',n=22)
        cyl((0,-.046,0),.018,.019,steel,'Glaze',n=6)
        with at(y=55):
            pipe((.141,.014,0),(.141,-.137,0),.009,metal,'Glaze',12,cap=True)
            lathe((.141,0,0),[(.008,-.134),(.013,-.127),(.017,-.107),(.015,-.078),(.01,-.048),(.012,-.034),(.007,-.029)],'552c1b','Wood',20)
            for k in [-.13,-.035]:torus((.141,k,0),.012,.003,gold,'Glaze',16,5)
    # Bowl, removable and correctly aligned in its tray.
    with at((0,.052,0)):
        with batch('Hold Shirokuma'):
            register('Shirokuma',(.0,.075,0),(.198,.149,.193),'拿起刨冰 · Kakigori')
            lathe(O,[(0,.001),(.044,.001),(.046,.003),(.046,.011),(.053,.013),(.066,.019),(.078,.029),(.092,.045),(.102,.069),(.107,.09),(.111,.098),(.109,.101),(.104,.102),(.102,.093),(.094,.069),(.086,.048),(.074,.036),(.048,.021),(0,.019)],'fff8e8','Glaze',42)
            for rd,y in ((.046,.007),(.099,.06),(.108,.092),(.109,.099)):
                torus((0,y,0),rd,.0017,'1f5493','Glaze',42,5)
            for j in range(12):
                with at(y=30*j):
                    orb((.093,.051,0),(.006,.012,.009),'235885','Glaze',7,4)
        with moving('Float Kori snow',(0,.081,0)):
            disk((0,.082,0),.099,'d8f4ff','Cream',40)
            o=lathe(O,[(.098,.079),(.1,.093),(.096,.105),(.086,.121),(.072,.138),(.051,.152),(.034,.159),(.014,.162),(0,.164)],'f5ffff','Cream',38)
            for k in range(62):
                a=k*2.399
                d=r(.005,.096)
                h=.091+.071*sqrt(1-(d/.1)**2)
                orb((d*cos(a),h,d*sin(a)),(.014,.011,.014),choice(['e3efff','fffbeb','ffffff']),'Cream',7,4)
        for j,tone in enumerate(('e62d39','f8bc21','7fa638')):
            with moving('Float Syrup '+str(j),(0,.081,0)):
                with at((0,.168,0)):
                    o=lathe(O,[(.086,-.041),(.075,-.023),(.057,-.012),(.039,-.005),(.022,.000),(0,.003)],tone,'Anmitsu',38)
                    for k in range(39):
                        t=k*tau/38
                        scale=.012*sin(7*t)+.002*sin(12*t)-.005
                        o.p[k]+=studio.M@V(-.59*scale*cos(t),scale,-.59*scale*sin(t))
                for k in range(3):
                    with at((.019*(k-1),.171,.009*(k%2))):
                        orb(O,(.023,.021,.021),('7a302a','ffa325','643034')[j],'Anmitsu',10,6)
    # Separate short streams, each starting at the blade and accelerating
    # down to the rising mound. No merged unanimated spray.
    for row,name in enumerate(('Kori flakes','Kori flurry A','Kori flurry B')):
        with moving(name,(0,.239,0)):
            for i in range(17 if not row else 16):
                orb((r(-.043,.043),.237-r(0,.018),r(-.038,.038)),(.006,.008,.006),'f2fcff','Cream',5,3)


def pottery(i):
    tall=i in (1,4)
    tone=['fff3dd','407777','f8d4ad','184890','eee5d8','bbddce'][i]
    rim=['305991','d4a566','935b3e','f2cf85','8b5735','235657'][i]
    label='拿起花器 · Vase' if tall else '拿起茶碗 · Bowl'
    key=('Seigaiha','Aoba','Hagi','Ruri','Shino','Asagi')[i]
    with batch('Hold '+key):
        if tall:
            if i==1:
                profile=[(0,.001),(.054,.001),(.058,.004),(.06,.014),(.069,.017),(.084,.024),(.096,.042),(.104,.069),(.104,.098),(.097,.126),(.082,.149),(.061,.164),(.042,.178),(.029,.196),(.024,.232),(.025,.258),(.032,.276),(.034,.283)]
            else:
                profile=[(0,.001),(.044,.001),(.052,.004),(.052,.011),(.058,.015),(.072,.024),(.081,.037),(.094,.066),(.099,.096),(.098,.118),(.091,.143),(.082,.164),(.066,.185),(.051,.206),(.041,.223),(.034,.246),(.031,.267),(.031,.302),(.036,.324),(.043,.335)]
            top=profile[-1][1];rad=profile[-1][0]
            register(key,(0,top*.5,0),(.19,top,.19),label)
            q=lathe(O,profile,tone,'Stoneware',40); q.uv[:,1]=q.uv[:,1]/top+2.
            lathe(O,[(rad,top),(rad-.001,top+.003),(rad-.004,top+.004),(rad-.007,top+.002),(.022,top-.02),(.02,top-.052),(0,top-.052)],rim,'Glaze',40)
            torus((0,top,0),rad,.0016,gold,'Glaze',40,5)
            disk((0,top-.038,0),.021,'394831','Glaze',24)
            # Curving leafy sprigs stay attached when the vase is lifted.
            for j in range(4):
                with at((0,top-.039,0),y=95*j+17):
                    end=V(.061+.028*sin(j*3.71),.200+.041*cos(4*j),.01)
                    mid=V(.009,.092,0)
                    cord([O,mid*.55,mid,(mid+end)*.5-X*.012,end],.0021,'597540',n=6)
                    leaf(mid,.083,.019,15+j%2*149,31,'599054')
                    with at(end,x=14,z=-33):
                        for k in range(6):
                            with at(y=k*60):
                                orb((.017,.002,0),(.036,.012,.021),'efe3fc' if i==1 else 'ffe1cd','Cream',8,5)
                        orb((0,.007,0),(.017,.011,.017),'f0bb47','Cream',9,5)
        else:
            # Each bowl has its own thrown profile, rolled edge, interior and foot ring.
            h=[.116,0,.094,.131,0,.105][i];rad=[.107,0,.118,.095,0,.113][i]
            register(key,(0,h*.51,0),(rad*1.94,h,rad*1.94),label)
            def curve(u):
                if i==2:return .45+.57*u**.56-.02*u*u
                if i==3:return .43+.54*(1-(1-u)**2.72)+.03*u
                if i==5:return .43+.54*(1-(1-u)**1.79)+.03*sin(u*2)
                return .44+.56*(1-(1-u)**1.46)
            p=[(curve(k/14)*rad,.012+(h-.012)*k/14) for k in range(15)]
            a=p[-1][0]
            lathe(O,[(0,.004),(.031,.004),(.032,.001),(.04,.001),(.042,.003),(.042,.01),p[0]],'ecd8b5','Glaze',36)
            q=lathe(O,p,tone,'Stoneware',40);q.uv[:,1]=(q.uv[:,1]-.012)/(h-.012)+(4. if i in (2,5) else 0.)
            lathe(O,[(a,h),(a-.001,h+.002),(a-.004,h+.0025),(a-.006,h)]+[(x-.006,y+.004) for x,y in p[-2::-1]]+[(.033,.015),(0,.014)],'fff6de' if i!=3 else '97d1d2','Glaze',40)
            torus((0,h+.001,0),a-.0021,.002,rim,'Glaze',40,6)
            torus((0,.016,0),.032,.001,rim,'Glaze',28,5)
            for j in range(5):
                with at(y=j*72):
                    orb((.011,.0148,0),(.02,.00165,.009),rim,'Glaze',8,4)
            orb((0,.0155,0),(.008,.0015,.008),gold,'Glaze',8,4)
        torus((0,.007,0),.054 if i==1 else .052 if tall else .042,.0015,rim,'Glaze',28,5)
    # Hexagonal woven mats and a woven tag beside each vessel.
    with at((0,-.0015,0)):
        cyl(O,.115 if tall else .092,.004,'b18758','Linen',n=12)
        torus((0,.001,0),.108 if tall else .085,.0018,ebony,'Wood',n=24,h=4)
def kiln_display(span):
    for i in range(6):
        with at(((i-2.5)*span/6,.765,-.027+.049*cos(i*3.09)),y=13*sin(i*2.39)):
            pottery(i)
    # A smaller stacked series and one round tea caddy on the former bare tier.
    for side in (-1,1):
        with at((side*.976,.124,-.006)):
            if side<0:
                for k in range(4):
                    q=lathe((0,k*.039,0),[(.036,.001),(.036,.011),(.072,.02),(.107,.047),(.112,.068),(.106,.07),(.092,.05),(.068,.032),(.042,.021),(0,.021)],'e3edd3','Glaze',28)
                    torus((0,k*.039+.068,0),.11,.002,'265481','Glaze',30,5)
            else:
                o=lathe(O,[(0,0),(.081,0),(.099,.022),(.106,.072),(.103,.133),(.082,.17),(.074,.176),(.074,.192)],'406563','Stoneware',32)
                o.uv[:,1]/=.192
                lathe(O,[(.083,.192),(.083,.205),(.065,.216),(.016,.223),(.02,.24),(0,.245)],ash,'Wood',32)


def cabinet(span):
    # Recessed service alcove: old slatted oak, pulled brass cup handles,
    # a narrow rack of lacquerware and three small stoneware syrup jugs.
    with seeded(7304):
        for k in range(18):
            board((((k+.5)/18.-.5)*span,1.496,.026),(span/18-.004,.991,.016),shade('633f32',.096),skip='bdu')
        for h in (1.024,1.466,1.924):
            board((0,h,.004),(span-.016,.04,.04),'543324',skip='b')
        for x in (-1.464,-1.088,-.642,-.225,.188,1.173,1.564):
            board((x,1.479,.006),(.022,.906,.031),shade(nut),skip='bdu')
        board((-.717,1.338,-.061),(1.66,.034,.16),'88553a',skip='b')
        board((-.717,1.359,-.139),(1.667,.016,.021),ash)
        for x in (-1.38,-.161):
            beam((x,1.196,.008),(x,1.328,-.119),.028,bark)
        for k in range(3):
            with at((-.517+k*.191,1.356,-.044)):
                lathe(O,[(.042,0),(.046,.012),(.055,.046),(.052,.087),(.032,.116),(.022,.127),(.024,.167)],('c8d5bc','b17a51','738c8e')[k],'Glaze',18)
                torus((0,.154,0),.024,.004,iv,'Glaze',18,5)
                cyl((0,.173,0),.022,.015,brass,n=14)
                for y in (.043,.075):torus((0,y,0),.055,.0018,sand,'Glaze',17,4)
        for x in (-1.33,-1.115):
            for j in range(3 if x<-1.2 else 4):
                with at((x,1.36+j*.029,-.058)):
                    lathe(O,[(.033,0),(.034,.012),(.063,.023),(.079,.053),(.082,.065),(.077,.068),(.061,.033),(0,.025)],'943830' if j%2 else '433028','Glaze',20)
                    torus((0,.066,0),.079,.0019,gold,'Glaze',20,4)
        for j in range(2):
            for k in range(3):
                with at((-.487+.237*k,1.097+j*.126,-.024)):
                    board(O,(.233,.121,.082),shade('9a6340',.118),skip='b')
                    for s in [-1,1]:pipe((.038*s,0,-.04),(.038*s,0,-.055),.008,brass,'Glaze',n=7)
                    pipe((-.043,0,-.056),(.043,0,-.056),.005,brass,'Glaze',n=7)
        for x in (-.683,.638):
            pipe((x,1.867,.0),(x,1.867,-.158),.013,iron,n=7)
        # Fine inlay in the edge of the front counter.
        for y in (.882,.946):
            board((0,y,-.433),(span+.113,.009,.011),oak)

