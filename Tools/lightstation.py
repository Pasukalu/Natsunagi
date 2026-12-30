"""Granite outcrop, watchman's house, white tower and the sea wall beneath the station."""
from coast import *
from shallows import stone
from capes import island_reef, house_trim, lantern_trim
def seawall():
    state=rnd.getstate();rnd.seed(82103)
    with batch('30 Sea walls'):
        # Masonry under the actual quay footprint, nothing projecting as a flat ledge.
        for z in np.arange(-7.47,6.88,1.08):
            box((-9.059,-.171,z),(.15,.099,1.057),shade('e0e3dc'),'Concrete',skip='r')
            if abs(z-round(z))<.16:
                with at((-9.095,-.344,z),-90):
                    pipe(O,(0,0,.113),.075,iron,n=14,cap=True)
                    pipe((0,0,.114),(0,0,.117),.052,nav,n=14,cap=True)
        for x in np.arange(-8.47,7.16,1.04):
            box((x,-.214,7.023),(1.035,.107,.125),shade('dccbb4'),'Concrete')
        for j in range(23):
            x=r(-8.78,6.64)
            if 2.365<x<5.51 or -5.49<x<-3.48:continue
            stone((x,r(-1.36,-1.11),7.133+r(.083,.35)),(r(.63,1.25),r(.313,.81),r(.62,1.12)),n=8)
        for i in range(9):
            z=r(-7.415,6.392)
            stone((-9.16,-1.209,z),(r(.57,1.007),r(.324,.616),r(.52,1.12)))
        # Ropes and battened fenders hang off the western face.
        for z in [-6.42,-2.993,1.331,5.191]:
            for dz in (-.27,.27):
                board((-9.148,-.595,z+dz),(.15,1.143,.12),shade('695746'))
                for y in [-.218,-.886]:
                    pipe((-9.222,y,z+dz),(-9.234,y,z+dz),.025,iron,n=8,cap=True)
            with at((-9.168,-.653,z),z=90):
                torus(O,.294,.081,'2b3838',n=24,h=8)
            for dz in (-.14,.14):pipe((-9.153,-.415,z+dz),(-9.074,-.116,z+dz*1.88),.017,sand,n=6)
    rnd.setstate(state)

def scrub(p,scale,tone='e1e8b8',depth=None):
    from greenery import distant_spray
    for _ in range(4):rnd.random()
    distant_spray(p,scale,scale*.744,scale*.583 if depth is None else depth*1.54,tone)

def keeper_house():
    with at((5.648,3.896,-.517),y=-9):
        box((0,-1.307,0),(5.004,2.738,3.982),'deceb2','Quay',skip='d')
        box((0,1.314,0),(4.521,2.542,3.635),'faeac9','Far')
        for side in [-1,1]:
            with at((0,2.968,side*1.055),x=side*25):
                box(O,(5.097,.169,2.351),'61463d','Far')
                # Red glazed kawara follow the slope and return at the ridge.
                face((0,.091,0),X*5.089,Z*(-side*2.339),'ffc490','Kawara',UVrect(0,0,1.86,1))
            with at((2.254*side,0,0),-side*90):
                mesh([(-1.822,2.565,-.013),(0,3.457,-.013),(1.822,2.565,-.013)],TRI,'d7bf99','Far',n=-Z)
                box((0,2.394,-.104),(3.68,.121,.153),ink,'Far')
                for dx in (-1.03,1.03):
                    box((dx,1.52,-.074),(1.123,1.333,.112),nut,'Far')
                    face((dx,1.52,-.137),X*.919,Y*1.116,iv,'LanternWindow',UV)
                    box((dx,1.54,-.151),(.049,1.123,.062),pine,'Far')
        for dx in (0,1.47):
            box((dx,1.476,-1.852),(1.213,1.473,.118),'5c5341','Far')
            face((dx,1.483,-1.923),X*1.034,Y*1.281,rice,'LanternWindow',UV)
            box((dx,1.524,-1.935),(1.139,.072,.063),pine,'Far')
            box((dx,1.524,-1.935),(.061,1.37,.066),pine,'Far')
        box((0,2.277,-1.997),(4.75,.124,.596),'343732','Far')
        pipe((-2.608,3.536,0),(2.608,3.536,0),.14,'933b2b','Far',n=12,cap=True)
        for x in (-2.181,2.181):
            pipe((x,.036,-1.911),(x,2.66,-1.911),.059,'604b3f','Far',7)
            box((x,.071,-1.952),(.192,.182,.281),'b1ab9b','Concrete')
        box((-1.47,1.115,-1.862),(1.221,2.193,.119),ebony,'Far')
        box((-1.47,1.093,-1.942),(1.051,2.047,.055),'9d3b2a','Far')
        face((-1.47,1.624,-1.978),X*.843,Y*.727,iv,'LanternWindow',UV)
        for j in (-1,0,1):
            box((-1.47+j*.222,1.624,-1.992),(.047,.729,.051),'782d20','Far')
        box((-1.081,1.059,-2.024),(.059,.213,.121),gold,'Far')

def beacon():
    state=rnd.getstate();rnd.seed(45621)
    with batch('32 Akari light'),at((-31.,0,75.),-22):
        # Irregular radial strata. Normals derive from actual strata slopes.
        n=67
        layers=[(-1.78,1.02),(-.726,.963),(.08,.891),(1.736,.806),(2.783,.674),(3.592,.532),(4.224,.397),(4.774,.19)]
        pts=[];ts=[];normals=[]
        for k,(h,extent) in enumerate(layers):
            for j in range(n):
                a=j*tau/n
                radius=extent*(1+.064*sin(5*a+1.97)+.034*sin(13*a)+.021*cos(21*a-.42*k)+r(-.023,.023))
                px=13.72*radius*cos(a)
                pz=8.18*radius*sin(a)
                py=h+(.26*sin(a*6.32+.76)+r(-.25,.217))*extent
                pts.append((px,py,pz))
                if k:
                    b=(k-1)*n+j;c=(k-1)*n+(j+1)%n
                    ts.extend([(b,b+n,c),(c,b+n,c+n)])
        grid=np.array(pts).reshape(-1,n,3)
        ns=unit(np.cross(np.gradient(grid,axis=0),np.roll(grid,-1,axis=1)-np.roll(grid,1,axis=1))).reshape(-1,3)
        mesh(pts,ts,'e0dec9','Cliff',n=ns)
        island_reef()
        for _ in range(65):
            r(.59,2.432);r(-1.175,-.86);choice([0,1,2,3])
            for k in range(4):rnd.random()
        for j in range(49):
            a=tau*j/49+.144
            if -1.24<sin(a)<-.381 and abs(cos(a))<.441:continue
            sz=r(1.86,4.81)
            x=9.255*cos(a);z=5.885*sin(a)
            h=2.357+.777*cos(2.21*a+2.38)+r(.25,1.365)
            if x>1.62 and z<0:h*=.64
            scrub((x,h,z),sz,'bfd599' if j%2 else 'cddaa6')
        for j in range(9):
            s=r(.893,1.45)
            with at((r(-8.435,-2.5),2.798,r(-3.465,3.271)),r(-34,36)):
                lean=r(.15,.74)
                pipe(O,(lean,2.512*s,0),.134,ebony,'Far',7,.051)
                for k in range(4):
                    end=V(lean+(-1)**k*r(.61,1.294),s*(1.906+k*.225),r(-.754,.75))
                    pipe((lean*.5,s*1.437,0),end,.072,nut,'Far',6,.031)
                    scrub(end,2.283*s,'96b588')
        keeper_house()
        house_trim()
        cyl((0,4.035,0),2.994,1.681,'e0dbce','Quay',n=24)
        cyl((0,4.917,0),3.064,.23,'e3e0d4','Concrete',n=32)
        # Fused profile for the white and vermilion bands. No doubled cones.
        with at((0,5.,0)):
            lantern_trim()
            for y,rd,h,c in [(.116,1.928,.213,iron),(.286,1.876,.142,rice),(.45,1.802,.192,oak)]:
                cyl((0,y,0),rd,h,c,'Far',32)
            for lo,hi,col in [(.46,2.825,'fff9ea'),(2.825,4.021,red),(4.021,7.011,'fffbed'),(7.011,8.441,red),(8.441,10.124,iv)]:
                lathe(O,[(1.777-lo*.066,lo),(1.777-hi*.066,hi)],col,'Far',42)
            for y in [2.826,4.021,7.01,8.442,9.817]:
                torus((0,y,0),1.777-y*.066,.025,'d3ccc2','Far',36,5)
            for k in range(3):
                for angle in [0,96,-96]:
                    with at(y=angle):
                        y=1.587+3.294*k
                        z=-(1.777-y*.066)
                        with at((0,y,z),x=-3.78):
                            arch(O,(.511,1.115,.104),.128,ink,'Far',axis='z',n=4)
                            face((0,0,-.059),X*.409,Y*.907,'92abb0','LanternWindow',UV)
                            box((0,0,-.066),(.422,.044,.046),pine,'Far')
                            box((0,-.557,-.104),(.651,.114,.242),iv,'Far')
            for j in range(15):
                with at(y=j*24):
                    beam((0,9.473,1.068),(0,10.128,1.671),.112,iron,'Far')
                    cyl((0,10.777,1.618),.031,1.044,iv,'Far',7)
            for h,rd,dh,c in [(10.033,1.343,.172,rice),(10.171,1.776,.209,ink),(10.309,1.736,.073,iv),(10.557,1.022,.592,ink),(12.446,1.167,.151,nav)]:
                cyl((0,h,0),rd,dh,c,'Far',36)
            for h in [10.669,11.069,11.262]:torus((0,h,0),1.618,.035,iv,'Far',36,5)
            cyl((0,11.545,0),.929,1.537,'ffefa7','Glow',24)
            for j in range(10):
                with at(y=36*j):
                    cyl((.953,11.571,0),.043,1.66,nav,'Far',7)
            for h in (10.825,11.049,12.283):torus((0,h,0),.962,.039,pine,'Far',30,4)
            lathe(O,[(1.422,12.509),(1.23,12.634),(.977,13.061),(.383,13.396),(.12,13.454)],'a64326','Far',26)
            cyl((0,14.012,0),.061,1.249,ink,'Far',n=9)
            orb((0,13.678,0),(.298,.346,.298),gold,'Far',n=12,m=6)
            halo((0,11.543,0),5.15,'ffbd73')
            # Volume sides are double-sided and rotate about the lamp on the GPU.
            for j in range(10):
                a=j*tau/10;b=(j+1)*tau/10
                def v(t,q):return V(q,.396*cos(t)+q*.086*cos(t),.396*sin(t)+q*.086*sin(t))+Y*11.546
                mesh([v(a,.84),v(b,.84),v(b,37.2),v(a,37.2)],QUAD,'ffdfa6','Beacon',UV)
    rnd.setstate(state)
