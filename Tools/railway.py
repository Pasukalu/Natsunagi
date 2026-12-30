"""Summer line civil works. Coordinates use the existing passenger car datum.
All chainages t are positive south, world Z = -t. The existing coach's rails
end at t=11.208. Keep its 1206 mm spacing and give the outer line a 1:65 ramp.
"""
from props import *

CX=9.003
GAUGE=.603
END=11.208
SEA=-1.177
SPAN0=23.405
SPAN1=42.005
BORE=44.57
SLOPE=1/65
TILT=degrees(atan2(SLOPE,1))
METRE=sqrt(1.+SLOPE*SLOPE)
green='70473b';dark='302e32';lip='ae8059';zinc='aabbb7'
signal='f8c451';rusted='784e3f';charcoal='33383a'

def level(t):
    return -.3955+max(t-END,0.)*SLOPE

def high(t):
    return level(t)+5.098

@contextmanager
def section(a,b):
    t=(a+b)*.5
    sloped=t>END
    with at((CX,level(t),-t),x=TILT if sloped else 0.):
        yield (b-a)*(METRE if sloped else 1.)

def _rubble(p,d,c='c2c2b3',sides=8):
    # Rock strata continue around each stone, from the submerged foot to its cap.
    with at(p,r(0,360),r(-15,14),r(-17,15)):
        q=orb(O,d,shade(c,.109),'Cliff',n=sides,m=5,exp=r(.608,.843))
        q.p[:]+=np.sin(q.p@np.array([[5.2,4.1,2.3],[.8,3.4,4.2],[1.6,1.3,-2.7]]))*(min(d)*.078)

def _wall(a,b):
    # Foundation fits under the pier cap. The skirt flares only below the wet line.
    tr=(a+b)*.5
    south=b>END
    grade=level(tr)
    with section(a,b) as length:
        base=-1.51-grade
        x0=7.371-CX
        x1=10.79-CX
        d=x1-x0
        box(((x1+x0)*.5,(base-.287)*.5,0),(d,-.287-base,length),'c6cdc3','Quay',skip='dfrbu' if south else 'dbru',bake=False)
        # Vertical face and a corner recess separating the stone from the iron drain.
        face((x1,(base-.287)*.5,0),Z*length,Y*(-.287-base),'c6cdc3','Quay',UV,bake=False)
        face((x1+.003,-.398,0),Z*length,Y*.088,'6a776e','Quay',UV,bake=False)
        if south:
            face(((x0+x1)*.5,(base-.287)*.5,-length*.5),X*d,Y*(-.287-base),'ced1c4','Quay',UV,bake=False)
        else:
            # Square back wall at the end stop, seen from the sunset pier.
            face(((x0+x1)*.5,(base-.287)*.5,length*.5),-X*d,Y*(-.287-base),'d9d9c3','Quay',UV,bake=False)
        # The sleepers sit 6 cm in the bed. Outer edges slope towards drain channels.
        face((-.022,-.209,0),X*2.584,Z*length,'f7ede5','Ballast',UV,bake=False)
        for j in [-1,1]:
            face((j*1.404-.022,-.254,0),V(.224,-.09*j,0),Z*length,'e5e2d9','Ballast',UV,bake=False)
        face((1.598,-.279,0),X*.25,Z*length,'928d80','Concrete',UV,bake=False)
        tile_count=round(length/1.62)
        for i in range(tile_count):
            z=(i+.5)*length/tile_count-length*.5
            box((1.716,-.238,z),(.202,.174,length/tile_count-.013),shade('f1efe4',.057),'Concrete',skip='d',bake=False)
            if i%3==1:
                for j in (-1,1):
                    face((1.552,-.274,z+.076*j),X*.083,Z*.053,ink,uv=UV,bake=False)
        # The side at the platform is in shadow beneath the slab.
        box((-1.577,-.279,0),(.115,.069,length),charcoal,skip='ldfb',bake=False)
        if not south:
            for i in range(3):
                box((x0+(i+.5)*d/3,-.203,length*.5-.076),(d/3-.011,.202,.216),'deded3','Concrete',skip='d',bake=False)
    # Chipped boulders on the seaward side of the crest, kept below the rail bed.
    for i in range(12 if south else 15):
        t=r(a,b)
        _rubble((10.87+r(-.19,.06),r(-1.233,-1.082),-t),(r(.54,1.078),r(.352,.868),r(.62,1.284)),sides=6)

def _clamps(z,compact=False):
    # Dark pad, two tie plates and visible oxidised bolts. Full clips only near the handrail.
    for side in (-1,1):
        x=GAUGE*side
        box((x,-.142,z),(.342,.019,.163),'403c33',skip='d',bake=False)
        for j in [-1,1]:
            x1=x+j*.122
            if not compact:
                box((x1-j*.034,-.118,z),(.094,.033,.065),rusted,skip='d',bake=False)
                cyl((x1,-.107,z),.025,.031,shade('806b55'),'Paint',6,cap=False)
                disk((x1,-.091,z),.025,'a49b82',sides=6)
            else:
                box((x1,-.114,z),(.074,.045,.062),rusted,skip='d',bake=False)

def _stop():
    # Two triangular abutments carry the impact beam. Continuous rail through the shoes.
    with at((CX,level(0),5.933)):
        for side in [-1,1]:
            x=side*GAUGE
            box((x,.059,.361),(.167,.118,1.697),dark)
            for z in (-.289,.021,.743,1.064):
                for j in (-1,1):
                    box((x+j*.083,.045,z),(.059,.138,.119),iron)
            beam((x,.116,-.472),(x,.88,.109),.125,green,'Paint')
            beam((x,.871,.09),(x,.122,1.043),.141,green,'Paint')
            beam((x,.848,.131),(x,.099,.131),.067,ink,'Paint')
            box((x,.797,.101),(.174,.247,.197),iron)
            for j in [-1,1]:
                x1=x+j*.091
                for y in [.731,.857]:
                    pipe((x1,y,.093),(x1+.017*j,y,.093),.027,zinc,n=6,cap=True)
        beam((-.616,.112,.359),(.609,.837,.119),.062,dark,'Paint')
        beam((.613,.114,.42),(-.618,.826,.166),.062,dark,'Paint')
        board((0,.796,-.061),(2.222,.277,.201),'613824')
        for z in [-.169,.049]:
            box((0,.796,z),(2.144,.194,.018),signal)
            for j in range(11):
                with at(((j-5)*.191,.796,z*1.001+np.sign(z)*.011),z=-28):
                    box(O,(.085,.179,.005),charcoal,skip='udlr',bake=False)
        for side in [-1,1]:
            x=.694*side
            pipe((x,.792,-.178),(x,.792,-.319),.117,nav,n=12,cap=True)
            pipe((x,.792,-.312),(x,.792,-.36),.141,'434243',n=16,cap=True)
            pipe((x,.792,-.36),(x,.792,-.364),.118,'272a29',n=16,cap=True)
            box((x,.791,.111),(.138,.186,.119),green)
            for x1 in [side*.982,side*.424]:
                pipe((x1,.781,.052),(x1,.781,.071),.029,iron,n=6,cap=True)
        # End-of-line enamel target and red rimmed reflector, legible from both directions.
        # The full-height post used to share both face planes with the
        # enamel inserts. Terminate it inside the lower edge, with a separate
        # short neck under the lamp. Draw the X as three non-overlapping strips.
        box((0,1.0035,.042),(.060,.410,.037),iron,skip='u')
        arch((0,1.387,.042),(.389,.389,.042),.028,iv,axis='z',n=8)
        box((0,1.605,.042),(.054,.078,.034),iron,skip='ud')
        box((0,1.655,.042),(.201,.051,.191),iron)
        pipe((0,1.76,-.035),(0,1.76,.119),.091,ink,n=40,cap=True)
        for side in (-1,1):
            arch((0,1.387,.042+.024*side),(.352,.352,.009),.012,nav,axis='z',n=5)
            with at((0,1.387,.042+.032*side),z=45):
                skip='udlr'+('f' if side>0 else 'b')
                box(O,(.397,.051,.005),white,skip=skip,bake=False)
                for end in (-1,1):
                    box((0,end*.112,0),(.051,.173,.005),white,skip=skip,bake=False)
            pipe((0,1.76,.042+.075*side),(0,1.76,.042+.088*side),.069,'f44529','Glow',n=40,cap=True)
        box((0,1.844,.042),(.21,.036,.223),iron)
        halo((0,1.76,.14),.563,'ff4b29')
        halo((0,1.76,-.064),.57,'ff4b29')
        lamp((.021,1.721,.103),.964,1.31)
    # Low barrier, cleat and ladder at the water's edge.
    for x in (7.538,8.482,9.426,10.574):
        cyl((x,-.299,7.489),.027,.642,green,n=8)
        cyl((x,-.406,7.489),.031,.109,iv,n=8,cap=False)
        box((x,-.483,7.489),(.094,.027,.102),iron)
    for y in (-.006,-.243):
        pipe((7.52,y,7.489),(10.601,y,7.489),.025,green,n=9,cap=True)
    for x in (7.94,8.352):
        cord([(x,-.511,7.583),(x,-.382,7.611),(x,-.344,7.687),(x,-.373,7.755),(x,-.414,7.788),(x,-1.382,7.788)],.022,zinc,n=7)
    for y in (-.553,-.822,-1.091):pipe((7.941,y,7.784),(8.352,y,7.784),.019,zinc,n=7)
    for i in range(10):
        x=r(7.1,10.858)
        if 7.81<x<8.48:continue
        _rubble((x,r(-1.17,-1.014),r(7.52,7.807)),(r(.52,1.047),r(.348,.619),r(.536,1.155)),sides=7)
    # Salt grass finds its way between the outer shoulders.
    for i in range(27):
        x=(7.514 if i%2 else 10.543)+r(-.038,.026)
        with at((x,-.698,r(3.7,7.419)),r(0,360)):
            for j in range(4):
                with at(y=j*89):
                    h=r(.081,.205)
                    from greenery import blade
                    blade(O,V(0,h,.053),.012,Y-Z,shade('829f56',.18),j,'grass',5)
    # Place actual chips where the observer can see into the ballast.
    for i in range(184):
        x=r(-1.482,1.476)
        if abs(abs(x)-GAUGE)<.178:continue
        z=r(3.69,7.427)
        if abs((z+10.974)/.697-round((z+10.974)/.697))<.208:continue
        with at((CX+x,-.614-max(0,abs(x)-1.232)*.371,z),r(-90,90)):
            q=r(.044,.117)
            orb(O,(q,.049,q*.794),shade(choice(['7c7c71','595554','8d8270']),.237),n=5,m=3,exp=.64)

def terminus():
    state=rnd.getstate();rnd.seed(7808)
    with batch('28 Breakwater terminus'):
        _wall(-7.62,END)
        with at((CX,level(0),0)):
            for j in range(27):
                z=-10.974+.697*j
                if z>3.491 or z<-9.071:_clamps(z)
        _stop()
    rnd.setstate(state)

def _bridge():
    # Shallow through plate girders compensate for very limited clearance over water.
    span=(SPAN1-SPAN0)/3
    for i in (1,2):
        t=SPAN0+i*span
        y=level(t)
        with at((CX,y,-t)):
            box((0,-.968,0),(3.72,1.084,1.073),'a7b5ae','Quay',skip='d',bake=False)
            box((0,-.514,0),(3.96,.189,1.205),'dfdfd3','Concrete',skip='d',bake=False)
            for side in [-1,1]:
                x1=1.827*side
                cyl((x1,-1.055,0),.536,1.101,'a2aca1','Quay',12,cap=False)
                cyl((x1,-.512,0),.604,.194,'c9ccbe','Concrete',12)
                for zz in (-.18,.18):
                    box((1.62*side,-.394,zz),(.38,.09,.307),ink)
                    box((1.62*side,-.352,zz),(.248,.043,.249),rusted)
    for segment in range(3):
        start=SPAN0+segment*span
        with section(start,start+span) as length:
            for side in [-1,1]:
                # Colour variety on the flange, stiffening plates and washer heads.
                x=side*1.563
                box((x,-.012,0),(.079,.635,length-.022),green,skip='ud')
                for y,c in [(-.316,dark),(.308,teal)]:
                    box((x,y,0),(.192,.046,length-.016),c)
                box((x,.337,0),(.106,.012,length-.03),lip)
                for k in range(7):
                    z=(k/6.-.5)*(length-.149)
                    box((x,-.015,z),(.173,.599,.065),shade('82574c',.112),skip='ud')
                    if k%3==0:
                        box((x,-.007,z),(.188,.531,.116),green,skip='ud')
                    for sign in (-1,1):
                        xx=x+.099*sign
                        for yy in (-.228,.123,.228):
                            # Small individual heads use an octagonal facing over the plate.
                            pts=[(xx,yy+.014*sin(a),z+.014*cos(a)) for a in np.linspace(0,tau,7)[:-1]]
                            mesh(pts,[(0,j,j+1) if sign>0 else (0,j+1,j) for j in range(1,5)],lip,'Paint',n=X*sign)
                # Inner knees disappear below the deck and bolt into the bottom flange.
                for j in range(5):
                    z=(j-2.)*1.246
                    beam((1.13*side,-.226,z),(1.482*side,.126,z),.046,green,'Paint')
                    if side>0:
                        beam((1.582,-.247,z),(2.227,.171,z),.051,iron,'Paint')
                        box((1.921,.158,z),(.726,.067,.073),dark)
            # The rails run on paired stringers with open sky between each sleeper.
            for x in (-.64,.64):
                box((x,-.239,0),(.192,.046,length-.01),iron)
                box((x,-.3,0),(.089,.111,length-.012),green)
                box((x,-.358,0),(.192,.031,length-.01),dark)
            for j in range(5):
                z=(j-2.)*1.246
                box((0,-.291,z),(3.12,.092,.123),dark)
            for j in range(4):
                beam((-1.46,-.311,-2.492+j*1.246),(1.46,-.311,-1.246+j*1.246),.052,dark,'Paint')
            # Raised maintenance planks and a single handrail to preserve the line of sight.
            for k in range(3):
                box((1.778+.188*k,.213,0),(.181,.061,length-.017),shade('8b8270',.121),'Wood',skip='d')
            for k in range(5):
                z=(k/5.-.5)*length+.06
                box((2.211,.718,z),(.047,.999,.048),zinc)
                box((2.211,.289,z),(.069,.133,.069),dark)
                if k==0:
                    box((2.211,.946,z),(.054,.151,.054),signal,skip='ud')
            for h in (.536,.829,1.222):
                box((2.211,h,0),(.032,.031 if h<1 else .046,length),zinc,skip='fb')
            # Low conduit along the far side.
            for h in (-.169,-.024):box((-1.721,h,0),(.037,.066,length),charcoal,skip='fb')
            for k in range(3):
                box((-1.661,-.097,(k-1)*2.16),(.183,.279,.033),iron)
            # Ochre span end patch on the upper inside of the girder.
            for j in (-1,1):
                with at((1.563,.347,j*(length*.5-.126))):
                    box(O,(.17,.012,.171),signal,skip='d')
    with section(SPAN0-.928,SPAN1+.891) as length:
        for side in [-1,1]:
            box((.397*side,-.074,0),(.067,.119,length),'655c4b',skip='d')
            box((.397*side,-.014,0),(.084,.02,length),'9e886f',skip='d')
            for j in (-1,1):
                beam((.397*side,-.035,j*length*.5),(.092*side,-.081,j*(length*.5+.759)),.081,iron,'Paint')

def _south_track():
    with section(END,55.67) as length:
        for j in [-1,1]:
            x=j*GAUGE
            box((x,-.134,0),(.173,.026,length),'463934',skip='d')
            box((x,-.072,0),(.064,.108,length),'7b503b',skip='ud')
            box((x,-.025,0),(.117,.047,length),'756154',skip='ud')
            box((x,-.006,0),(.095,.012,length),'acb4b1',skip='d')
            face((x+.026,-.0001+.002,0),X*.018,Z*length,'d4dece',uv=UV,bake=False)
        for k in range(65):
            t=11.671+k*.682
            z=(END-t)*METRE+length*.5
            box((0,-.184,z),(2.675+r(-.048,.049),.083,.224),shade('704b38',.185),'Wood',skip='d' if t<SPAN0 or t>SPAN1 else '',bake=False)
            if t<46:_clamps(z,True)
        for i in range(4):
            z=length*.5-(i*9.+6.75)*METRE
            for side in [-1,1]:
                x=side*GAUGE
                box((x,-.07,z),(.095,.073,.594),iron)
                for j in range(4):
                    box((x,-.071,z+(j-1.5)*.152),(.12,.029,.036),zinc,skip='udfb',bake=False)
    with section(SPAN1,56.42) as length:
        face((0,-.214,0),X*3.947,Z*length,'aaa499','Ballast',UV,bake=False)

def _insulator(p,scale=1):
    with at(p):
        cyl(O,.027*scale,.161*scale,iron,n=6)
        for k in (-1,0,1):
            cyl((0,k*.047*scale,0),.053*scale,.029*scale,'e2e8db',n=7,rt=.042*scale)

def _electric():
    # Contact wire kisses the vehicle's shoe. The hanger carries the sag; trolleys
    # cross an almost straight wire, gently staggered for even shoe wear.
    chain=[-5.652,7.286,17.22,23.,32.704,42.416,45.18]
    lower=[];upper=[]
    for i,t in enumerate(chain):
        x=CX+(.092 if i%2 else -.091)
        y=high(t)
        z=-t
        top=y+(.324 if i==0 or i==len(chain)-1 else .67)
        lower.append(V(x,y,z))
        upper.append(V(x,top,z))
        if i==0:
            # Existing station bracket on the seaward end.
            _insulator((CX,5.,z))
            pipe((x,y,z),(x,top,z),.013,ink,n=5)
            pipe((CX,4.974,z),(x,y,z),.018,charcoal,n=6)
            continue
        if i==len(chain)-1:
            pipe((x,y,z),(x,top,z),.013,ink,n=5)
            continue
        east=i!=1
        mx=11.358 if t>SPAN0 else 10.578 if east else 6.936
        sx=-1 if east else 1
        start=level(t)-.297 if east else .013
        # Cantilever over a single track. At midspan the mast stands on a braced corbel.
        if t>SPAN0:
            box((CX+1.947,level(t)-.353,z),(1.311,.139,.493),green)
            for dz in [-.183,.183]:
                beam((CX+1.595,level(t)+.17,z+dz),(mx,level(t)-.389,z+dz),.065,green,'Paint')
        box((mx,start+.191,z),(.345,.55,.328),'dad8c9','Concrete')
        pipe((mx,start+.39,z),(mx,top+.552,z),.094,iron,n=10,rt=.068,cap=True)
        for h in (.604,.796,.988):
            cyl((mx,start+h,z),.095,.116,signal,n=10,rt=.093,cap=False)
        for h in [top-.84,top+.141]:
            cyl((mx,h,z),.084,.159,ink,n=9)
        # Triangulated tubular cantilever, twin suspension insulators and feeder.
        beam((mx,top+.141,z),(x+.39*sx,top+.141,z),.061,iron,'Paint')
        beam((mx,top-.84,z),(x-.477*sx,top+.141,z),.041,iron,'Paint')
        beam((mx,top+.475,z),(x-.282*sx,top+.164,z),.022,ink,'Paint')
        _insulator((x,top+.067,z))
        _insulator((mx-.368*sx,top+.338,z))
        pipe((mx,top+.186,z),(mx-.468*sx,top+.186,z),.03,charcoal,n=6)
        pipe((mx,top-.793,z),(x-.269*sx,y+.027,z),.028,iron,n=6)
        pipe((x-.369*sx,y+.043,z),(x,y,z),.015,ink,n=5)
        pipe((x,y,z),(x,top,z),.008,ink,n=4)
    for i,(a,b) in enumerate(zip(lower,lower[1:])):
        length=abs(b[2]-a[2])
        drop=min(.249,length*.019)
        cable(upper[i],upper[i+1],drop,.012,ink,12)
        pipe(a,b,.011,nav,n=6)
        n=max(2,round(length/2.24))
        for k in range(1,n):
            t=k/n
            pipe(a*(1-t)+b*t,sag(upper[i],upper[i+1],drop,t),.006,iron,n=4)
    pipe(lower[-1],(CX,high(55.),-55.),.011,nav,n=6)

def viaduct():
    state=rnd.getstate();rnd.seed(23309)
    with batch('29 Shiomi bridge'):
        _wall(END,SPAN0)
        _south_track()
        _bridge()
        _electric()
        walking_rail()
    rnd.setstate(state)

def walking_rail():
    # Decks under both rails and the sleepers. The sloping deck rises south
    # exactly with the rail head. Overlap both the break in grade and the quay.
    solid((9.031,-.622,-1.82),(3.478,.23,18.89),'Station track bed')
    solid((9.031,level(27.9)-.226,-27.9),(3.478,.23,33.46),'Viaduct track bed',TILT)
    for x in (8.4,9.606):
        solid((x,-.458,-1.82),(.128,.128,18.89),'Station rail')
        solid((x,level(27.9)-.062,-27.9),(.128,.128,33.46),'Harbour rail',TILT)
    solid((10.718,1.42,-18.45),(.135,4.5,52.18),'Rail sea wall')
    solid((9.02,1.42,7.483),(3.57,4.5,.142),'Buffer sea wall')
    solid((9.023,.041,6.062),(2.423,1.036,1.258),'End stop')
    solid((9.02,1.49,-44.13),(3.57,4.5,.22),'Tunnel boundary')
    solid((7.422,1.49,-33.31),(.195,4.5,21.42),'Rail bridge west')
    solid((9.034,-.225,-2.839),(2.731,.526,12.98),'Carriage underframe')
    # Keep the shoulders from trapping someone under the station curb.
    for a,b in ((-22.78,-14.19),(-12.13,-7.838)):
        solid((7.36,.286,(a+b)/2),(.176,2.12,b-a),'Track shoulder')
    # A shallow ramp cut into a timber walkway. Its local Z points toward
    # the tracks, so both the visible boards and the collider have this grade.
    z=-13.16
    with at((7.862,-.174,z),90):
        slope=degrees(atan2(.356,1.458))
        solid((0,-.067,0),(1.94,.13,1.591),'Crossing approach',slope)
        with at(x=slope):
            for k in range(10):
                t=(k-4.5)*.151
                box((0,-.048,t),(1.943,.098,.148),shade('967957',.11),'Wood',skip='d')
                for j in (-1,1):
                    cyl((j*.766,.003,t),.016,.007,iron,n=10)
                    box((j*.916,.004,t),(.047,.005,.148),'efc469',skip='d')
    for x,width in ((8.982,.96),(9.964,.421)):
        for k in range(10):
            box((x,-.433,z+(k-4.5)*.193),(width,.114,.188),shade('8a6846',.13),'Wood',skip='d')
    solid((9.335,-.442,z),(1.722,.132,1.94),'Crossing deck')
    # The sides of the ramp have to be climbable from the ballast too.
    # Short return treads, pitched towards the rail, pick up the height
    # difference without encroaching on the first steel rail at x=8.4.
    for side in (-1,1):
        for j,(y,drop) in enumerate(((-.302,.108),(-.403,.061))):
            pitch=degrees(atan2(drop,.904))
            with at((7.88,y,z+side*(1.13+.32*j)),90):
                solid((0,-.044,0),(.324,.087,.913),'Crossing return step',pitch)
                with at(x=pitch):
                    for k in (-1,1):
                        box((k*.0797,-.049,0),(.157,.099,.907),
                            '967757' if j==0 else '856649','Wood',skip='d',bake=False)
                    box((-side*.129,.001,0),(.032,.003,.898),'d6a249',bake=False)
                    for along in (-.383,.383):
                        for across in (-.08,.08):
                            cyl((across,.003,along),.012,.005,iron,n=10)
                    box((side*.131,-.093,0),(.049,.128,.893),'584a3c','Wood',skip='d',bake=False)
    for end in (-12.15,-14.17):
        for i in range(6):
            cyl((7.187,.134+i*.17,end),.074,.171,'ffc24a' if i%2 else '303439',n=16)
        orb((7.187,1.098,end),(.16,.112,.16),'d4532d',n=18,m=10)
