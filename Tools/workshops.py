"""The dye room, shipwright's counter, tea veranda and west pier."""
from minami import *
from minato import cedar_screen, surround,sudare
from suzumi import curtain
def action(name,p,d,mode,label):
    meta.setdefault('craft',[]).append(dict(n=name,p=w(p).tolist(),y=yaw(),d=d,index=mode,label=label))

def panel(p,dx,dy,dz,c=oak):
    arch(p,(dx,dy,dz),.014,c,'Wood',n=3)
def stile(x0,x1,y,h,z,d,c,mat='Wood',block=False):
    if x1>x0:box(((x0+x1)*.5,y,z),(x1-x0,h,d),c,mat,block=block)
def shell(width,d,h,wood,wall,door,kind):
    half=width/2
    a=door-.596;b=door+.596
    # Replace the closed volume with an actual opening and a rear wall.
    for side in (-1,1):
        box((side*(half-.049),h/2,d*.5),(.098,h,d),wall,block='Workshop side')
    box((0,h/2,d-.067),(width-.196,h,.134),wall,block='Workshop rear')
    for l,r0 in ((-half,a),(b,half)):
        stile(l,r0,1.14,2.28,.048,.096,wall,'Paint','Workshop facade')
        # Meet the plaster at z=0 and the first siding course at y=.304.
        # The exposed jamb ends must not have overlapping side faces.
        stile(l,r0,.152,.304,-.0305,.061,'736858','Paint')
        for j in range(5):stile(l,r0,.377+.154*j,.146,-.034,.061,shade(wood,.105))
        for j in range(2):stile(l,r0,.307+.767*j,.139,-.084,.038,wood)
        for j in range(7):
            mid=l+(r0-l)*(j+.5)/7
            board((mid,.175,-.09),((r0-l)/7-.005,.238,.048),'8d8578',skip='bd')
    box((0,(2.28+h)/2,.048),(width,h-2.28,.096),wall,block='Workshop lintel')
    for y in [2.293,h-.112]:board((0,y,.025),(width+.15,.139,.256),wood)
    for y in (.307,1.074,2.293,h-.112):
        board((0,y,d),(width+.15,.139,.203),wood)
        for k in [-1,1]:board(((half+.05)*k,y,d*.5),(.044,.139,d-.18),wood)
    if h>4:board((0,2.868,d*.5),(width+.145,.148,d+.146),wood)
    # Split threshold and a low step across the existing pavement.
    face((0,.009,d*.5),X*(width-.13),Z*d,'453129',bake=False)
    solid((0,.097,d*.5),(width-.175,.204,d-.13),'Workshop boards')
    # The sill and first floorboard used to share 83.75 mm of their top
    # surface. Butt them against a single expansion joint under the trim.
    front,back,gap=-.573,.085,.0025
    for j in range(20):
        z0=j*d/20+gap*.5 if j else back+gap
        z1=(j+1)*d/20-gap*.5
        board((0,.17,(z0+z1)*.5),(width-.166,.06,z1-z0),shade('b17850',.095),skip='d')
    board((door,.159,(front+back)*.5),(1.41,.082,back-front),ash)
    solid((door,.099,-.253),(1.414,.20,.656),'Workshop sill')
    box((door,.05,-.665),(1.5,.10,.184),'aeaa97',block='Workshop step')
    for z in (-.379,-.121):board((door,.2,z),(1.28,.004,.015),nut)
    board((door,.2,back+gap*.5),(1.28,.0024,.009),nut)
    surround((door,1.186,-.107),1.251,2.187,.205,wood,.089)
    board((door,2.278,.226),(1.409,.1,.276),nut)
    for x in [-half+.088,half-.088]:
        for z in (.283,d-.159,d*.5):
            board((x,1.437,z),(.173,2.632,.131),wood)
        for y in [.307,.889,2.373]:board((x,y,d*.5),(.137,.096,d-.199),nut)
    for j in range(12):
        # Seat each ceiling end 23 mm into the wall, away from the exterior plaster.
        board((0,2.667,(j+.5)*d/12),(width-.15,.074,d/12-.002),shade('8c5e43',.085),skip='u')
    solid((0,2.69,d*.5),(width,.131,d),'Workshop ceiling')
    for j in range(4):
        board((0,2.565,.348+j*(d-.697)/3),(width-.12,.144,.14),nut)
    for x in (-.998,1.154):pendant((x,2.195,2.033),.453,.735)
    for x in [-1.16,.99]:lamp((x,1.85,2.86),2.9,1.15)
    with at((door,1.211,.213)):
        tag='Indigo' if kind==2 else 'Marine'
        action(tag+' door',O,(1.17,1.965,1.466),0,'推开格栅门 · Slide open')
        with moving('Craft '+tag+' door',O):
            for side in (-1,1):
                cedar_screen((side*.31,0,0),.548,1.925,.093,wood,'e4ceb0' if kind==2 else '96acaa')
                for k in (-1,1):
                    z=k*.09
                    slide((side*.066,-.238,z),(side*.066,.013,z),.016,brass)
                    for y in [-.213,-.011]:
                        slide((side*.066,y,0),(side*.066,y,z),.012,ink)
                        cyl((side*.066,y,z),.02,.015,gold,n=16)
            board((0,0,.057),(.025,1.987,.02),nut)
            with seeded(932):
                board(O,(.01,1.986,.07),wood)
            for y in (-.793,.741):
                for k in [-1,1]:board((0,y,k*.065),(1.21,.106,.021),nut)
    # An interior window sill and a storage rail, clear of the moving leaf.
    # Leave the full depth of the rear handle clear over the sliding run.
    board((.71,.993,.389),(3.063,.054,.107),ash)
    for i in range(17):
        board((-.762+i*.184,1.578,.368),(.032,1.105,.04),wood)
    for i in range(3):board((.711,1.071+.501*i,.349),(3.067,.044,.036),oak)
    for i in [-1,0,1]:
        board((i*1.43,1.438,d-.158),(.101,2.396,.096),wood)
    for k in [.357,.928,2.375]:board((0,k,d-.171),(width-.165,.097,.114),wood)
    with at((.148,.201,d-.593)):
        panel((0,.319,0),4.05,.623,.612,nut)
        solid((0,.342,0),(4.08,.689,.65),'Workshop bench')
        panel((0,.654,0),4.097,.061,.681,ash)
        for jj in range(8):
            for kk in [0,1]:
                x=(jj-3.5)*.491;y=.191+.267*kk
                board((x,y,-.316),(.481,.252,.038),shade('965d40',.13))
                board((x,y,-.339),(.434,.202,.015),shade('af7851',.12),bevel=.003)
                arch((x,y,-.355),(.112,.05,.019),.02,bark,axis='z')
                slide((x-.059,y,-.383),(x+.059,y,-.383),.008,brass)
                for side in [-1,1]:slide((x+.05*side,y,-.352),(x+.05*side,y,-.382),.006,brass)
    with at((0,.886,d-.633)):
        if kind==2:dye()
        else:helm()
    # A clear short aisle connects the sliding door to the working counter.
    for side in [-1,1]:
        x=side*(half-.36)
        with at((x,.201,d*.483),y=90*side):
            solid((0,.474,0),(1.922,.94,.488),'Workshop side case')
            for dx in [-.927,0,.927]:
                board((dx,.985,.159),(.064,1.97,.071),nut)
                board((dx,.478,-.213),(.053,.956,.056),nut)
            for j in range(5):
                y=.062+.452*j
                board((0,y,0),(1.924,.054,.473),oak,bevel=.004)
                for k in [-1,1]:
                    xx=.46*k
                    with at((xx,y+.028,-.05)):
                        if kind==2:
                            for t in range(4):
                                c=(navy,'86ada7','e3c59e','9f412e','385578')[(t+j+k)%5]
                                with at((.01*sin(t*13+j),.039+t*.077,0),y=2.35*sin(3*j+t+k)):
                                    soft(O,(.614,.078,.318),c,n=20,m=10,exp=.35)
                                    for end in [-1,1]:
                                        # The selvedge returns over the top fold.
                                        box((end*.193,0,-.1575),(.03,.059,.005),iv)
                                        if t==3:box((end*.193,.038,-.024),(.03,.003,.231),rice)
                                    if t==3:
                                        cord([(.284*u,.001,-.16+.022*abs(u)**6) for u in np.linspace(-1,1,17)],.0023,tint(c,.66),'Linen',5)
                        elif j%2==0:
                            # A continuous coil with two contrasting bindings and a returned tail.
                            with at(y=27*j+53*k):
                                hue=('bb8753','d1a673','a27d55')[j//2]
                                turns=np.linspace(0,4.13,121)
                                points=[(.139*cos(u*tau),.029+.056*u,.139*sin(u*tau)) for u in turns]
                                points.extend([(.064,.264,.119),(.009,.271,.135),(-.041,.26,.116),(-.065,.24,.073),(-.058,.203,.028)])
                                cord(points,.028,hue,n=7)
                                for dx in (-.139,.139):
                                    with at((dx,.136,0)):
                                        centre=.005 if dx>0 else -.018
                                        height=.141 if dx>0 else .115
                                        pts=[(.032*np.sign(cos(a))*abs(cos(a))**.5,centre+height*np.sign(sin(a))*abs(sin(a))**.48,0) for a in np.linspace(0,tau,25)]
                                        cord(pts,.006,navy if k>0 else plum,n=6)
                        else:
                            arch((0,.133,0),(.617,.265,.295),.03,shade(enamel),n=4)
                            box((0,.242,-.15),(.513,.013,.008),gold)
                            box((0,.134,-.15),(.147,.046,.011),ink)
                            with seeded(793):
                                arch((0,.264,0),(.628,.021,.303),.028,'375c61',n=4)
                                for u in (-1,1):
                                    box((u*.21,.227,-.156),(.049,.059,.019),brass,bevel=.004)
                                    box((u*.21,.224,-.169),(.028,.026,.009),sand)
                                slide((-.062,.133,-.167),(.062,.133,-.167),.009,alloy,'Paint',9)
                                for u in (-1,1):slide((u*.058,.133,-.15),(u*.058,.133,-.167),.009,iron,'Paint',8)
def dye():
    # Indigo vat with bamboo hoops, reflected ripples and a lifting rack.
    with at((-.38,0,-.036)):
        lathe(O,[(.247,0),(.252,.018),(.269,.305),(.275,.319),(.271,.328),(.247,.328),(.246,.042),(0,.042)],'884c30','Wood',48)
        for h in (.045,.257,.286):torus((0,h,0),.252+.061*h,.009,'bb9455',n=40,h=7)
        for k in range(24):
            with at(y=15*k):slide((.251,.017,0),(.268,.305,0),.0024,bark,'Paint',5)
        disk((0,.289,0),.245,'1d4172','Glaze',48)
        for k in (.192,.231):torus((0,.289,0),k,.0016,'7495ae','Glaze',48,5)
        for side in [-1,1]:
            board((side*.301,.552,.003),(.044,1.101,.066),nut,bevel=.004)
            slide((side*.295,.116,-.037),(side*.295,1.088,-.037),.006,brass)
            board((side*.302,.049,.018),(.095,.098,.34),nut)
            for y in (.132,.937):boss((side*.3,y,-.032))
        board((0,1.093,0),(.697,.051,.083),oak)
        action('Indigo bath',(0,.444,-.06),(.61,.838,.438),1,'浸染手巾 · Indigo dye')
        with moving('Craft Indigo bath',(0,.961,0)):
            slide((-.35,.96,0),(.35,.96,0),.019,ash,'Wood',16)
            for x in [-.295,.295]:
                cyl((x,.957,0),.041,.046,brass,n=20)
                cyl((x,.957,0),.042,.012,navy,n=20,cap=False)
                with at((x,.956,-.04),x=-90):cyl(O,.011,.008,brass,n=12)
        for k,c in enumerate(('efe4c3','567999','233668','1c6065')):
            with moving('Craft Scarf '+str(k),(0,.96,0)):
                curtain(0,.945,0,.348,.566,c,k,True)
    # Bolts of cotton and a stencil drying rail.
    for i in range(7):
        with at((.277+i*.173,0,.13+.03*sin(i*5))):
            h=.455+.081*(i%3)
            tone=(navy,'c7654c','dcb765',enamel,'839dad','a84946','e9e2cf')[i]
            cyl((0,h*.5,0),.081,h,tone,'Linen',n=26)
            for y in [.052,.061,h-.091]:
                cyl((0,y,0),.082,.005,iv,n=26,cap=False)
            torus((0,h,0),.036,.014,ash,n=20,h=6)
            cyl((0,h+.004,0),.021,.012,bark,n=16)
            for r0 in (.058,.069,.077):
                torus((0,h+.0008,0),r0,.0013,tint(tone,.71),'Linen',28,4)
            with seeded(436+i),at(y=7*i-18):
                box((.002,h*.72,-.081),(.042,.064,.002),iv)
                for row in range(3):box((0,h*.72+.012-row*.01,-.0824),(.027-row*.003,.004,.001),tone)
    slide((.129,1.382,.236),(1.902,1.382,.236),.018,oak,'Wood',16)
    for j in range(4):
        curtain(.37+.431*j,1.37,.236,.407,.559,('325273','527397','539293','843931')[j],j,True)
    for k in range(2):
        with at((-1.29-.377*k,0,.01)):
            lathe(O,[(.109,0),(.119,.008),(.124,.022),(.145,.041),(.16,.066),(.17,.099),(.175,.149),(.175,.192),(.169,.233),(.155,.262),(.139,.289),(.109,.317),(.092,.328),(.089,.34),(.104,.35),(.106,.365),(.083,.368)],('305165','965032')[k],'Glaze',40)
            lathe(O,[(.106,.365),(.115,.37),(.115,.38),(.109,.386),(.037,.388),(0,.388)],oak,'Wood',36)
            cyl((0,.401,0),.034,.032,ash,n=20)
            for y in (.124,.176):torus((0,y,0),.174,.003,rice,n=40,h=6)
            for j in range(12):
                with at(y=30*j):
                    cord([(.175,.15,.03),(.176,.164,0),(.175,.15,-.03),(.176,.136,0),(.175,.15,.03)],.0023,sand,n=5)
    with at((-1.384,.976,.312)):trim(O,.291,.796,.043,'m_dye',nut,gap=.014)
def helm():
    # Brass binnacle, movable six-spoke helm and a mechanical miniature sailboat.
    for dx in (-.356,.356):
        board((dx,.304,.146),(.086,.612,.091),nut)
    board((0,.314,.143),(.833,.19,.115),oak)
    slide((0,.424,.18),(0,.424,-.21),.055,brass)
    action('Helm',(0,.424,-.239),(.813,.817,.158),2,'转舵 · 调整模型帆船 / Steer')
    with moving('Craft Helm',(0,.424,-.221)),at((0,.424,-.221),x=-90):
        torus(O,.315,.031,nut,'Wood',48,10)
        for h in (-.023,.023):torus((0,h,0),.316,.009,brass,'Glaze',48,6)
        for j in range(8):
            with at(y=j*45):
                slide((.052,0,0),(.382,0,0),.018,oak,'Wood',14)
                with at(z=-90):
                    lathe(O,[(.021,.313),(.028,.333),(.021,.347),(.027,.385),(.026,.415),(.016,.433),(0,.437)],'8d492d','Wood',16)
                    cyl((0,.332,0),.031,.011,brass,'Glaze',16)
        cyl(O,.094,.082,brass,'Glaze',32)
        cyl((0,.047,0),.08,.017,enamel,'Glaze',32)
        cyl((0,.073,0),.037,.049,'d69e51','Glaze',8)
        for i in range(8):
            with at(y=i*45):
                cyl((.064,.059,0),.0067,.009,sand,'Glaze',8)
                cyl((.312,.033,0),.006,.006,gold,'Glaze',8)
        for u in (.045,.075):torus((0,.056,0),u,.002,gold,'Glaze',36,5)
    with at((1.159,0,0)):
        cyl((0,.04,0),.266,.078,nut,'Wood',40)
        cyl((0,.087,0),.24,.019,brass,'Glaze',40)
        cyl((0,.12,0),.123,.057,navy,n=30)
        with moving('Craft Model boat',(0,.151,0)),at((0,.151,0)):schooner(.68)
    for k in range(3):
        with at((-1.453+.28*k,0,0)):
            storm_lamp(k)
    with at((-.998,1.109,.266)):trim(O,1.217,.47,.064,'m_port',ink,gap=.027)
def storm_lamp(k):
    c=[plum,enamel,alloy][k]
    lathe(O,[(.092,0),(.109,.004),(.113,.009),(.112,.019),(.106,.046),(.099,.061),(.077,.075),(.086,.088),(.07,.1)],c,'Glaze',32)
    lathe(O,[(.064,.092),(.078,.104),(.086,.119),(.088,.141),(.085,.172),(.067,.237),(.054,.286)],'ffdf9c','Glow',28)
    lathe(O,[(.102,.257),(.093,.277),(.049,.29),(.044,.328),(.06,.336),(.057,.35),(0,.358)],c,'Glaze',30)
    for x in [-1,1]:
        cord([(x*u,y,0) for u,y in [(.071,.049),(.115,.089),(.124,.219),(.108,.284),(.057,.303)]],.011,c,'Glaze',10)
        cord([(x*.063,.092,.051),(x*.014,.18,.077),(-x*.061,.258,.044)],.004,brass,n=6)
    cord([(.116*cos(a),.242+.239*sin(a),0) for a in np.linspace(0,pi,24)],.005,brass,n=7)
    with seeded(652+k):
        for y,rad in ((.016,.112),(.082,.083),(.26,.1),(.334,.057)):
            torus((0,y,0),rad,.0033,brass,'Glaze',28,6)
        for j in range(12):
            with at(y=j*30):
                box((0,.308,-.046),(.011,.019,.004),ink,bevel=.0015)
        with at((0,.046,-.103),x=-68):
            cyl(O,.019,.021,brass,'Glaze',18)
            cyl((0,.013,0),.013,.006,bark,n=14)
        for side in (-1,1):boss((side*.118,.24,-.009),.01)
def schooner(s):
    with at(mat=np.eye(3)*s):
        for radius,h,tone in ((.525,.095,'712f2a'),(.59,.164,iv),(.604,.201,navy)):
            lathe(O,[(radius*.74,h-.089),(radius,h-.021),(radius,h),(0,h)],tone,'Glaze',36,ell=.295)
        # Waterline, varnished deck, rubbing strake and paired portholes.
        disk((0,.202,0),.565,ash,'Wood',48,ell=.283)
        for y,a,b,tone in ((.201,.6,.177,brass),(.17,.593,.175,iv),(.144,.562,.167,navy)):
            cord([(a*cos(t),y,b*sin(t)) for t in np.linspace(0,tau,53)],.006,tone,'Glaze',6)
        with seeded(231):
            for side in (-1,1):
                for i in range(-2,3):
                    ang=pi/2+i*.254
                    with at((.546*cos(ang),.129,side*.162*sin(ang)),y=side*(ang*180/pi-90)+(180 if side>0 else 0),x=-65):
                        cyl(O,.022,.012,brass,'Glaze',16)
                        cyl((0,.008,0),.015,.008,navy,'Glaze',16)
                for theta in np.linspace(.31,pi-.31,9):
                    x=.53*cos(theta);z=side*.151*sin(theta)
                    slide((x,.201,z),(x,.251,z),.004,brass,'Paint',6)
                cord([(.53*cos(t),.251,side*.151*sin(t)) for t in np.linspace(.31,pi-.31,26)],.0038,iv,n=5)
            for x in (-.216,.167):
                box((x,.221,0),(.195,.038,.123),nut,'Wood',bevel=.009)
                for i in range(5):board((x+(i-2)*.034,.243,0),(.028,.009,.11),oak)
        slide((0,.202,0),(0,1.012,0),.015,oak,'Wood',12)
        slide((-.48,.276,0),(.474,.276,0),.012,brass)
        for k in [-1,1]:
            a=.43*k
            wind=(iv,'d58b42')[k>0]
            def cloth_point(u,v):
                return V(.022*k+a*u*v,.951-.674*u,-.082*u*sin(v*pi)*(.64+.36*sin(u*pi)))
            for j in range(12):
                pts=[];ns=[];tr=[]
                for u in (.042+.958*j/12,.042+.958*(j+1)/12):
                    for v in np.linspace(0,1,9):
                        pts.append(cloth_point(u,v))
                        ns.append(norm(cross(cloth_point(u+.001,v)-cloth_point(u-.001,v),cloth_point(u,v+.001)-cloth_point(u,v-.001)))*k)
                for b in range(8):tr.extend([(b,b+9,b+1),(b+1,b+9,b+10)])
                for direction in (-1,1):
                    mesh(pts,tr if k*direction==1 else [t[::-1] for t in tr],navy if j in (9,10) else wind,'Paint',n=np.array(ns)*direction)
            for u in (.55,.747,.995):cord([cloth_point(u,v) for v in np.linspace(0,1,13)],.0028,rice,n=5)
            for v in (0,1):slide(cloth_point(.042,v),cloth_point(1,v),.004,sand,'Paint',6)
            slide((0,.975,0),(.55*k,.206,0),.0031,brass,'Paint',6)
            slide((0,.752,0),(.028,.249,.145*k),.0026,sand,'Paint',6)
        orb((0,1.016,0),(.036,.038,.036),gold,'Glaze',14,7)
        mesh([(0,1.017,0),(.176,.984,0),(0,.943,0)],[(0,1,2),(0,2,1)],ver,'Paint',n=-Z)


def garden():
    # The circular frame stays entirely open. Kumiko and two botanical panels
    # break up the flat paper on either side without blocking the beacon.
    from suzumi import leaf
    with at((0,1.522,-1.06),x=-90):
        for h,rad,col in ((-.044,.881,brass),(-.022,.936,nut),(-.038,.834,ash)):
            torus((0,h,0),rad,.009,col,'Wood',96,6)
        for k in range(8):
            with at(y=k*45):
                cyl((.93,-.023,0),.019,.017,brass,'Glaze',n=8)
    for j in (-1,1):
        # Fixed, recessed muntins on the paper side screens.
        x=1.888*j
        for xx in range(-3,4):board((x+xx*.146,1.396,-.894),(.014,1.486,.022),nut)
        for yy in range(6):
            board((x,.661+yy*.296,-.896),(1.165,.016,.021),nut)
        for yy in [.631,2.157]:board((x,yy,-.88),(1.234,.063,.063),oak)
        for xx in (-.589,.589):board((x+xx,1.395,-.872),(.046,1.528,.073),nut)
        for k in range(4):
            for l in range(2):
                mid=V((1.52+k*.248)*j,2.37,-.869)
                a=mid+X*.124*(-1 if l else 1)
                beam(a,mid+Y*.113,.012,ash,'Wood')
                beam(a,mid-Y*.113,.012,ash,'Wood')
        for y in (.748,2.411):
            for z in (-1.018,.984):
                box((2.65*j,y,z),(.149,.065,.164),ink)
                boss((2.65*j,y,z+.083),.014,gold)
        # Low, inlaid platform under the two existing lanterns.
        with at((j*2.028,.379,.746)):
            arch((0,.012,0),(.483,.024,.452),.04,nut,'Wood')
            cyl((0,.027,0),.165,.01,bark,n=32)
        # A slim ikebana shelf.
        with at((j*1.88,.39,-.638)):
            panel((0,.05,0),.645,.097,.334,nut)
            lathe((0,.096,0),[(.074,0),(.103,.024),(.123,.101),(.128,.152),(.117,.188),(.044,.226),(.036,.294),(.043,.307),(.034,.307)],'476b73','Glaze',30)
            torus((0,.581-.303,0),.119,.003,iv,'Glaze',28,5)
            for k in range(5):
                top=V((k-2)*.113,.662+.13*sin(k*1.927),.034*sin(k))
                branch=[V((k-2)*.012,.394,0),top*.48+Y*.18,top]
                cord(branch,.0045,'576143',n=6)
                for y in (.38,.68):leaf(branch[1]*(1-y)+top*y,.128,.028,k*173+y*43,36)
                for i in range(6):
                    with at(top,i*60):
                        with at((.024,.009,0),z=17):
                            orb(O,(.051,.02,.037),iv if k%2 else 'e9a298','Paint',8,4)
                orb(top+Y*.013,(.027,.021,.027),gold,n=9,m=5)
    for j in range(11):
        with at(((j-5)*.45,2.459,.962)):
            board(O,(.039,.202,.043),nut)
            for i in [-1,1]:beam((i*.219,.074,0),(0,-.081,0),.019,ash,'Wood')
    board((0,2.354,.964),(5.288,.055,.077),oak)
    # Rounded iron kyusu and a bamboo-handled sweet on a red lacquer plate.
    with at((-.25,.623,.851),y=24):
        cyl((0,.006,0),.13,.012,nut,'Wood',32)
        lathe((0,.012,0),[(.059,0),(.08,.012),(.096,.046),(.096,.086),(.082,.116),(.058,.126),(.053,.126)],'2e4649','Glaze',32)
        for y in (.06,.073,.086):torus((0,y,0),.0968,.0016,'86775e','Glaze',32,5)
        lathe(O,[(.066,.139),(.061,.146),(.035,.154),(.014,.155),(.014,.166),(.008,.171),(0,.171)],'4c625c','Glaze',28)
        cord([(0,.11,.092*cos(t)) + Y*(.134*sin(t)) for t in np.linspace(0,pi,19)],.0075,bark,n=8)
        cord([(.067,.061,0),(.103,.077,0),(.123,.112,0),(.143,.131,0)],.017,'364849','Glaze',14)
    with at((.277,.623,.851),y=-13):
        lathe(O,[(0,0),(.083,0),(.131,.021),(.132,.026),(.125,.027),(.08,.008),(0,.008)],plum,'Glaze',36)
        torus((0,.026,0),.129,.002,gold,'Glaze',36,6)
        solid((0,.005,0),(.168,.01,.168),'Sweet dish')
        with batch('Hold Hanami dango'):
            register('Hanami dango',(0,.056,0),(.268,.078,.071),'拿起花见团子 · Dango')
            slide((-.148,.057,0),(.125,.057,0),.0038,ash,'Wood',10)
            with at((-.119,.057,0),z=90):cyl(O,.008,.059,bark,'Wood',14)
        for k,col in enumerate(('7eaa72','eee7ca','ffded0','e99593')):
            x=-.062+.053*k
            with moving('Float Dango '+str(k+1),(x,.057,0)):
                orb((x,.057,0),(.056,.059,.058),col,'Cream',22,13,exp=.86)
                for j in range(4):
                    orb((x+.012*sin(4.2*j),.084,.012*cos(3.5*j)),(.004,.002,.006),iv,n=7,m=4)
    # Both seats retain their original entry and exit points.
    for side in (-1,1):
        for k in [-1,1]:
            xx=side*.998+k*.274
            cord([(xx,.446,1.134),(xx+k*.063,.429,1.15),(xx+k*.1,.399,1.154)],.006,'e7c985','Linen',7)
        for j in range(6):
            board((side*(.416+j*.391),.238,1.245),(.022,.099,.019),brass)
def bell(p,tag,scale=1):
    with at(p):
        action(tag,(0,-.152,-.011),(.382,.531,.37),4,'敲响铜铃 · Ring bell')
        with moving('Craft '+tag,O),at(mat=np.eye(3)*scale):
            lathe(O,[(.165,-.213),(.162,-.202),(.134,-.184),(.116,-.149),(.093,-.055),(.068,-.024),(.031,-.016),(.02,0),(.015,.012)],'b7844c','Glaze',30)
            for y,rad in [(-.21,.164),(-.177,.133),(-.077,.103)]:
                torus((0,y,0),rad,.005,'ecc17a','Glaze',32,5)
            cyl((0,-.205,0),.148,.006,'58462d',n=28)
            orb((0,-.226,0),(.061,.067,.061),brass,'Glaze',14,8)
            laid_line([(0,-.24,0),(.006,-.276,.002),(.002,-.331,-.004),(.016,-.386,0)],.011,sand,n=9)
            orb((.015,-.385,0),(.043,.044,.042),nut,n=10,m=6)
            with at(x=90):torus((0,0,0),.032,.008,brass,'Glaze',20,6)
def pier():
    # Timber soffit, braced beam ends, cast shoes, rain gutter, and a ship's bell.
    for i in range(17):
        board((-1.91+i*.252,2.574,-5.101),(.247,.035,1.76),shade('a57550',.12),skip='u')
    for x in [-1.923,-.897,.112,1.123,2.147]:
        box((x,2.524,-5.104),(.087,.083,1.795),enamel)
        box((x,2.476,-5.104),(.109,.016,1.805),seafoam)
    for x,side in [(-1.923,1),(2.147,-1)]:
        box((x,.171,-4.426),(.162,.338,.162),alloy)
        for y in [.024,.32,1.114,2.405]:
            box((x,y,-4.426),(.176,.048,.176),brass if y>.1 else navy)
        beam((x,1.832,-4.426),(x+side*.567,2.517,-4.426),.076,enamel,'Paint')
        for dy in [.075,.24,1.923,2.249]:
            for dir0 in [-1,1]:
                slide((x,dy,-4.426),(x,dy,-4.426+dir0*(.097 if dy<.4 else .068)),.017,brass,n=6)
        slide((x,2.614,-6.059),(x,2.614,-4.148),.033,seafoam)
    slide((-2.083,2.548,-6.033),(2.304,2.548,-6.033),.042,alloy)
    for x in [-1.96,-1.15,1.37,2.19]:
        box((x,2.572,-6.019),(.048,.129,.124),brass)
    for i in range(4):
        x=(-.883+.593*i)
        for y in [2.25,2.627]:
            slide((x,y,-4.11),(x,y,-4.039),.013,'dbac60',n=8)
    # Keep bell reachable from the top landing, clear of the stairs and seats.
    board((-1.536,1.848,-4.561),(.844,.063,.097),nut)
    beam((-1.918,1.438,-4.565),(-1.559,1.841,-4.562),.044,brass,'Paint')
    slide((-1.231,1.836,-4.56),(-1.231,1.772,-4.56),.015,brass)
    bell((-1.231,1.767,-4.56),'Pier bell')
    for x in (-1.954,2.18):
        for z in (-4.786,-6.302,-7.225):
            arch((x,.012,z),(.176,.023,.182),.025,alloy)
            for side in [-1,1]:
                cyl((x+side*.061,.029,z),.013,.017,brass,n=8)
        for i in range(8):
            slide(((2.335 if x>0 else -2.096),1.036,-7.179+.349*i),((2.335 if x>0 else -2.096),1.036,-7.115+.349*i),.037,brass,n=14)
    # Two continuous grip strips on the stair rails.
    for side in [-1,1]:
        x=side*.899
        for j in [1,2,3,4]:
            h=1.012-2.24+2.24*j*.25;z=-4.116*j*.25
            for k in (-1,1):
                slide((x,h-.048*k,z+.088*k),(x,h-.057*k,z+.105*k),.042,brass)
        for y in [3.658,4.25]:
            with at((-1.794,y,-4.613)):torus(O,.053,.009,brass,n=20,h=6)
    with at((-1.794,4.848,-4.613)):
        for j in range(6):
            with at(y=j*60):
                slide((.086,-.097,0),(.086,.096,0),.007,enamel,n=7)
        cyl((0,-.102,0),.111,.037,enamel,n=22)
        for k in range(3):torus((0,.047*(k-1),0),.091,.0035,iv,n=24,h=5)


def finish():
    with seeded(667):
        with batch('22 Shione garden'),at((-13.434,0,-9.911),180):
            garden()
        with batch('40 Shiomi pier'),at((-14.323,2.24,-22.685)):
            pier()
        with batch('41 Co-op window'):
            # Rope net and float rack above the fish trays.
            with at((-6.66,1.652,-19.41)):
                board((0,.517,0),(1.194,.066,.096),nut,bevel=.007)
                def knot(j,i):
                    u=(j-7)/7;t=i/10
                    return V(.541*u*(1-.075*t),.488-t*(.836-.132*u*u),-.046-.031*t-.054*sin(pi*t)*(1-u*u))
                for i in (0,10):cord([knot(j,i) for j in range(15)],.008,ash,n=7)
                for j in (0,14):cord([knot(j,i) for i in range(11)],.008,ash,n=7)
                for slope in (1,-1):
                    for intercept in range(-10,25,2):
                        pts=[knot(intercept+slope*i,i) for i in range(11) if 0<=intercept+slope*i<=14]
                        if len(pts)>1:cord(pts,.0036,sand if slope>0 else 'd3ae7e',n=5)
                for i in range(1,10):
                    for j in range(i%2,15,2):
                        orb(knot(j,i),(.014,.016,.013),'b28755',n=5,m=3)
                for j in range(5):
                    x=(j-2)*.253
                    with at((x,.366+.022*cos(j*pi),-.102),z=8*sin(1.51*j)):
                        slide((0,.112,.055),(0,-.089,.017),.005,nut,'Paint',6)
                        orb(O,(.081,.142,.081),ver if j%2 else gold,'Glaze',20,10)
                        cyl(O,.041,.025,iv,n=20,cap=False)
                        for y in (-.068,.068):cyl((0,y,0),.013,.012,brass,n=12)
            for k in [-1,1]:
                for j in range(7):
                    board((-4.05+1.59*k,1.26+.141*j,-19.596),(.064,.021,.031),brass)
        with batch('04 Sleeping alcove'):
            for j in range(5):
                with at((-6.855+.543*j,.36,-5.288),180):
                    board(O,(.512,.333,.019),'875433')
                    board((0,0,-.013),(.46,.279,.014),'a36b4a')
                    arch((0,0,-.026),(.131,.053,.016),.018,'54362b',axis='z')
                    for k in [-1,1]:boss((k*.045,0,-.038),.009)
                    cord([(.046*cos(a),-.032*sin(a),-.044) for a in np.linspace(0,pi,14)],.005,brass,'Glaze',7)
            with at((-5.374,.602,-5.432)):
                arch((0,.015,0),(.577,.03,.204),.022,nut,'Wood')
                for j in range(5):
                    with at(((j-2)*.094,.032,0)):
                        h=.123+.079*(j%3)
                        tone=(enamel,plum,navy,iv,'76918a')[j]
                        lathe(O,[(0,0),(.031,0),(.036,.003),(.039,.009),(.039,h*.57),(.038,h*.62),(.034,h*.68),(.023,h*.77),(.018,h*.83),(.017,h-.011),(.02,h-.009),(.02,h)],tone,'Glaze',40)
                        for y,r0 in ((.008,.038),(h-.006,.02),(h+.011,.021)):
                            torus((0,y,0),r0,.0017,gold,'Glaze',32,5)
                        lathe(O,[(.021,h),(.022,h+.002),(.022,h+.014),(.019,h+.017),(0,h+.017)],brass,'Glaze',36)
                        disk((0,h+.0174,0),.015,tone,'Glaze',32)
                        for k in range(24):
                            with at(y=k*15):pipe((.022,h+.002,0),(.022,h+.01,0),.00068,sand,'Glaze',5)
                        key='s_aroma'+str(j)
                        uv=label_uv(key);pts=[];ns=[];tex=[];tri=[]
                        tall=min(.057,h*.43);arc=tall*170/110/.040
                        for k in range(25):
                            t=k/24;a=(t-.5)*arc
                            outward=V(-sin(a),0,cos(a))
                            for side in (0,1):
                                pts.append(.040*outward+Y*(h*.337+(side-.5)*tall))
                                ns.append(outward);tex.append((uv[0][0]*(1-t)+uv[2][0]*t,uv[side][1]))
                            if k:
                                b=k*2;tri.extend([(b-2,b-1,b),(b,b-1,b+1)])
                        mesh(pts,tri,white,'SeaGlass',tex,ns)
            for x in [-6.77,-5.399]:
                for dy in [-.037,.037]:
                    cord([(x+.634*np.sign(cos(t))*abs(cos(t))**.33,.132+dy,-3.918+1.36*np.sign(sin(t))*abs(sin(t))**.33) for t in np.linspace(0,tau,91)],.004,'c7aa89','Linen',6)


