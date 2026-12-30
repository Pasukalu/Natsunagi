"""Driver's side of the static heritage railcar, working parallel windscreen wipers."""
from amenities import *
aluminium='b9bbae'
bronze='aa8054'

def screw(x,y,z):
    with at((x,y,z),x=-90):
        cyl(O,.0054,.003,aluminium,'Glaze',9)
        with at(y=r(-50,56)):box((0,.0018,0),(.007,.0007,.0014),ink)

def dial(p,which):
    with at(p):
        with at(x=-90):
            lathe(O,[(.096,-.008),(.097,.001),(.094,.016),(.089,.021),(.082,.021),(.081,.012)],nav,'Glaze',50)
            for h,rd,c in [(.013,.093,aluminium),(.022,.086,gold),(.012,.081,iron)]:torus((0,h,0),rd,.0017,c,'Glaze',48,5)
        uv=label_uv('s_meter'+str(which),0)
        circle=[];printuv=[]
        for i in range(48):
            a=i*tau/48
            circle.append((cos(a)*.082,sin(a)*.082,-.012))
            printuv.append((uv[0][0]+(.5+.5*cos(a))*(uv[2][0]-uv[0][0]),uv[0][1]+(.5+.5*sin(a))*(uv[2][1]-uv[0][1])))
        mesh(circle,[(0,i+1,i) for i in range(1,47)],white,'SeaGlass',printuv,-Z)
        for i,ang in enumerate([137] if not which else [216,314]):
            with at((0,0,-.015-i*.002),z=-ang):
                mesh([(-.018,-.0027,0),(-.018,.0027,0),(.069,.0005,0),(.069,-.0005,0)],QUAD,ink if i==0 else red)
                orb((-.014,0,0),(.008,.008,.003),ink if i==0 else red,'Glaze',12,4)
        pipe((0,0,-.013),(0,0,-.021),.0077,bronze,'Glaze',16,cap=True)
        pipe((0,0,-.021),(0,0,-.022),.004,ink,'Glaze',12,cap=True)
        for dx in [-.083,.083]:
            for dy in [-.083,.083]:screw(dx,dy,-.0018)

def console():
    with batch('Cab fittings'):
        # Sloped cluster, brass bezel, split brake pressure and standstill speed.
        board((0,.949,5.731),(2.38,.069,.023),nut)
        for x in [-1.098,-.367,.367,1.098]:
            arch((x,.662,5.816),(.683,.478,.031),.041,oak,'Wood',axis='z')
            arch((x,.661,5.792),(.593,.378,.026),.033,nut,'Wood',axis='z')
            box((x,.821,5.769),(.148,.017,.031),gold)
        with at((-.425,1.16,6.105),x=29):
            arch((0,0,.044),(.618,.312,.157),.045,'394052','Glaze',axis='z',n=7)
            arch((0,0,-.039),(.591,.286,.028),.034,ink,'Glaze',axis='z',n=6)
            arch((0,0,-.055),(.568,.263,.009),.029,'78705d','Glaze',axis='z')
            dial((-.143,.014,-.062),0)
            dial((.143,.014,-.062),1)
            for x in [-.143,.143]:
                box((x,-.101,-.062),(.122,.022,.009),bronze)
                for j in range(4):box((x-.038+j*.024,-.101,-.067),(.014,.004,.001),bark)
        for x in [-.689,-.165]:box((x,1.097,6.185),(.061,.172,.218),pine)
        for x,yaw0,side in [(-.88,17,1),(.097,-32,-1)]:
            with at((x,1.014,5.887),y=yaw0):
                arch((0,.014,0),(.227,.029,.235),.037,pine,'Glaze',n=6)
                lathe(O,[(.096,.024),(.096,.046),(.091,.052),(.087,.108),(.099,.116),(.1,.126),(.095,.131),(0,.131)],iron,'Glaze',32)
                for yy,rd in [(.038,.097),(.114,.098),(.132,.089)]:torus((0,yy,0),rd,.0027,gold,'Glaze',32,6)
                cyl((0,.133,0),.078,.004,ink,'Glaze',32)
                for j in range(11):
                    with at(y=j*21-31):box((.066,.136,0),(.014 if j%2==0 else .008,.0012,.003),iv if j<9 else red)
                cyl((0,.148,0),.03,.028,brass,'Glaze',22)
                cyl((0,.172,0),.021,.028,aluminium,'Glaze',22)
                pipe((0,.175,0),(.132*side,.201,-.021),.012,aluminium,'Glaze',20,cap=True)
                with at((.132*side,.194,-.021),x=15):
                    lathe(O,[(.017,-.012),(.023,.002),(.018,.019),(.021,.073),(.024,.089),(.023,.106),(.019,.113),(0,.115)],nut if side>0 else '562d22','Wood',40)
                    for yy in [.004,.105]:torus((0,yy,0),.023,.0024,brass,'Glaze',32,7)
        # An enamel annunciator panel and a separate four-position switch.
        with at((.471,1.086,6.117),x=47):
            arch((0,0,.036),(.425,.201,.112),.024,iron,'Glaze',axis='z')
            arch((0,0,-.024),(.413,.189,.015),.02,nav,'Glaze',axis='z')
            sign((0,-.038,-.033),.371,.074,'s_panel')
            for j in range(4):
                x=(j-1.5)*.093
                with at((x,.031,-.041),x=-90):
                    cyl(O,.033,.021,brass,'Glaze',18)
                    cyl((0,.013,0),.028,.006,ink,n=18)
                    orb((0,.016,0),(.045,.024,.045),['ffa750','9bc680','fa5240','7eafc6'][j],'Glow' if j in (0,2) else 'Glaze',16,7)
            for x in [-.187,.187]:
                for dy in [-.081,.081]:screw(x,dy,-.033)
        with at((.514,1.044,5.87)):
            arch(O,(.383,.057,.176),.024,'33323a','Glaze')
            for j in range(4):
                x=(j-1.5)*.092
                cyl((x,.034,0),.028,.014,aluminium,'Glaze',18)
                if j==3:
                    cyl((x,.058,0),.024,.043,red,'Glaze',18)
                    box((x,.08,0),(.004,.002,.031),iv)
                else:
                    with at((x,.041,0),x=27 if j==1 else -24):
                        cyl((0,.023,0),.006,.044,aluminium,'Glaze',10)
                        cyl((0,.049,0),.009,.025,iv,'Glaze',10)
        with at((.941,1.144,6.019),y=-12,x=49):
            arch(O,(.269,.341,.029),.014,nut,'Wood',axis='z')
            sign((0,0,-.016),.227,.308,'s_duty')
            arch((0,.155,-.024),(.112,.032,.019),.006,aluminium,'Glaze',axis='z')
        button('Wiper switch',(.646,1.117,5.881),(.133,.139,.171),0,'wipers','雨刷 · Wipers')
        # Rubber seals terminate inside the windscreen, below the view line.
        for x in (-.789,0,.789):
            for j in [-1,1]:
                box((x+j*.303,1.676,6.337),(.017,1.042,.022),nav)
                for yy in (1.214,1.964,2.151):screw(x+j*.319,yy,6.308)

def wipers():
    for side,x in enumerate((8.247,9.827)):
        base=V(x,1.136,3.692)
        knuckle=base+V(.213,.443,.002)
        pipe(base-Z*.093,base+Z*.007,.034,iron,'Glaze',14,cap=True)
        pipe(base+Z*.006,base+Z*.018,.021,aluminium,'Glaze',8,cap=True)
        with pivot('Wiper arm '+str(side),base):
            beam(base,base+V(.092,.192,0),.024,ink,'Paint',.013)
            beam(base+V(.09,.187,0),knuckle,.014,iron,'Glaze',.01)
            beam(base+V(-.018,.011,-.003),knuckle+V(-.017,.009,0),.006,nav,'Paint')
        with pivot('Wiper blade '+str(side),knuckle):
            box(knuckle-Z*.017,(.011,.455,.014),nav)
            box(knuckle-Z*.01,(.017,.24,.008),iron)
            for dy in [-.109,.109]:
                box(knuckle+Y*dy-Z*.008,(.022,.013,.018),nav)
                beam(knuckle,knuckle+Y*dy-Z*.011,.008,ink,'Paint')
            orb(knuckle,(.032,.032,.026),ink,n=12,m=5)
