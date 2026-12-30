"""The lane behind the post office. Original timber shop fronts, stone paving
and working fishing quay. X west to east. All doors face local -Z.
Four compact groups let the camera reject the street behind the player.
"""
from garden import *
import studio
import suzumi as su

plaster='ede1c5'
roofTile='3b3940'
soot='342a23'
lime='e1d7bd'
copper='857768'
moss='71833d'

def surround(p,width,height,depth,c,rail=.052):
    with at(p):
        for i in (-1,1):
            board((width*.5*i,0,0),(rail,height+rail,depth),c)
            board((0,height*.5*i,0),(width-rail,rail,depth),c)

def cedar_screen(p,width,height,spacing=.102,c=nut,paper=False):
    with at(p):
        surround(O,width,height,.077,bark,.062)
        count=max(2,round(width/spacing))
        if paper:box((0,0,.047),(width-.04,height-.042,.018),paper)
        for i in range(1,count):
            x=(i/count-.5)*width
            board((x,0,-.007),(.022 if i%5 else .039,height-.056,.043),shade(c,.117),skip='bud')
        for k in [-1,0,1]:
            board((0,height*.31*k,.022),(width-.03,.029,.039),c,skip='blr')

def sudare(p,width,height,c=ash,hook=.154):
    """Woven reed sun blind, rolled up a little at the foot."""
    with at(p):
        n=round(height/.039) if hook>.04 else 32
        for i in range(n):
            board((0,-height*(i+.5)/n,0),(width,height/n*.82,.019),shade(c,.17),skip='lr')
        for x in [-.439,-.251,0,.251,.439]:
            for s in [-1,1]:
                box((width*x,-height/2,.011*s),(.012,height,.004),soot,skip='ud')
        pipe((-width*.512,-height,0),(width*.512,-height,0),.055,oak,'Wood',22,cap=True)
        for x in (-.439,.439):
            pipe((x*width-.011,-height,0),(x*width+.011,-height,0),.058,bark,n=22)
            cord([(x*width,hook,-.025),(x*width,0,-.014),(x*width,-height,-.057),(x*width,-height-.138,-.039)],.006,bark,n=4)

def kawara(p,w0,span,rise,both=False):
    """Ridge tiles and staggered half rounds. The underside is open to the rafters."""
    with at(p):
        hyp=float(np.hypot(span,rise)); pitch=degrees(atan2(rise,span))
        for side in ([0,180] if both else [0]):
            with at(y=side):
                with at((0,-rise*.5,-span*.5),x=-pitch):
                    board(O,(w0,.124,hyp),bark)
                    box((0,.081,0),(w0+.055,.076,hyp+.071),roofTile)
                    for s in [-1,1]:board((w0*.5*s,0,0),(.091,.231,hyp+.057),nut)
                    num=round((w0-.07)/.211)
                    for i in range(num+1):
                        xx=(i/num-.5)*(w0-.076)
                        tone=shade('566260',.17)
                        pipe((xx,.117,-hyp*.5-.057),(xx,.117,hyp*.5+.019),.048,tone,n=14)
                        # Tile ends with a recessed dark clay coin.
                        with at((xx,.115,-hyp*.5-.06),x=-90):
                            disk(O,.048,shade('606a67'),sides=16)
                            disk((0,.003,0),.031,roofTile,sides=14)
                            if i%2==0:torus((0,.004,0),.034,.0034,'87908a',n=16,h=4)
                        if i%2==0:board((xx,-.099,-hyp/2+.396),(.076,.094,.86),shade(nut))
                    for j in range(1,round(hyp/.34)):
                        box((0,.119,-hyp*.5+.346*j),(w0,.025,.031),shade('495553'),skip='dulr')
                    board((0,-.036,-hyp/2),(w0+.142,.15,.086),nut)
                pipe((-w0*.5,-rise-.065,-span-.089),(w0*.5,-rise-.065,-span-.089),.054,copper,n=16)
                for k in range(1,int(w0/.65)+1):
                    box((k*.65-w0*.5,-rise-.074,-span-.056),(.024,.048,.185),iron)
        if both:
            box((0,.161,0),(w0+.082,.208,.17),roofTile)
            pipe((-w0/2-.092,.275,0),(w0/2+.092,.275,0),.108,'515a59',n=10,cap=True)

def pipework(p,tall):
    with at(p):
        cord([(0,.092,-.219),(0,.163,-.131),(0,tall-.471,-.131),(0,tall-.063,-.559),(0,tall-.049,-.728)],.041,copper,n=8)
        for y in [.203,1.436,2.136,tall-.511]:
            cyl((0,y,-.131),.047,.048,iron,n=9,cap=False)
            box((0,y,-.05),(.081,.023,.121),iron)
        for yy in (.234,tall-.451):cyl((0,yy,-.131),.046,.092,'83988a',n=9,cap=False)

def machiya(p,y,w0,d,h,store=0):
    """Two storey or low, plastered upper openings, deep lattice bays,
    wall ties, shed canopy and rain pipes. The shops are exterior sets."""
    with at(p,y):
        high=h>4
        wood=[nut,'633e2a','673929','4f3930'][store]
        infill=[plaster,'ead2a6','cfb489','e5dfcc'][store]
        # The structure sits on a course of individually fitted stone plinths.
        if store>=2:
            import workshops
            with su.seeded(505+store),batch('42 Aizome' if store==2 else '43 Shipyard'):
                workshops.shell(w0,d,h,wood,infill,-(w0*.5-.861),store)
        else:
            box((0,h*.5,d*.5),(w0,h,d),infill,block='Machiya wall',skip='du')
            box((0,.156,d*.5),(w0+.095,.312,d+.108),'707469',skip='d')
        for j in range(10):
            z=(j+.5)*d/10
            for s in (-1,1):
                board(((w0/2+.017)*s,1.402,z),(.061,2.266,d/10-.008),shade(wood,.12))
        if store>=2:
            with su.seeded(1219):
                for side in [-1,1]:
                    for hh in (2.274,2.358,2.446):board((side*(w0/2-.172),hh,-.134),(.114,.066,.33),nut)
        if store<2:
            for i in range(5):
                board((0,.377+.154*i,-.034),(w0-.104,.146,.061),shade(wood,.138),skip='b')
            su.facade(w0,h,store)
            for hh in (.307,1.074,2.293,h-.112):
                board((0,hh,d*.5),(w0+.15,.139,d+.206),wood,skip='ud')
        for s in [-1,1]:
            x=s*(w0*.5-.038)
            for z in (0,d):
                board((x,h/2,z),(.127,h,.17),bark)
            # Fill the gable ends and apply the ridge brace.
            xx=(w0/2+.01)*s
            mesh([(xx,h,0),(xx,h,d),(xx,h+1.071,d/2)],[(0,1,2),(2,1,0)],infill,'Paint',n=X*s)
            for z in [.14,.31,.5,.69,.86]:
                a=.998*(1.-abs(z*2-1.))
                board((xx,h+.5*a,z*d),(.121,a+.08,.093),nut)
            board((xx,h*.5,d*.5),(.177,h,.135),wood)
            board((xx,1.162,d*.5),(.132,.115,d),wood)
        kawara((0,h+1.054,d/2),w0+.205,d*.5+.547,1.275,True)
        if high:
            board((0,2.868,d*.5),(w0+.145,.148,d+.146),wood)
            for s in [-1,1]:
                with at((s*w0*.254,(h+2.883)/2,-.118)):
                    box((0,0,.074),(w0*.429,h-3.265,.048),'483b30')
                    cedar_screen((0,0,-.008),w0*.438,h-3.252,.159,wood,'d2ae76' if s==1 else '78644c')
                    board((0,-(h-3.24)/2,-.17),(w0*.455,.092,.408),wood)
                    for j in (-1,0,1):
                        board((w0*.202*j,-(h-3.388)/2+.208,-.295),(.057,.545,.052),nut)
                    board((0,-(h-3.388)/2+.416,-.295),(w0*.446,.063,.069),nut)
            sudare((-w0*.24,h-.15,-.54),w0*.454,(h-3.09)*.74,'b9894d')
            kawara((0,2.871,-.02),w0+.174,.866,.341)
        for i in [-1,1]:
            x=i*(w0/2-.203)
            beam((x,1.965,-.038),(x,2.413,-.713),.068,oak)
        pipework((w0/2-.082,0,0),2.508 if high else h-.211)
        # Side posts and split panels around the sliding door
        door=-(w0*.5-.861)
        if store<2:
            with at((door,1.186,-.122)):
                box((0,-.027,-.017),(1.271,2.136,.078),ebony)
                for s in [-1,1]:
                    # Six millimetre reveal between meeting stiles. No coplanar doubled timber.
                    cedar_screen((s*.313,.054,-.082),.556,1.944,.091,nut,'b79567' if s<0 else 'e1cda3')
                    with at((s*.06,-.11,-.156)):
                        cyl(O,.016,.229,'aa7645','Glaze',20)
                        for side in (-1,1):
                            with at((0,side*.098,0)):
                                pipe((0,0,.044),(0,0,-.004),.011,ink,n=14,cap=True)
                                cyl(O,.019,.024,'393239',n=20)
                                cyl((0,side*.014,0),.018,.006,brass,n=20)
                                orb((0,0,-.018),(.008,.008,.004),gold,n=8,m=5)
                                arch((0,0,.033),(.042,.062,.016),.009,ink,axis='z')
                                for ky in [-1,1]:
                                    orb((0,ky*.021,.024),(.006,.006,.004),brass,n=8,m=5)
                box((0,.054,-.07),(.041,1.985,.021),'241917')
                surround(O,1.251,2.187,.222,wood,.089)
                board((0,-1.032,-.232),(1.442,.102,.591),ash)
                box((0,-1.13,-.346),(1.569,.112,.572),'a7a094')
        ww=w0-1.97
        bx=.705
        if store!=0:
            with at((bx,1.601,-.103)):
                cedar_screen(O,ww,1.213,.093 if store==2 else .132,wood,'5e5545' if store==3 else 'cfac79')
                board((0,-.642,-.062),(ww+.119,.104,.334),oak)
                for dx in (-.388,.388):
                    beam((ww*dx,-.931,.007),(ww*dx,-.684,-.213),.052,wood)
        key=('m_sweets','m_kiln','m_dye','m_fish')[store]
        if store!=2:
            trim((.58,2.191,-.343),min(2.188,ww+.125),.486,.075,key,bark,gap=.031)
            for xx in (-.079,1.235):
                pipe((xx,2.34,-.338),(xx,2.674,-.338),.012,iron,n=6)
        else:
            trim((door+.901,1.467,-.321),.465,1.392,.055,key,soot,gap=.022)
        # Ground lighting in the shade beneath the eave.
        lamp((.155,1.89,-.677),3.061,1.98)
        lantern((door-.58,1.946,-.511),.945)
        cyl((door-.58,2.306,-.511),.011,.383,iron,n=6)
        if store<3:
            # The old three window displays used this many 32-bit words.
            # Preserve the placement stream for the existing street and garden.
            with su.seeded(2301+store):
                if store==0:shaved_ice(ww,bx)
                if store==1:porcelain_display(ww,bx)
                if store==2:dye_house()
            for _ in range((1859,1379,1958)[store]):rnd.getrandbits(32)
        if store==3:chandler()

def krat(p,y=0,fruit=False):
    # Orchard box, twin hand slots and printed grower's label.
    with at(p,y):
        for s in [-1,1]:
            for t in [-1,1]:board((s*.271,.115,t*.162),(.037,.23,.037),oak)
            for j in range(3):
                height=.042+j*.079
                board((0,height,.183*s),(.599,.068,.021),shade(ash),bevel=.0034)
                for dx in (-.27,.27):
                    with at((dx,height,.194*s),x=90*s):
                        cyl(O,.0053,.0028,'79634a',n=10)
            board((.29*s,.071,0),(.02,.142,.359),ash)
            for j in [-1,1]:board((.29*s,.174,j*.116),(.02,.069,.122),ash)
            board((.29*s,.222,0),(.02,.028,.359),ash,bevel=.003)
        board((0,.012,0),(.566,.021,.339),oak)
        if fruit:su.citrus_box()

def shaved_ice(span,bx):
    with at((bx,0,-.145)):
        box((0,1.527,.06),(span,1.058,.043),'383229')
        surround((0,1.53,.034),span,1.143,.069,nut)
        su.cabinet(span)
        board((0,.912,-.139),(span+.136,.119,.582),ash)
        solid((0,.48575,-.143),(span+.135,.9715,.524),'Ice shop counter')
        for dx in [-.43,.43]:
            beam((dx*span,.548,.068),(dx*span,.858,-.349),.062,bark)
        for j in [0,1,2]:
            box((.658,1.203+j*.228,.022),(.839,.025,.104),oak,'Wood')
            for k in range(5):
                x=.378+k*.144;h=1.219+j*.229
                tone=[ver,brick,'679354','d9a333','c3635e'][(j+k)%5]
                lathe((x,h,-.007),[(.038,-.002),(.046,.004),(.047,.016),(.047,.123),(.045,.137),(.041,.147),(.03,.154),(.023,.157),(.023,.174)],tone,'Glaze',22)
                cyl((x,h+.073,-.007),.0477,.068,iv,n=24,cap=False)
                cyl((x,h+.17,-.007),.025,.021,brass,'Glaze',n=18)
        with at((-span*.263,.972,-.193),y=24):
            su.ice_machine()
        with at((span*.24,1.302,-.397),-9,8):
            trim(O,.435,.597,.039,'m_menu',bark,gap=.019)
        su.parfait()
        for i in range(6):
            su.curtain((i-2.5)*span/6,2.024,-.4,span/6-.016,.323,shade('b03924',.036),i,False)
        pipe((-span*.56,2.033,-.4),(span*.56,2.033,-.4),.017,oak,'Wood',8)
        with at((span*.491,1.836,-.78),-74,0,-4):
            pipe((-.286,.335,0),(.286,.335,0),.015,nut,'Wood',n=8,cap=True)
            for j in [-1,1]:
                box((.152*j,.304,0),(.041,.087,.012),red)
                with at(y=0 if j==1 else 180):
                    sign((0,0,-.002),.434,.573,'m_ice')
        beam((span*.46,2.139,-.21),(span*.49,2.15,-1.022),.032,oak)
        krat((-span*.43,.001,-.641),-6,True)
        with at((-span*.43,.001,-.641),-6):solid((0,.115,0),(.599,.23,.387),'Fruit crate')
    trim((-1.62,1.345,-.314),.376,.129,.024,'m_exit',nut,gap=.007)
    for dx in (-.146,.146):
        pipe((-1.62+dx,1.345,-.247),(-1.62+dx,1.345,-.306),.008,bark,n=10,cap=True)

def porcelain_display(span,bx):
    with at((bx,0,-.428)):
        board((0,.727,-.022),(span+.065,.067,.463),oak)
        board((0,.088,-.022),(span+.038,.067,.419),nut)
        for s in [-1,1]:
            for t in [-1,1]:board(((span/2-.061)*s,.372,t*.178),(.057,.748,.053),bark)
        solid((0,.380,-.021),(span,.76,.448),'Potter display')
        su.kiln_display(span)
        sudare((.041,1.964,-.023),span*.906,.604,sand)
        for k in range(3):furin((-.921+k*.238,1.984,-.224),k+1,.351,.731,9)
        krat((-.211,.129,0),0)
    pot((-1.99,.002,-.898),1.07,'869677',True)
    bouquet((-1.99,.251,-.898),.64,0)

def moving_noren():
    import workshops
    workshops.action('Noren',(.703,1.41,-.61),(2.044,1.292,.112),3,'卷起蓝染门帘 · Shade')
    return su.moving('Craft Noren',(.703,2.055,-.582))
def dye_house():
    shade_colors=['525a6f','303e5b','557d92','35586f']
    pipe((-.368,2.059,-.582),(1.979,2.059,-.582),.019,oak,'Wood',n=9)
    with moving_noren():
      for i in range(4):
        su.curtain(-.068+i*.514,2.045,-.582,.498,1.325,shade_colors[i],i,True)
    pot((1.898,.003,-1.148),1.192,oak)
    bouquet((1.898,.28,-1.148),.75,0)
    trim((-2.332,1.272,-.221),.206,.265,.024,'m_address',nut,gap=.008)

def chandler():
    p=(.16,.571,-.507)
    for k in range(3):
        krat((-.068,.001+.236*k,-.442),k*3,False)
    krat((.69,.003,-.452),-6)
    solid((.193,.371,-.439),(1.327,.74,.441),'Harbour stores')
    from harbour import coil
    coil((.702,.237,-.471),.81)
    # Shaped corner straps, slotted fasteners and a small maker's
    # cartouche on the sea chests. Preserve the shop's wood-grain seed.
    with su.seeded(928):
        for tier in range(3):
            with at((-.068,.001+.236*tier,-.442),tier*3):
                for s in (-1,1):
                    box((s*.274,.117,-.196),(.035,.224,.005),'725749',bevel=.001)
                    for h in (.029,.118,.207):
                        with at((s*.274,h,-.2),x=-90):
                            cyl(O,.0068,.004,brass,n=12)
                if tier!=1:
                    with at((.114,.121,-.195),z=3-tier*3):
                        arch(O,(.153,.049,.004),.008,nav,'Paint','z',3)
                        for u in (-1,1):
                            cord([(u*.063-.039*t,.006*sin(pi*t),-.0031) for t in np.linspace(0,u,10)],.0019,sand,n=5)
                        with at((0,0,-.003),x=-90):torus(O,.015,.0021,iv,n=16,h=5)
    for j in range(6):
        x=.19+j*.193
        h=1.766-.12*sin(j*1.61)
        pipe((x,1.93,-.33),(x,h-.231,-.33),.007,oak,n=5)
        orb((x,h-.119,-.33),(.154,.237,.154),[ver,iv,'dbac4b','375185',red,iv][j],n=24,m=12)
        cyl((x,h-.113,-.33),.078,.03,bark,n=24,cap=False)
        for up in (0,-.237):
            cyl((x,h+up,-.33),.018,.017,'9d724f',n=14)
            torus((x,h+up,-.33),.017,.003,brass,n=16,h=5)
    trim((-1.6,2.274,-.219),.352,.157,.021,'m_fire',nut,gap=.007)
    with su.seeded(919):
        # Short leather keepers secure the lifebuoy and the display floats.
        for xx in (.19,.769,1.155):
            board((xx,1.958,-.263),(.037,.053,.162),bark,bevel=.003)
        pipe((.14,1.933,-.33),(1.205,1.933,-.33),.013,iron,n=12,cap=True)
        for xx in (1.573-.061,1.573+.061):
            box((xx,1.687,-.308),(.032,.102,.27),nut,bevel=.005)
            box((xx,1.675,-.447),(.033,.125,.018),brass,bevel=.004)
    lifering((1.573,1.356,-.398),0,.339)
    sudare((.782,1.966,-.169),2.047,.445)

def lifering(p,angle,s):
    with at(p,angle,90):
        torus(O,s*.783,s*.219,'e85b31',n=64,h=16)
        for i in range(4):
            with at(y=45+i*90):
                cord([(s*.783*cos(a),0,s*.783*sin(a)) for a in np.linspace(-.161,.161,5)],s*.231,iv,n=16)
                cord([(s*.731,-.182*s,-s*.15),(s*.781,.0,-.286*s),(s*.86,0,-s*.477),(s*.902,0,-s*.912),(s*.46,0,-s*.859),(s*.215,0,-s*.801)],.01,sand,n=9)

def drain(p,length,angle=0):
    with at(p,angle):
        box((0,.0008,0),(length,.01,.172),'434841',skip='d')
        for s in (-1,1):box((0,.009,.082*s),(length,.014,.021),iron,skip='d')
        n=round(length/.527)
        for k in range(n):
            x=((k+.5)/n-.5)*length
            if k%8==2 or k%8==3:
                for j in range(9):
                    face((x+(j-4)*.058,.014,0),X*.022,Z*.149,'899083')
                face((x,.0145,0),X*.526,Z*.016,iron)
            else:
                face((x,.012,0),X*(length/n-.008),Z*.138,shade('968d7b',.13),'Stone')
                for j in (-1,1):face((x+.199*j,.0131,0),X*.052,Z*.023,'46443b')

def asphalt(p,x1,z1,scale=1):
    x0,z0=p
    x=(x0+x1)/2;z=(z0+z1)/2
    nx=round((x1-x0)/(.782*scale));nz=round((z1-z0)/(.533*scale))
    dx=(x1-x0)/nx;dz=(z1-z0)/nz
    for j in range(nz):
        a=x0
        for i in range(nx+j%2):
            b=min(x1,a+dx*(.5 if j%2 and not i else 1.))
            face(((a+b)/2,-.0003+r(0,.0016),z0+(j+.5)*dz),X*(b-a-.005),Z*(dz-.005),shade(choice(['afa99a','aea897','b8aea0','b6b2a3','b7ae9c']),.079),'Stone')
            a=b

def promenade():
    # Stone landings join the existing platform without a step or a gap.
    x0=-16.88;x1=7.384;z0=-22.844;z1=-7.997
    a=x1-x0;b=z1-z0;p=((x1+x0)*.5,-.676,(z1+z0)*.5)
    box(p,(a,1.331,b),'e2dccb','Quay',skip='d')
    # Overlap the existing platform's collision footprint by 35 mm. Its
    # collider ends a little before the visual boundary at z=-8.
    solid((p[0],-.201,p[2]+.026),(a,.403,b+.052),'Port and garden paths')
    # Cut paving at the entrances. Leave large surfaces under the blocks uncharted.
    asphalt((-9.44,-15.111),2.876,-11.122,.89)
    asphalt((2.876,-19.231),7.381,-8.0,1.147)
    asphalt((1.357,-19.231),2.878,-15.111,1.05)
    asphalt((-16.876,-22.839),7.378,-19.231,1.344)
    for x,z,ww,dd in [(-2.97925,-9.56,11.7105,3.122),(-4.002,-17.17,10.719,4.112)]:
        face((x,-.001,z),X*ww,Z*dd,'998a73','Stone',bake=False)
    for z in (-11.959,-14.18):drain((-2.566,0,z),12.506)
    drain((6.461,0,-14.015),11.768,90)
    for x,z in [(4.586,-10.037),(-.717,-13.549),(-6.337,-12.439),(5.471,-20.247)]:
        from minami import cover
        cover(x,z)
    for x in (x0+.12,x1-.132):
        for j in range(16):
            box((x,-.106,z0+(j+.5)*b/16),(.269,.261,b/16-.011),shade('b2aa95',.11),'Stone',skip='d')
    for j in range(27):
        box((x0+(j+.5)*a/27,-.094,z0+.122),(a/27-.009,.229,.272),shade('c5b9a0',.12),'Stone',skip='d')
    # Railing and a stone seawall. Low bollards keep the vista clear.
    fence((-16.734,0,-8.115),(-8.798,0,-8.115))
    fence((-16.748,0,-8.093),(-16.748,0,-22.694),style=1)
    # A timber crossing opposite Kazemachi, accessible from either direction.
    fence((7.183,0,-7.803),(7.183,0,-12.126))
    fence((7.183,0,-14.194),(7.183,0,-22.693))
    fence((-16.753,0,-22.685),(-15.222,0,-22.685),style=1)
    fence((-13.424,0,-22.685),(4.63,0,-22.685),style=1)
    fence((6.581,0,-22.685),(7.196,0,-22.685),style=1)
    for j in range(8):
        x=-15.875+j*3.102 if j!=7 else 6.858
        box((x,.047,-22.063),(.381,.094,.335),shade(iron))
        # Taller neck leaves room for the eye below the crosspin.
        lift=.063 if j in (2,4) else 0
        lathe((x,0,-22.055),[(a,b+(lift if b>.13 else 0)) for a,b in [(.12,.089),(.12,.103),(.103,.113),(.097,.124),(.097,.225),(.106,.241),(.127,.248),(.134,.257),(.134,.297),(.131,.306),(.119,.313),(0,.314)]],ink,sides=32)
        for dx in [-.145,.145]:
            for dz in [-.116,.116]:cyl((x+dx,.102,-22.055+dz),.015,.021,iron,n=8)
        pipe((x-.207,.199+lift,-22.055),(x+.207,.199+lift,-22.055),.056,ink,n=24,cap=True)
        with at((x,-.635,-23.022),x=90):
            torus(O,.347,.099,'373d3b',n=32,h=10)
        from mooring import fender
        fender(x)
    # Clear route at z=-13, a sheltered waiting bench at the foot of the alley.
    bench((-3.972,.004,-19.746),180,2.232,3,'955535')
    for xx in (-5.87,-2.291):
        pot((xx,.003,-19.859),.972,rust,True)
        bouquet((xx,.26,-19.859),.76,1)
    for xx in (-12.171,-3.68,4.671):
        lamp((xx,1.159,-21.647),3.493,1.724)
        lantern((xx,1.057,-22.682),.797)
        cyl((xx,.471,-22.681),.056,.928,nut,'Wood',n=9)

def storefronts():
    machiya((.084,0,-11.151),0,5.254,3.013,4.758,0)
    machiya((-5.219,0,-11.265),0,5.16,3.124,3.039,1)
    machiya((-1.121,0,-15.118),180,5.024,4.092,4.279,2)
    machiya((-6.202,0,-15.208),180,4.92,3.974,3.023,3)
    with at((2.912,1.368,-9.722),-90):
        cedar_screen((0,.191,0),1.622,1.301,.121,nut,'827962')
        trim((0,1.139,-.146),2.137,.581,.086,'m_harbor',bark,gap=.029)
        trim((-.481,-.281,-.095),.274,.369,.025,'m_address',nut,gap=.011)
        sudare((0,.847,-.21),1.208,.794,'cda96a')
        board((0,-.678,-.104),(1.887,.068,.441),oak)
        for dx in [-.771,-.369,.146,.647]:
            pot((dx,-.636,-.106),.529,choice([teal,iv,rust]),True)
        trim((0,-.978,-.01),1.377,.344,.092,'m_port',bark,gap=.022)
    # A projecting wayfinding board, readable from the platform in both directions.
    with at((3.273,0,-8.151)):
        board((0,1.477,0),(.122,2.957,.137),nut,block='Lane sign')
        board((.658,2.834,0),(1.614,.107,.12),nut)
        beam((0,2.261,0),(.463,2.832,0),.074,oak)
        for j in (-1,1):pipe((.92+.409*j,2.833,0),(.92+.409*j,2.641,0),.011,iron,n=6)
        with at((.92,2.487,0),180):trim(O,1.325,.389,.063,'m_lane',oak,gap=.023)
        sign((.92,2.487,-.034),1.253,.313,'train')
    with at((1.532,1.434,-17.127),-90):
        cedar_screen((0,.079,0),2.995,1.491,.122,bark,'8e7857')
        trim((.247,1.083,-.028),1.698,.475,.059,'m_return',oak,gap=.026)
        # Tie the blind to a rail just below the return sign. Retain the
        # old number of slats and the rolled bottom height.
        sudare((-.725,.662,-.15),1.478,1.053,sand,.028)
        old=rnd.getstate()
        pipe((-1.478,.69,-.172),(.029,.69,-.172),.018,oak,'Wood',12,cap=True)
        for x in (-1.371,-.079):
            pipe((x,.69,-.19),(x,.69,-.033),.011,brass,'Glaze',8,cap=True)
        rnd.setstate(old)
        trim((1.031,-.067,-.064),.456,.211,.027,'m_fire',nut,gap=.013)
    # Slender utility poles, cable bundles with unequal catenary and corner lamps
    for x,z in ((6.762,-11.263),(6.777,-21.137),(-8.994,-14.882)):
        pole((x,0,z),5.91)
    for j in (-1,0,1):
        x=6.766+j*.577
        for za,zb in [(-7.145,-11.263),(-11.263,-21.137)]:
            cable((x,6.209 if za>-9 else 5.744,za),(x,5.744,zb),.275+.076*j,.012)
        cable((6.766,5.719,-11.26+.406*j),(-8.998,5.72,-14.883+.303*j),.8+.081*j,.012,ink,22)
    for x in [-6.915,-2.448,2.256]:
        cable((x,2.847,-11.721),(x-1,2.904,-14.541),.249,.007,bark,10)
    for i,(x,z) in enumerate([(-3.288,-11.723),(-7.537,-11.97),(-.941,-14.188),(2.498,-11.671),(1.827,-15.756)]):
        if i==0:
            # Pots actually sit on the lower board. Tallest cut flowers and
            # flexing leaves stay below its .6935 m ceiling.
            pot((x+.025,.122,z),.596,jade,True)
            bouquet((x+.025,.261,z),.522,0)
            pot((x-.565,.122,z+.016),.469,iv,False)
        else:
            pot((x,.008,z),.968,rust if i%2 else jade,True)
            bouquet((x,.241,z),.74,i%2)
            pot((x-.317,.005,z+.016),.596,iv,False)
    from shiomi import viaduct
    viaduct()

def port_views():
    path('Platform to the port',(4.929,-5.424),(4.791,-8.23),(4.549,-13.178),(3.715,-18.37),(3.815,-21.346))
    path('Kazemachi alley',(4.549,-13.178),(1.809,-13.037),(-3.389,-13.234),(-8.476,-13.091),(-10.172,-13.072))
    path('Landing and bench',(3.815,-21.346),(-4.63,-21.066),(-10.342,-20.857))
    cam('46 Kazemachi',(4.681,1.44,-12.899),(-5.569,1.961,-13.345),61)
    cam('47 Shaved ice',(2.576,1.445,-13.86),(.282,1.338,-11.534),63)
    cam('48 Potter',(-2.724,1.461,-13.764),(-4.951,1.519,-11.653),56)
    cam('49 Indigo',(-6.41,1.281,-12.422),(-1.324,1.456,-14.992),64)
    cam('50 The old port',(5.161,1.464,-5.734),(4.548,1.776,-14.743),66)
    cam('51 Chandler',(-8.674,1.602,-12.589),(-6.338,1.476,-14.724),60)
    cam('52 Alley lights',(-8.781,1.475,-13.285),(2.268,1.807,-13.063),63,True)
    cam('53 Summer rain',(4.179,1.303,-12.894),(-2.019,1.569,-13.032),65,dusk=True)
    cam('54 White waves',(-4.045,1.166,-12.324),(-4.459,.918,-11.698),59)
    cam('55 South quay',(4.832,1.343,-19.58),(-5.873,1.529,-21.016),68)

def minato():
    state=rnd.getstate()
    rnd.seed(77224)
    with batch('20 Fishing port'):promenade()
    with batch('21 Kazemachi'):storefronts()
    port_views()
    rnd.setstate(state)

def bouquet(p,s,colour):
    from botanical import hydrangea
    with at(p),breeze():
        for j in range(3):
            t=V((j-1)*.172,.357+.106*(j==1),.094 if j==1 else -.043)*s
            cord([O,t*V(.43,.61,.34),t],.006*s,'537236','Foliage',7)
            with at(t,91*j,z=(1-j)*19):
                hydrangea((.263 if j!=1 else .329)*s,(colour if j!=2 else 1-colour),float(w(O)[0])*7+j)
