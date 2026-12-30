"""Western walkway: real open cedar trellis, wood joints and glass ornaments."""
from coast import *

def spray(p,size,idx=0,angle=0,lean=0,roll=0,colour=white):
    from greenery import garland
    garland(p,size,idx,angle,lean,roll)

def platform(x0,x1,z0,z1):
    x=(x0+x1)/2;z=(z0+z1)/2;a=x1-x0;b=z1-z0
    solid((x,-.102,z),(a,.208,b),'Wind garden deck')
    board((x,-.178,z),(a,.163,b),nut,skip='u')
    count=round(b/.201)
    for j in range(count):
        zz=z0+b*(j+.5)/count
        board((x,-.049,zz),(a,.104,b/count-.005),shade('b58460',.127),skip='d')
        for side in [-1,1]:
            disk((x+(a*.5-.196)*side,.0044,zz),.014,iron,sides=7)
    for xx in (x0+.073,x1-.073):
        for zz in np.linspace(z0+.101,z1-.101,round(b/1.577)+1):
            cyl((xx,-.736,zz),.108,1.417,bark,'Wood',n=11)
            cyl((xx,-.398,zz),.113,.1,iron,n=11,cap=False)
    for zz in (z0+.014,z1-.014):
        board((x,-.216,zz),(a+.016,.173,.079),bark)

def gazebo():
    # Room for two in the shade, with an uninterrupted sightline to the lighthouse.
    platform(-10.315,-2.983,10.267,15.318)
    platform(-5.448,-3.385,6.99,10.267)
    for x in (-5.365,-3.47):
        fence((x,0,6.883),(x,0,10.416),style=1)
        for z in (6.918,10.378):lantern((x,1.114,z),.89)
    for a,b in [((-10.21,0,10.351),(-5.4,0,10.351)),
                ((-3.47,0,10.351),(-3.067,0,10.351)),
                ((-3.067,0,10.351),(-3.067,0,15.216)),
                ((-10.217,0,10.345),(-10.217,0,15.218)),
                ((-10.217,0,15.213),(-3.067,0,15.213))]:
        fence(a,b,style=1)
    for x in (-10.224,-3.074):
        lantern((x,1.117,15.225),.859)
    # A slim entrance arch. The lower sign edge is 2.24 m above the boards.
    for x in [-5.391,-3.459]:
        board((x,1.393,7.762),(.107,2.782,.139),oak,block='Garden gate')
        board((x,.244,7.762),(.133,.492,.168),ink)
        for h in (.496,2.206,2.663):
            box((x,h,7.762),(.13,.049,.166),brass)
    board((-4.425,2.74,7.768),(2.564,.132,.226),bark)
    board((-4.425,2.828,7.768),(2.649,.055,.371),pine)
    trim((-4.425,2.481,7.691),1.534,.464,.068,'garden',nut,gap=.024)
    for j in [-1,1]:
        spray((-4.425+j*.991,2.894,7.619),(.717,.96),0 if j<0 else 1,j*21,5,j*6)
    # Through tenons, lower horizontal ties and a spaced timber roof.
    for x in [-9.729,-7.663,-5.678,-3.743]:
        for z in [11.178,14.437]:
            board((x,1.524,z),(.119,3.05,.131),nut,block='Garden trellis')
            box((x,.151,z),(.177,.302,.175),iron)
            for h in (.309,2.326,2.991):
                box((x,h,z),(.167,.042,.177),brass)
            for zz in (1,-1):
                with at((x,0,z)):
                    if z*zz>0 and z>13 or z*zz<0 and z<13:continue
                    beam((0,2.315,0),(0,2.87,.564*zz),.068,ash)
        board((x,2.846,12.796),(.124,.159,4.062),oak)
        for z in [11.134,14.485]:
            orb((x,2.794,z),(.19,.044,.039),gold,n=8,m=4)
    for z in [11.171,12.821,14.451]:
        board((-6.742,2.972,z),(6.869,.151,.109),nut)
    for i in range(24):
        x=-9.997+i*.283
        board((x,3.093,12.796),(.123,.107,4.127),shade(ash))
        if i%3==0:
            z=10.839+r(-.07,.068)
            for d in [0,180]:
                with at((x,3.199,z if not d else 14.693),d):
                    spray(O,(r(.78,1.269),r(.736,1.362)),choice([0,0,1]),r(-34,26),6,r(-9,9))
        for j in [0,1,2]:
            if rnd.random()<.44:continue
            with at((x,3.15,11.249+j*1.481),y=r(-35,39),x=r(67,106)):
                spr(O,1.135,1.202,2,r(-18,18),'ecf4ed')
    for j in range(3):
        z=11.18+1.626*j
        cable((-9.72,2.786,z),(-3.743,2.786,z),.234,.007,ink)
        for i in range(10):
            t=(i+.5)/10
            drop=r(.094,.306)
            p=sag((-9.72,2.786,z),(-3.743,2.786,z),.234,t)
            furin(p,(j*7+i)%8,drop,r(.81,1.112),r(-74,76))
        if j!=1:bunting((-9.749,2.879,z+.132),(-3.702,2.879,z+.132),.188,13)
    # The largest chime hangs low at the edge of the central path.
    with at((-5.673,2.487,11.205)):
        beam((-.637,.029,0),(.062,.029,0),.068,oak)
        furin((-.532,0,0),2,.315,1.67,7)
        meta['chime']=dict(n='Wish bell',p=w((-.532,-.637,0)).tolist(),d=[.346,.845,.292],y=0)
    bench((-8.596,.003,11.982),0,1.646,2,'8c6353')
    bench((-5.126,.003,12.595),-10,1.912,2,'a75a3a')
    for x,z in [(-9.863,13.712),(-6.176,14.728),(-9.878,10.827),(-3.524,14.774)]:
        pot((x,.006,z),1.092,choice([iv,rust,indigo]),True)
        plants((x,.144,z),.798,0)
    garden((-8.418,.004,10.702),2.264)
    # Side table with reading material, pencil, postcard and a tin of stamps.
    with at((-7.223,0,12.369),-16):
        for sign0 in [-1,1]:
            board((.295*sign0,.257,0),(.057,.505,.478),oak)
            board((.295*sign0,.054,0),(.092,.07,.512),ink)
        arch((0,.542,0),(.812,.077,.629),.084,ash,'Wood',n=5)
        solid((0,.28,0),(.791,.584,.606),'Garden table')
        table=.542+.077*.5
        book((.162,table,.06),-9,col=nut,thick=.037,art=True,index=3)
        letters((-.109,table,-.099),8,2)
        with at((-.14,table+.0063,.038),-10):
            pipe((0,0,0),(.16,0,0),.0062,red,n=6,cap=True)
            pipe((.16,0,0),(.174,0,0),.0062,ash,n=6,rt=.0018)
            pipe((.174,0,0),(.178,0,0),.0018,char,n=6,rt=0)
            pipe((-.013,0,0),(.004,0,0),.0064,gold,n=10,cap=True)
            pipe((-.022,0,0),(-.013,0,0),.0061,pink,n=10,cap=True)
        lathe((-.221,table,.146),[(.079,0),(.086,.004),(.076,.017),(.082,.023),(.082,.027),(0,.027)],
              bark,'Wood',18)
        lantern((-.221,.701,.146),.714)
    for x in (-9.47,-4.11):
        lamp((x,2.314,12.91),3.461,1.67)
        for z in (11.867,13.762):lantern((x,2.273,z),.891)
        for z in (11.867,13.762):cyl((x,2.763,z),.009,.629,iron,n=5)
    # Shell-colored side trim and rope ladder along the western face.
    for z in (12.343,12.842):
        pipe((-10.401,-1.274,z),(-10.401,.455,z),.034,iron,n=9)
        cord([(-10.401,.455,z),(-10.379,.573,z),(-10.286,.613,z),(-10.204,.573,z),(-10.201,.072,z)],.032,iron,n=8)
    for i in range(5):
        pipe((-10.401,.125-.258*i,12.343),(-10.401,.125-.258*i,12.842),.032,iron,n=8)

def scenery():
    with batch('19 Chime garden'):
        state=rnd.getstate()
        rnd.seed(2471)
        gazebo()
        rnd.setstate(state)
    with batch('05 Platform'):
        for j,(x,z) in enumerate([(-7.73,3.274),(-6.152,3.064),(-1.183,3.018),(2.996,2.996)]):
            spray((x,3.13,z),(.898,1.025),j%2,172,3,-9)
        for i in range(5):
            spray((3.571,3.041,1.978-i*.65),(.726,.841),i%2,-77,-8,5)
        # Station crowns and their supporting branchlets now live together in coast.tree.
    path('Wind chime boardwalk',(-.245,4.632),(-4.42,4.683),(-4.423,7.068),(-4.45,10.706),(-5.104,11.492))
    path('Wind chime seats',(-5.104,11.492),(-6.42,11.545),(-6.452,12.232),(-6.456,13.156),(-6.635,13.674),(-8.527,13.466))
    cam('41 Wind chime garden',(-4.31,1.569,4.618),(-4.962,1.754,10.652),69)
    cam('42 Morning glories',(-3.951,1.448,11.311),(-7.485,1.596,12.896),68)
    cam('43 A small wish',(-5.921,1.838,10.096),(-6.347,1.791,11.206),59)
    cam('44 Summer shade',(-8.638,1.146,12.405),(-5.708,1.523,14.123),71)
    cam('45 Chime garden at night',(-3.972,1.534,11.371),(-7.571,1.512,12.798),69,True)
    cam('138 Wish for tomorrow',(-6.128,1.867,10.388),(-6.214,1.857,11.203),54)
    cam('139 Hand-painted glass',(-6.123,2.069,10.683),(-6.205,2.049,11.205),41,dusk=True)
