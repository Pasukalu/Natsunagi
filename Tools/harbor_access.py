"""Joined tide stair, guarded landing and boarding bridge. Coordinates in metres."""
from props import *
MINT='4f8081'
STEEL='495e68'

def ramp(start,end,width,label):
    start=np.asarray(start); end=np.asarray(end)
    slope=end-start
    run=np.linalg.norm(slope[[0,2]])
    angle=degrees(atan2(-slope[1],run))
    with at((start+end)*.5,y=degrees(atan2(slope[0],slope[2]))):
        solid(-rot(x=angle)@Y*.092,(width,.184,np.linalg.norm(slope)+.046),label,pitch=angle)

def rail(a,b,label,c=MINT,height=.87,feet=3):
    a,b=np.asarray(a),np.asarray(b)
    d=b-a; length=np.linalg.norm(d[[0,2]])
    up=height*Y
    for i in range(feet):
        p=a+d*i/(feet-1)
        pipe(p-Y*.085,p+up,.026,c,n=12,cap=True)
        cyl(p+Y*.042,.049,.115,STEEL,n=14)
        cyl(p+Y*.097,.042,.019,brass,n=14)
        orb(p+up,(.073,.073,.073),c,n=10,m=6)
    for t in [.49,1.]:pipe(a+up*t,b+up*t,.035 if t==1 else .014,c if t==1 else 'b0bcb1',n=12,cap=True)
    angle=degrees(atan2(-d[1],length))
    with at((a+b)*.5+up*.47,y=degrees(atan2(d[0],d[2]))):
        solid(O,(.081,height+.18,np.linalg.norm(d)+.05),label,pitch=angle)

def flight(a,b,width,count,name):
    a=np.asarray(a);b=np.asarray(b)
    ramp(a,b,width,name)
    v=b-a; run=np.linalg.norm(v[[0,2]])/count
    drop=-v[1]/count
    with at(a, y=degrees(atan2(v[0],v[2]))):
        for j in range(count):
            top=-drop*(j+.5)
            with at((0,top,run*(j+.5))):
                # Underpin the tread right down to the sand. Two staggered granite
                # blocks, a worn rounded bullnose and a pair of traction grooves.
                box((0,(-1.95-top-.06)*.5,0),(width-.027,1.95+top-.06,run-.002),'a7ada7','Quay',skip='d')
                split=.092*(-1)**j
                for side in (-1,1):
                    w0=width*.5-side*split
                    x=split+side*w0*.5
                    arch((x,-.038,0),(w0-.004,.076,run-.004),.017,shade('d5d1bf',.058),'Concrete',n=3)
                    pipe((x-w0*.5+.014,-.019,run*.5-.007),(x+w0*.5-.014,-.019,run*.5-.007),.018,'c9c5af','Concrete',10,cap=True)
                for k in [0,1]:
                    box((0,.001,run*.5-.047-k*.025),(width-.16,.004,.009),'696c5b',skip='d')
                for side in (-1,1):
                    for k in (0,1):
                        cyl((side*(width*.5-.098),.002,run*.5-.081-k*.066),.017,.005,'bc9450','Glaze',n=12)

def stair():
    state=rnd.getstate()
    rnd.seed(9134)
    # The tide stair begins on the dry apron to the right of the light.
    # At -1.08 m the route turns seaward and enters the existing swimming cove.
    solid((2.36,-.155,-24.95),(3.47,.31,4.31),'Beacon pavement')
    solid((2.362,1.5,-25.106),(2.372,3.15,2.37),'Beacon base')
    for x in [.978,3.746]:solid((x,.19,-26.632),(.281,.447,.284),'Beacon bollard')
    flight((.645,0,-24.12),(-.508,-.778,-24.12),1.994,6,'Net steps upper')
    box((-.530,-.89,-22.989),(2.339,1.669,.286),'a9a393','Quay',skip='d')
    # Level the turn and allow a broad arc round both rail ends.
    box((-1.141,-1.25,-24.12),(1.27,.935,1.997),'abab98','Quay',skip='d')
    for x in [-1.458,-.824]:
        for k in range(3):
            arch((x,-.81,-23.455-.665*k),(.631,.069,.661),.013,shade('c5c9b6',.075),'Concrete')
    solid((-1.141,-.891,-24.12),(1.29,.226,2.006),'Net steps turn')
    flight((-1.141,-.778,-25.112),(-1.141,-1.677,-27.107),1.276,6,'Net steps lower')
    rail((.678,.003,-23.154),(-.511,-.778,-23.154),'Inner stair rail')
    rail((.678,.003,-25.077),(-.504,-.778,-25.077),'Outer stair rail')
    rail((-1.74,-.778,-23.155),(-1.74,-.778,-25.076),'Bow rail')
    rail((-.56,-.778,-23.155),(-1.698,-.778,-23.155),'Quay foot rail',feet=2)
    for x in [-1.74,-.54]:
        rail((x,-.778,-25.126),(x,-1.674,-27.071),'Shallows rail')
    # The capping along the light has a clear gap only above the steps.
    rail((.68,0,-22.689),(.68,0,-23.102),'Top return',feet=2)
    rail((.68,0,-25.132),(.68,0,-26.976),'Light west guard')
    rail((.722,0,-26.978),(4.021,0,-26.978),'Light end guard',feet=4)
    rail((4.049,0,-26.943),(4.049,0,-22.744),'Light east guard',feet=5)
    rail((-.278,0,-22.69),(.636,0,-22.69),'Quay return',feet=2)
    # East/west gap above the landing by the beacon is a gate, not a jump.
    for z in [-22.893,-23.21,-23.5]:
        for x in [1.013,1.774]:
            for k in (-1,1):cyl((x+.041*k,.026,z),.017,.009,brass,'Glaze',n=10)
    rnd.setstate(state)

def bridge():
    state=rnd.getstate()
    centre=-7.714
    start=-22.761; end=-24.436; fall=.538
    length=start-end
    a=V(centre,.022,start);b=V(centre,-fall,end)
    ramp(a,b,1.318,'Summer Maru gangway')
    angle=degrees(atan2(fall+.022,length))
    with at((a+b)*.5,180,x=angle):
        d=np.linalg.norm(a-b)
        for k in range(12):
            with at((0,0,(-.5+(k+.5)/12)*d)):
                board((0,-.037,0),(1.322,.074,d/12-.004),shade('ad8050',.107))
                for j in [-1,1]:cyl((j*.542,.003,0),.012,.006,brass,'Glaze',n=9)
        for j in [-1,1]:
            box((.641*j,-.025,0),(.059,.139,d+.022),STEEL)
            box((.64*j,.05,0),(.052,.013,d+.024),'e9b759')
        for j in (-1,1):
            box((0,.009,j*(d*.5-.066)),(1.216,.016,.109),STEEL)
            for k in range(9):box((.129*(k-4),.018,j*(d*.5-.066)),(.061,.004,.073),'dfb357',skip='d')
    for j in [-1,1]:
        rail(a+X*j*.642,b+X*j*.642,'Boarding rail',MINT)
    # Plates over the hatch covers offer a flat standing area, bounded by the
    # cabin, working crates, and the far gunwale. These parts move with the hull.
    with at((-6.72,-1.156,-25.139),-5):
        solid((-.978,.519,0),(2.358,.185,1.765),'Summer Maru deck')
        solid((-2.205,.943,0),(.131,.95,2.36),'Working crates')
        solid((.142,1.062,0),(.141,1.36,2.41),'Pilothouse sill')
        solid((-1.02,.987,-.882),(2.379,1.034,.092),'Far gunwale')
        for xx in [-1.998,-.002]:
            solid((xx,.926,.889),(.53,.861,.105),'Boarding return')
        for j in range(13):
            box((-1.01,.602,-.706+.118*j),(2.147,.019,.113),shade('ac845f',.11),'Trawler',skip='d')
        for j in range(3):
            x=-2.063+j*1.047
            pipe((x,.598,-.81),(x,1.337,-.81),.019,iv,'Trawler',10,cap=True)
            cyl((x,.625,-.81),.045,.067,STEEL,'Trawler',12)
        for y in [.971,1.336]:pipe((-2.071,y,-.81),(.04,y,-.81),.02,iv,'Trawler',12,cap=True)
    rnd.setstate(state)

