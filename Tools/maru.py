"""Marine joinery, storm windows, lighting and deck hardware."""
from props import *

def fitout():
    m='Trawler'
    old=rnd.getstate()
    steel='536273'; chrome='c0c7c0'; rubber='202f3d'
    def bar(a,b,rad,tone=chrome,n=12):pipe(a,b,rad,tone,m,n,cap=True)
    def plate(p,d,rad,tone):arch(p,d,rad,tone,m,'z',5)
    def bolt(p,r=.009):
        with at(p,x=90):cyl(O,r,.011,chrome,m,8)
    def glass(p,w0,h):
        with at(p):
            plate(O,(w0,h,.034),.055,chrome)
            plate((0,0,.019),(w0-.02,h-.02,.014),.044,rubber)
            plate((0,0,.028),(w0-.056,h-.052,.013),.032,'50768a')
            # The glass has a head-to-sill tint, a slim seal and a projecting lip.
            for j in range(5):
                col=np.array([rgb(c) for c in ['678ca5','92bbc7','92bbc7','678ca5']])
                a=(j*.2-.5)*(w0-.09);b=a+(w0-.09)/5
                mesh([(a,-h*.414,.036),(a,h*.407,.036),(b,h*.407,.036),(b,-h*.414,.036)],QUAD,col,m,n=Z)
            for k in (-1,1):
                for l in (-1,1):bolt((k*(w0*.5-.027),l*(h*.5-.029),.026),.006)
            bar((-w0*.48,-h*.5,.029),(w0*.48,-h*.5,.029),.013)
            bar((-w0*.51,h*.507,.023),(w0*.51,h*.507,.023),.018,iv)
    # Side lights, handholds and a rolled drip rail.
    for side in (-1,1):
        with at((1.045,1.441,.803*side),0 if side==1 else 180):
            for j in (-1,1):
                glass((.402*j,0,0),.704,.536)
                box((.402*j+.11,.007,.042),(.018,.463,.014),steel,m)
                box((.402*j+.1,.007,.05),(.007,.461,.007),iv,m)
            bar((-1.079,.37,.187),(1.067,.37,.187),.021,chrome,16)
            bar((-1.081,.473,.18),(1.073,.473,.18),.016,'9cb3cd',16)
            for j in [-1,1]:
                x=.859*j
                cord([(x,-.241,.026),(x,-.227,.096),(x,-.197,.111),(x,.158,.111),(x,.183,.096),(x,.199,.023)],.015,chrome,m,10)
                for y in [-.241,.199]:bar((x,y,.023),(x,y,.069),.027,steel)
                for z in (-1,1):bolt((j*.552-.051*side,-.49+z*.136,.059),.01)
            for j in range(13):
                bolt((.146*(j-6),.408,.182),.0075)
    # Front storm glass and rubber wipers; stern sliding door seen from deck.
    with at((1.907,1.447,0),90):
        for j in [-1,1]:
            glass((.367*j,0,.02),.661,.536)
            x=.367*j
            bar((x+.092,.233,.068),(x-.087,-.021,.101),.011,rubber)
            bar((x-.114,.129,.102),(x-.063,-.195,.102),.015,rubber)
            bolt((x+.092,.231,.085),.021)
    with at((.093,1.159,0),-90):
        plate((0,0,.017),(.784,1.098,.045),.056,steel)
        plate((0,0,.042),(.739,1.049,.029),.036,iv)
        glass((0,.224,.061),.604,.454)
        for j in range(6):
            box((0,-.159-.036*j,.063),(.417,.024,.018),steel,m)
            box((0,-.149-.036*j,.077),(.434,.007,.021),chrome,m)
        for j in (-1,1):
            box((-.341,.304*j,.077),(.068,.099,.017),chrome,m)
            bar((-.357,.304*j-.059,.094),(-.357,.304*j+.059,.094),.012,steel)
        bar((.267,-.067,.064),(.267,-.067,.123),.031,steel)
        bar((.267,-.067,.12),(.157,-.067,.12),.014,chrome)
        for j in [-1,1]:
            glass((.566*j,.232,-.074),.271,.438)
    # Louvered roof ventilator, four corner guards, and a brass lamp on a yoke.
    for side in (-1,1):
        for k in [-1,1]:
            bar((1.18+.331*side,1.924,.194+k*.214),(1.18+.331*side,2.214,.194+k*.214),.017,chrome)
        for h in range(4):
            with at((1.18,1.987+h*.051,.194+side*.254),x=side*26):
                box(O,(.574,.013,.041),'bbc8bc',m)
        for k in (-1,1):
            with at((1.18+side*.351,2.057,.194+.102*k),90*side):
                plate(O,(.154,.216,.021),.021,steel)
                for l in range(5):box((0,-.071+l*.035,.014),(.124,.016,.031),iv,m)
    with at((1.795,1.926,-.449),y=79):
        cyl((0,.024,0),.11,.049,steel,m,22)
        cyl((0,.069,0),.061,.051,brass,m,18)
        for x in [-.104,.104]:bar((x,.081,0),(x,.216,0),.017,steel)
        with at((0,.205,0),x=83):
            lathe(O,[(.02,-.131),(.068,-.116),(.092,-.072),(.108,.084),(.113,.099),(.102,.114),(.092,.114)],'c4cabb',m,30)
            cyl((0,.119,0),.091,.014,'ffebad',m,30)
            torus((0,.122,0),.098,.009,brass,m,n=32,h=7)
            for k in range(4):
                t=.047*(k-1.5);r0=sqrt(.094**2-t*t)
                bar((-r0,.135,t),(r0,.135,t),.0034,steel,6)
    for k in [-1,1]:
        for y in [2.673,2.744,2.789]:cyl((.445,y,.588*k),.074,.008,steel,m,n=16)
        for x,z,h in [(2.544,.844,1.322),(3.392,.551,1.452),(4.037,.311,1.562)]:
            cyl((x,h-.384,k*z),.045,.053,steel,m,n=14)
            orb((x,h,k*z),(.059,.057,.054),iv,m,10,6)
        cord([(.32,.982,k*1.016),(1.763,1.006,k*1.005),(2.55,1.14,k*.838),(3.394,1.258,k*.551),(4.038,1.389,k*.311),(4.456,1.398,k*.01)],.009,chrome,m,n=9)
    # A raised forecastle, bow hatch, capstan and fairleads.
    rings=[(1.913,.84,.67),(2.68,.693,.758),(3.35,.49,.849),(3.946,.275,.985),(4.212,.119,1.097)]
    for (x,w0,y),(x2,w1,y2) in zip(rings,rings[1:]):
        for i in range(10):
            s0=i*.2-1+.003;s1=s0+.194
            mesh([(x,y,w0*s0),(x,y,w0*s1),(x2,y2,w1*s1),(x2,y2,w1*s0)],QUAD,shade('ad8b65',.13),m)
    with at((2.49,.763,0),z=6.8):
        arch(O,(.77,.108,.747),.062,'576975',m)
        arch((0,.066,0),(.796,.051,.774),.056,iv,m)
        for k in [-1,1]:
            box((-.318,.107,.243*k),(.088,.032,.101),chrome,m)
            bar((.233,.096,.13*k),(.233,.157,.13*k),.016,steel)
        bar((.233,.157,-.13),(.233,.157,.13),.016,steel)
    with at((3.43,.861,0)):
        lathe(O,[(.148,-.044),(.151,.066),(.098,.089),(.083,.171),(.123,.205),(.128,.234),(0,.237)],steel,m,24)
        for j in range(4):torus((0,.083+j*.024,0),.099,.011,'ceb787',m,n=24,h=6)
    rnd.setstate(old)
