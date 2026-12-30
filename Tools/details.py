"""Set dressing for close-up photography and silhouettes."""
from coast import *
def vines(p,lg,n):
    from greenery import blade
    with at(p),breeze():
        previous=O;sign=r(-1,1)
        for i in range(1,n+1):
            v=i/n
            next=V(.132*sign*sin(6*v)+.061*sin(v*14),-v*lg,.047*sin(7*v))
            pipe(previous,next,.0046,'536c53',n=4)
            previous=next
            with at(next,(i%2)*135+r(-28,18),r(-19,43),r(-18,18)):
                k=(1-.6*v)*r(.68,1.18)
                a=V(0,0,0);b=V(.082,-.006,.043)*k;cc=V(.148,-.103,.004)*k
                d=V(.066,-.091,-.049)*k;mid=V(.075,-.047,-.005)*k
                col=choice(['63a96b','97bf68','bac96a','4f9966','a7ba5c'])
                blade(O,cc,.064*k,V(1,.83,.66),col,i*.52,'heart',9)
def rope_prints(start,end,drop):
    # Clips hold the little instant photographs near the counter.
    cable(start,end,drop,.005,nut)
    for i in range(4):
        p=sag(start,end,drop,(i+1)/5)
        with at(p,180,0,r(-9,9)):
            box((0,-.116,0),(.186,.234,.009),iv)
            sign((0,-.104,-.005),.168,.169,i,'Art')
            box((0,-.003,-.011),(.026,.081,.021),oak)
            box((0,-.006,-.024),(.03,.011,.007),brass)
def stars_on(p,angle=0,scale=1):
    with at(p,angle):
        for i in range(6):
            x=r(-.31,.31);z=r(-.108,.108)
            with at((x,0,z),y=r(-45,45),x=r(5,23)):
                for j in range(3):
                    with at(y=j*120):
                        mesh(((0,0,0),(.041*scale,.005,-.021*scale),(.07*scale,.011,0),(.041*scale,.004,.014*scale)),QUAD,choice([sand,gold,'ef9278']),'Foliage',n=Y)
def platform_art():
    # The reverse panel faces the arrival path from the jetty.
    with batch('05 Platform'):
        with at((.48,1.55,6.151),180):
            trim(O,2.173,.721,.047,'station',pine,gap=.031)
        for j in range(3):
            x0=-6.485+j*2.8
            for i in range(3):
                vines((x0+r(-.22,.22),2.984,2.968),r(.477,1.218),rnd.randint(6,11))
        for z in [-4.98,-.32,1.892]:
            for i in range(2):vines((3.592,2.974,z+r(-.21,.2)),r(.59,1.08),8)
        from amenities import telescope
        telescope()
        for j in range(8):
            pos=(r(3.928,5.997),.014,r(-5.628,5.401))
            stars_on(pos,scale=.691)
        for p in [(-2.716,.036,3.879),(-.728,.033,2.71),(3.093,.014,4.408),(2.321,.014,5.834),(1.68,.014,20.966)]:
            stars_on(p)
        # Small backlighting along the entrance and brochure board.
        lamp((.911,2.603,3.617),2.622,.831)
        lamp((2.63,1.717,3.739),2.319,.885)
        lamp((3.832,2.535,-2.451),2.025,.71)
        lamp((3.955,2.275,18.411),3.622,.942)
        lamp((4.027,1.14,20.372),1.856,.868)
        # Braced end caps for the catenary.
        beam((6.925,4.587,5.174),(6.938,5.082,5.702),.082,iron,'Paint')
        pipe((6.931,5.088,5.652),(10.632,5.088,5.652),.049,ink,n=7)
        beam((6.931,5.088,5.652),(6.938,5.455,5.172),.063,iron,'Paint')
        # Decorative relief on the train doors and mirrors, inspired by old commuter lines.
        for z in [-7.225]:
            for j in [-1,1]:
                box((7.629,1.185,z+j*.139),(.047,.311,.037),brass)
                box((7.617,1.185,z+j*.139),(.044,.227,.018),iron)
                box((7.654,.936,z+j*.248),(.049,.028,.436),gold)
            box((7.536,.047,z),(.293,.09,1.185),iron)
            box((7.372,.069,z),(.038,.041,1.171),sand)
        for z in (-8.845,3.176):
            beam((7.758,2.364,z),(7.372,2.246,z),.026,iron,'Paint')
            with at((7.389,2.143,z),-35):
                arch(O,(.176,.252,.049),.046,pine,axis='z')
                arch((0,0,-.03),(.151,.216,.014),.042,'86b6bd',axis='z')
        from cab import wipers
        wipers()
        # Beach grass punctuates the fainter contact edge of the quayside.
        for i in range(44):
            x=r(-8.451,7.147)
            if 2.34<x<5.65:continue
            z=r(6.357,6.639)
            # Keep the outboard salt grass off the planter wall and buttress roots.
            if any((x-a)**2+(z-b)**2<.468**2 for a,b in ((-7.938,5.649),(-1.915,6.181),(5.944,6.048))):
                z=6.682
            with at((x,.01,z),r(0,180)),breeze():
                for k in range(6):
                    with at(y=60*k):
                        h=r(.076,.232)
                        from greenery import blade
                        blade(O,V(0,h,.091),.013,Y-Z,choice(['759960','659464','a6b15c']),k,'grass',5)
def cozy():
    with batch('03 Tea lounge'):
        rope_prints((-7.214,2.562,.117),(-4.524,2.644,.062),.248)
        # The contents share one layout in sorting_case(). Only the
        # numbered escutcheons and the hardware are fitted in this pass.
        from mailroom import cell_numbers
        cell_numbers()
        box((-5.843,2.373,-.722),(2.493,.056,.264),nut,'Wood')
        for x in [-6.852,-6.238,-5.192]:
            pot((x,2.404,-.687),.561,choice([teal,rust,iv]))
            vines((x,2.493,-.489),.615,7)
        # Saucer and senbei on the veranda.
        lamp((-5.806,1.77,.081),2.206,.889)
        lamp((-1.44,1.892,-4.715),1.613,1.356)
        lamp((-5.383,1.842,-1.836),1.478,.853)
        with at((-1.511,2.092,-5.391)):
            board(O,(1.319,.079,.217),nut)
            box((0,-.043,.063),(1.224,.019,.059),'ffd69b','Glow')
        # Postcards have real wooden clips on both ends instead of hovering.
        with at((-6.508,1.902,-5.611),180,0,8):
            trim(O,.212,.26,.027,2,iv,'Art',.012)
            box((0,.132,-.019),(.081,.039,.012),sand)
        # A box of pencils with different lengths near the menu.
        with at((-4.793,.954,-.497),180):
            cyl(O+Y*.062,.057,.124,jade,n=14)
            for i in range(5):
                x=r(-.035,.035);z=r(-.018,.018)
                h=r(.196,.274)
                pipe((x,.087,z),(x*1.56,h,z*2.391),.0055,[rust,jade,gold,teal,ink][i],n=6,cap=True)
        # Postage decoration in the tea alcove.
        with at((-6.446,.034,1.097),142):
            cyl((0,.196,0),.18,.372,nut,'Wood',12,rt=.144)
            cyl((0,.411,0),.383,.065,oak,'Wood',28)
            disk((0,.445,0),.354,ash,'Wood',28,bake=True)
            pot((.014,.448,.035),.798,rust,True)
            letters((.041,.453,-.216),28,3)
            solid((0,.223,0),(.612,.446,.617),'Reading stand')
def polish():
    rnd.seed(810)
    platform_art()
    cozy()
    with batch('10 Horizon'):
        # Layered tree crowns interrupt the lighthouse island's profile.
        for j in range(31):
            a=j*tau/31
            s=r(2.86,5.66)
            with at((-31+cos(a)*9.87,r(2.278,3.637),75+sin(a)*5.686),-17+r(-15,15)):
                spr(O,s,s*.723,3,r(-12,12),'89b9c9')
        # The current reef is built with the cliff, in the same local frame.
        for _ in range(38*8):rnd.random()

