"""Fittings in the existing local coordinate systems of the island props."""
from props import *
from suzumi import seeded

def collection_box():
    with seeded(811):
        # Cast foot and anchor nuts, a rolled metal lip over the posting slot.
        lathe(O,[(.282,.015),(.298,.025),(.298,.055),(.294,.067),(.291,.076)],'49494a',sides=44)
        lathe(O,[(.225,.177),(.194,.185),(.169,.214),(.158,.24),(.147,.245),(.142,.251)],iron,sides=40)
        for j in range(6):
            with at(y=60*j):
                cyl((.266,.165,0),.014,.014,'70695c','Glaze',6)
                cyl((.266,.173,0),.008,.006,iron,n=10)
        for y,rad in ((.267,.142),(.432,.144),(.478,.241),(1.415,.258)):
            torus((0,y,0),rad,.005,brick,'Glaze',48,6)
        arch((0,1.276,-.28),(.341,.022,.069),.016,red,'Glaze')
        for s in (-1,1):
            for y in (.601,.791,1.258):
                pt=(s*(.147 if y>1 else .117),y,-.303 if y>1 else -.255)
                with at(pt,x=-90):
                    cyl(O,.007,.005,brass,'Glaze',12)
                    box((0,.003,0),(.009,.0014,.0015),bark)
        # Back service hatch conforms to the cylinder, including the two
        # hinges and the key escutcheon. No changes to the Udon slot.
        for rad,y0,y1,half,tone in ((.217,.608,1.305,.729,brick),(.221,.622,1.29,.672,'cb3725')):
            pts=[];ns=[];tri=[]
            for i,t in enumerate(np.linspace(-half,half,25)):
                a=V(sin(t),0,cos(t))
                pts.extend([rad*a+Y*y0,rad*a+Y*y1]);ns.extend([a,a])
                if i:
                    j=2*i;tri.extend(((j-2,j,j-1),(j,j+1,j-1)))
            mesh(pts,tri,tone,'Glaze',n=ns)
        with at(y=-40):
            for y in (.744,1.19):
                box((0,y,.218),(.082,.055,.011),red,bevel=.004)
                cyl((0,y,.229),.012,.08,brick,'Glaze',16)
                for h in (-.032,.032):cyl((0,y+h,.229),.013,.01,brass,'Glaze',16)
        with at(y=25):
            with at((0,.956,.222),x=90):
                cyl(O,.037,.018,brick,n=24)
                cyl((0,.013,0),.026,.014,brass,'Glaze',24)
                box((0,.021,0),(.005,.003,.031),ink)

def signal_cowl():
    # Local +Y faces the road. Roll the upper half of the visor forward
    # over the lens, with a shorter return on either side.
    with seeded(82):
        for d,r0,tone in ((.072,.189,'4c4540'),(.097,.16,'28252b'),(.105,.146,'773c32')):
            torus((0,d,0),r0,.008,tone,n=40,h=6)
        arc=np.linspace(-.16,pi+.16,31)
        rim=[]
        for side,r0 in ((1,.183),(-1,.176)):
            pts=[];ns=[];tri=[]
            for i,a in enumerate(arc):
                v=V(cos(a),0,sin(a))
                end=v*r0+Y*(.142+.104*sin(a))
                pts.extend([v*r0+Y*.065,end]);ns.extend([v*side,v*side])
                if side==1:rim.append(end)
                if i:
                    j=2*i;tri.extend(((j-2,j-1,j),(j,j-1,j+1)))
            mesh(pts,tri if side==1 else [q[::-1] for q in tri],ink if side==1 else '201d24',n=ns)
        cord(rim,.007,'48474a',n=7)
        for i in range(6):
            with at(y=60*i+30):cyl((.191,.079,0),.008,.014,iron,n=8)
        for r0 in (.043,.089,.12):
            h=.101+.034*sqrt(1-(r0/.1385)**2)
            torus((0,h,0),r0,.0018,'cf3926',n=36,h=5)

def crossing_foot():
    with seeded(175):
        lathe(O,[(.189,.199),(.193,.215),(.19,.233),(.149,.254),(.135,.259),(.119,.288),(.097,.294),(.08,.33),(.072,.33)],iron,sides=36)
        for i in range(4):
            with at(y=i*90+45):cyl((.157,.251,0),.016,.027,'837b6c',n=6)
        for y in (.33,1.443,1.676,2.064,2.205,2.712,2.918,3.207):
            cyl((0,y,0),.079,.025,'45434a',n=28)
        box((0,.855,.104),(.169,.33,.111),iron,bevel=.01)
        box((0,.855,.165),(.155,.311,.017),'847f77',bevel=.004)
        for i in range(5):box((0,.772+.018*i,.175),(.101,.007,.006),ink)
        for s in (-1,1):
            cord([(s*.245,2.13,-.108),(s*.25,2.057,-.094),(s*.21,2.006,-.053),
                  (s*.13,1.98,.007),(s*.054,2.029,.032)],.012,char,n=8)

def ladle():
    with seeded(903):
        # Hand-planed staves and a mortise at the thin end of the handle.
        for j in range(16):
            with at(y=j*22.5):
                pipe((.071,.006,0),(.075,.089,0),.00095,'80522d','Wood',5)
        torus((0,.09,0),.0725,.0029,'e4bb7b','Wood',40,6)
        for i in range(3):
            with at((.09+i*.008,.039-i*.0006,0),z=-94):
                torus(O,.012,.0018,nut,'Wood',16,5)
        with at((.515,.0065,0),z=-94):cyl(O,.014,.015,nut,'Wood',18)
        for z in (-.006,.006):
            cord([(.52,.007,z),(.553,.006,z*1.4),(.569,-.012,z),(.564,-.027,0)],.002,'785333','Wood',6)

def stamp_details(x):
    with seeded(123):
        for i in (-1,1):
            with at((x+i*.051,1.042,-.056)):
                pts=[(.007*cos(t),.039*t/(8*pi),.007*sin(t)) for t in np.linspace(0,8*pi,41)]
                cord(pts,.0016,'6e6256',n=5)
        for y,r0 in ((1.006,.065),(1.024,.059),(1.035,.057)):
            torus((x,y,-.056),r0,.0021,'dfaa5d',n=28,h=5)
