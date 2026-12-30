"""Local stamp walk. Locations, interactions, pictures and collisions share the same frame."""
from props import *

def print_region(p,width,rect):
    x,y,a,b=rect
    face(p,X*width,Y*(width*b/a),white,'Walk',UVrect((x+2)/2048,1-(y+b-2)/2048,(x+a-2)/2048,1-(y+2)/2048),bake=False)

def passport():
    name='Hold Summer walk'
    with batch(name):
        meta['passport']=dict(n=name,p=w(O).tolist(),y=yaw(),d=[.335,.027,.222])
        # Sandwiched page blocks, brass corners, split ribbons, raised linen spine.
        arch((0,-.011,0),(.341,.005,.228),.009,'60432e',n=5)
        for side in (-1,1):
            arch((side*.081,-.005,0),(.16,.008,.217),.003,iv,n=2)
            for m in range(4):
                arch((side*.082,-.001+.00145*m,0),(.161-.00042*m,.00152,.214-.0003*m),.002,
                     'e3ca9a' if m%2==0 else 'f7e7c9',n=2)
            for j in (-1,1):
                box((side*.162,-.010,j*.107),(.018,.006,.014),brass)
        pipe((0,-.008,-.115),(0,-.008,.115),.007,'533833',n=12,cap=True)
        for j in range(5):box((0,-.009,-.086+.043*j),(.016,.011,.004),gold)
        with at((.092,-.006,-.119),9):
            box(O,(.014,.001,.048),red)
            box((0,0,-.019),(.014,.0018,.003),gold)
        for layer in range(4):
            pts=[];uv=[];tr=[]
            for j in range(6):
                for k in range(25):
                    pts.append((.16*k/24,.008,.21*(j/5-.5)))
                    uv.append((k/24,j/5))
                    if j*k:
                        m=25*j+k
                        tr.extend([(m-26,m-1,m),(m-26,m,m-25)])
            mesh(pts,tr,(64*layer,255,255),'Passport',uv,Y)

def station(i,p,y):
    with at(p,y):
        a=.523 if i==0 else .342
        hx=.278 if not i else 0.
        colors=['b42d1a','795439','803b1f','2b4c61']
        # A stepped writing desk, shallow drawer and offset print rail.
        with batch(['01 Facade','19 Chime garden','21 Kazemachi','22 Shione garden'][i]):
            arch((0,.937,0),(2*a,.073,.534),.037,'b77346','Wood',n=3)
            solid((0,.494,0),(2*a,.959,.528),'Stamp desk '+str(i+1))
            for side in [-1,1]:
                for d in [-1,1]:
                    x,z=(a-.092)*side,.189*d
                    board((x,.456,z),(.067,.909,.073),nut)
                    box((x,.036,z),(.084,.071,.084),iron)
                board(((a-.089)*side,.228,0),(.049,.065,.38),oak)
            board((0,.221,0),(2*a-.167,.055,.059),nut)
            board((0,.808,0),(2*a-.115,.184,.43),bark)
            for j in (-1,1):
                board(((a/2-.03)*j,.804,-.226),(a-.078,.152,.029),oak,bevel=.005)
                with at(((a/2-.029)*j,.804,-.249),x=-90):
                    cyl(O,.025,.021,brass,n=10)
                    cyl((0,.015,0),.018,.014,ebony,n=9)
            board((0,.683,-.185),(2*a-.149,.052,.079),nut)
            # Indicator window remains printed after each successful visit.
            for j in (-1,1):board((hx+.19*j,1.167,.207),(.025,.439,.032),nut)
            board((hx,1.298,.188),(.458,.294,.039),bark)
            print_region((hx,1.298,.166),.429,(512*i,1344,512,316))
            if i==0:
                for j in (-1,1):board((-.205+.21*j,1.161,.208),(.023,.449,.029),nut)
                trim((-.205,1.298,.188),.48,.29,.038,'m_walk',nut,gap=.013)
                with at((-.197,.991,-.047),-5):passport()
            arch((hx,.979,-.037),(.421,.012,.302),.015,'36333c',n=3)
            with at((hx-.07,.988,-.056),-8):
                arch(O,(.201,.004,.211),.004,iv,n=3)
                with at((0,.0024,0),x=90):
                    print_region(O,.184,(1024*(i%2)+591,672*(i//2)+153,370,370))
            # Bronze-rimmed ink tin and its vermilion felt pad.
            cyl((hx+.135,.995,-.121),.057,.023,brass,n=20)
            disk((hx+.135,1.007,-.121),.051,brick,sides=20)
            torus((hx+.135,1.008,-.121),.049,.0024,gold,n=20,h=4)
            cyl((hx+.135,.995,.015),.057,.02,ebony,n=20)
            disk((hx+.135,1.006,.015),.049,colors[i],sides=20)
            for j in (-1,1):box((hx+.135,1.007,.012+j*.006),(.038,.0012,.004),gold)
            # Brass keeper under a spring-mounted, turned wooden stamp.
            from foundry import stamp_details
            stamp_details(hx-.07)
            cyl((hx-.07,1.008,-.056),.065,.032,'8d582c',n=32)
            cyl((hx-.07,1.029,-.056),.057,.012,brass,n=20)
            for j in (-1,1):cyl((hx-.07+j*.051,1.058,-.056),.004,.057,brass,n=7)
            mark=w((hx-.07,1.106,-.056)).tolist()
            meta.setdefault('seals',[]).append(dict(n='Stamp '+str(i+1),p=mark,y=yaw(),d=[.262,.214,.229],index=i))
            with batch('Hanko '+str(i+1)),at((hx-.07,1.106,-.056)):
                cyl((0,-.031,0),.055,.032,ebony,n=22)
                cyl((0,-.017,0),.054,.006,gold,n=22)
                lathe(O,[(.048,-.014),(.041,-.003),(.024,.007),(.019,.031),(.023,.046),
                      (.039,.057),(.043,.071),(.04,.08),(.034,.085),(0,.086)],colors[i],sides=32)
                cyl((0,.072,0),.0436,.006,brass,n=20,cap=False)
                disk((0,.0867,0),.028,'fdf6dd',sides=18)
                for j in range(i+1):box(((j-i*.5)*.01,.0873,0),(.005,.001,.026),colors[i])
            with batch('Seal slip '+str(i+1)):
                with at((hx+.139,1.117,.152),x=0):
                    box(O,(.155,.046,.01),colors[i])
                    face((0,0,-.006),X*.101,Y*.004,iv)
                    face((0,0,-.006),X*.004,Y*.032,iv)
        lamp((hx,1.098,.037),1.262,1.134)
        if i==0:
            cam('64 Travel desk',w((-.082,1.478,-1.014)),w((0,1.136,-.021)),54)
            for k in range(4):
                with at((-.197,.991,-.047),-5):
                    cam(str(65+k)+' Walk '+str(k+1),w((.001,.358,-.142)),w((0,.013,-.005)),44,spread=k)
        elif i==1:
            cam('69 The bell stamp',w((.334,1.337,-.884)),w((0,1.174,.087)),58)

def route():
    state=rnd.getstate();rnd.seed(814)
    NOBAKE.add('Passport')
    station(0,(2.336,.028,-.464),90)
    station(1,(-3.482,.003,13.605),90)
    # Leave the shipwright's sliding door and both steps clear.
    station(2,(-8.324,.003,-14.576),180)
    station(3,(-9.35,.013,-16.945),90)
    path('Get the book',(.733,-2.295),(1.244,-1.4),(1.48,-.39))
    path('Stamp the bell',(-6.41,13.711),(-5.719,13.619),(-4.467,13.561))
    path('Stamp the lane',(-3.389,-13.234),(-8.318,-13.638))
    path('Stamp the garden',(-11.191,-14.676),(-10.433,-16.351),(-10.237,-16.941))
    rnd.setstate(state)
