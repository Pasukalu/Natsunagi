from house import *
from komorebi import thicket,prune
from rail import coach
def plants(p,scale=1,color=-1):
    from greenery import border,blade
    with at(p),breeze():
        s=scale
        # Keep the same ten layout samples so unrelated modelling is stable.
        for _ in range(10):rnd.random()
        border(s,w(O)[0]+3.1*w(O)[2])
        for i in range(4):
            q=r(.193,.37)*s
            center=(cos(tau*i/3)*.214*s if i else 0,(.61 if not i else r(.375,.491))*s,sin(tau*i/3)*.229*s if i else 0)
            index=color if color>=0 else choice([0,0,0,1])
            if i:
                # Leaves and petioles grow from the same lateral stem, facing
                # out from the centre to avoid spearing the adjacent shoots.
                with at((center[0],.46*center[1],center[2]),y=-120*i):
                    for side in (-1,1):
                        blade(O,s*V(.126,.091,.151*side),s*.077,Y+.37*Z*side,
                              '658e3f' if side<0 else '82a34f',i+side,'tooth',7)
            with at(center,y=r(-36,36)):
                anchor=w(O)
                if i==0 or (i<3 and (anchor[0]<-9.0 or (2.7<anchor[2]<6.9 and anchor[0]<7))):
                    from botanical import hydrangea
                    for _ in range(3):rnd.random()
                    # The main flower is supported by a woody stem.
                    pipe(-Y*(center[1]+.02*s),O,.007*s,'4d663c','Paint',5)
                    hydrangea(q*1.083,index,anchor[0]*31.+anchor[2],58 if i==0 else 29)
                    continue
                # A lower cluster uses a folded rosette instead of crossing cards.
                for _ in range(3):rnd.random()
                from botanical import hydrangea
                pipe(-Y*(center[1]+.02*s),O,.005*s,'4d663c','Foliage',5)
                hydrangea(q*.91,index,anchor[0]*31.+anchor[2],18)
def spr(p,w0,h,key,angle,c='ffffff'):
    from greenery import shade_mat,distant_spray,basin_flower
    with at(p,z=angle):
        if key==2:shade_mat(w0)
        elif key==3:distant_spray(O,w0,h,w0*.43,c)
        else:basin_flower(O,w0,key)

def garden(p,a,y=0):
    if len(p)==2:p=(p[0],0,p[1])
    with at(p,y):
        box((0,.128,0),(a,.251,.757),pine,block='Flower bed')
        box((0,.27,0),(a+.07,.055,.803),ash)
        box((0,.301,0),(a-.035,.021,.728),bark)
        # Place intact root balls to either side of the trunks, including
        # the lateral sweep of the largest flowers. Retain the plant count.
        guide=p[0]==3.454
        if guide:
            from greenery import station_border
            station_border()
        count=5 if guide else round(a/.441)
        for i in range(count):
            dx=(i+.5)*a/count-a/2
            dz=r(-.12,.12)
            size=r(.78,1.163)
            if guide:
                size=min(size,(.46,.53,.65,.73,.81)[i])
                dz=dz*.43+(.092 if i%2 else -.078)
            elif p[0]==-7.013:
                dx=-.149+.256*i
                dz=(-.115 if i%2 else .146)+dz*.28
                size*=.77 if i<3 else .87
            elif p[0]==-2.873:
                dx-=.102*i/2
            elif p[0]==-.403:
                dx=-.797+.328*i
                dz=dz*.48+(.097 if i%2 else -.1)
                if i<4:size*=.82
            elif p[0]==6.295:
                dx,dz,limit=[(-.808,-.126,.61),(.232,-.171,.69),(.418,.137,.81),(.669,-.16,.8)][i]
                size=min(size,limit)
            plants((dx,.277,dz),size)
def tree(p,s=1,full=True):
    title='37 Laurel '+str(p[0])
    # Point the two platform crowns away from the wire clamps and the eaves.
    # Use the same rotation for the whole tree and its trunk collider.
    adjustment={5.944:-50,2.71:120}.get(p[0],0)
    with batch(title),at(p,y=r(0,359)+adjustment):
        from stonegarden import branch
        trunk0=np.array([(0,-.042,0),(.021,.74,.034),(.023,1.38,.057),(.047,2.09,.084),(-.106,2.721,.14),(.051,3.433,.05)])*s
        branch(trunk0,[s*q for q in (.237,.179,.159,.104,.071,.022)],'674330',16)
        thicket(trunk0[-1],s*1.18,round((p[0]+10)*5000))
        solid((0,1.041,0),(.433*s,2.15*s,.419*s),'Camphor')
        for j in range(8):
            with at(y=137.507*j):
                h=(.23*j+1.766)*s;dx=r(.76,1.59)*s
                a=(dx*.557,h+.643*s,.101*s)
                b=(dx,h+1.052*s,.014*s)
                start=V(.018*s,min(h*.64,2.09*s),0)
                branch([start,(start+a)*.5+V(.04,.068,.061),np.array(a),np.array(b)],[.096*s,.079*s,.057*s,.018*s],nut,11)
                for i in range(2 if full else 1):
                    size=r(1.38,2.106)*s
                    pos=V(dx+r(-.36,.38)*s,h+r(.846,1.36)*s,r(-.514,.513)*s)
                    r(0,180)
                    for _ in range(3):r(-15,15);shade('fff4d2',.094)
                    branch([np.array(a),.46*np.array(a)+.54*pos+Y*.102,pos],[.036*s,.022*s,.007*s],nut,7)
                    thicket(pos,size*.54,round((p[0]+9)*1000)*100+j*2+i)
    prune(title,p)
def mailbox(p,y=0):
    with at(p,y):
        from foundry import collection_box
        collection_box()
        cyl((0,.08,0),.29,.16,iron,n=24)
        cyl((0,.11,0),.249,.134,pine,n=24,rt=.23)
        cyl((0,.32,0),.141,.42,iron,n=18)
        lathe(O,[(.143,.448),(.226,.456),(.246,.485),(.239,.523),(.214,.539),(.213,1.338),(.231,1.37),(.226,1.408)],red,'Glaze',sides=56)
        for h,rad in [(.502,.238),(.556,.214),(1.354,.226),(1.392,.23)]:
            torus((0,h,0),rad,.011,brick,n=28,h=5)
        lathe(O,[(.255,1.39),(.26,1.421),(.216,1.454),(.138,1.484),(.046,1.503),(0,1.505)],ver,'Glaze',sides=54)
        cyl((0,1.517,0),.052,.033,red,n=16)
        arch((0,1.208,-.19),(.358,.217,.139),.084,red,axis='z')
        arch((0,1.211,-.264),(.308,.072,.026),.022,ink,axis='z')
        box((0,1.267,-.272),(.323,.025,.063),brick)
        for x in [-.147,.147]:
            orb((x,1.149,-.266),(.014,.015,.008),sand,n=6,m=4)
        arch((0,.696,-.176),(.27,.235,.151),.021,brick,axis='z')
        trim((0,.699,-.249),.233,.208,.032,'collect',red,gap=.016)
        sign((0,.975,-.221),.262,.128,'plate')
        solid((0,.761,0),(.471,1.524,.458),'Letter box')
        meta['slot']=dict(n='Posting slot',p=w((0,1.211,-.282)).tolist(),y=yaw())
def vending(p,y):
    from amenities import machine
    machine(p,y)
def fence(a,b,y=0,style=0):
    length=np.linalg.norm(np.array(b)-a);mid=(np.array(a)+b)/2
    angle=-degrees(atan2(b[2]-a[2],b[0]-a[0]))
    n=max(1,round(length/1.695))
    south_gate=style==1 and abs(a[0]+13.424)<.001 and abs(b[0]-4.63)<.001
    with at(mid,angle):
        for i in range(n+1):
            p=(i/n-.5)*length
            if south_gate and i==9:
                # Preserve the tint and wood-mapping random stream of the omitted post.
                shade(oak)
                
                continue
            if style:
                cyl((p,.305,0),.083,1.218,shade(oak),'Wood',36)
                lathe((p,0,0),[(.082,.816),(.091,.818),(.094,.824),(.094,.946),(.092,.955)],pine,sides=48)
                lathe((p,0,0),[(.092,.945),(.095,.949),(.095,.958),(.093,.964),(.088,.968),(.066,.97),(0,.971)],gold,'Glaze',56)
                torus((p,.833,0),.094,.0026,brass,n=36,h=6)
                for j in (-1,1):
                    cyl((p+.052*j,.971,0),.008,.004,brass,n=14)
                    box((p+.052*j,.9731,0),(.011,.001,.0015),ink,bake=False)
            else:
                board((p,.496,0),(.112,.992,.119),shade(iv))
                board((p,.991,0),(.137,.079,.142),teal)
                box((p,.115,0),(.164,.224,.172),jade)
        if style:
            for j in range(n):
                if south_gate and j in (3,8,9):continue
                x=(j/n-.5)*length
                cord([sag((x,.81,0),(x+length/n,.81,0),.172,t/22) for t in range(23)],.026,'ede3cc',n=14)
        else:
            for h in [.353,.834]:
                board((0,h,0),(length+.046,.116,.074),iv)
        if south_gate:
            assert n==11
            for left,right in [(0,3),(4,8),(10,11)]:
                solid((((left+right)/(2*n)-.5)*length,.49,0),((right-left)*length/n+.128,.982,.128),'Quay gate')
        else:solid((0,.49,0),(length+.11,.982,.121),'Hand rail')
def pole(p,h=6.05):
    with at(p):
        cyl((0,h/2,0),.108,h,'827675',n=24,rt=.089)
        cyl((0,.667,0),.133,1.334,iron,n=24)
        for j in range(3):
            cyl((0,.654+.19*j,0),.138,.091,gold,n=24,cap=False)
        for i in [-1,0,1]:
            for y in [h-.353,h-1.283]:
                cyl((i*.577,y+.107,0),.064,.177,iv,n=7)
                cyl((i*.577,y+.169,0),.083,.031,iron,n=7)
        for y in [h-.353,h-1.283]:
            box((0,y,0),(1.573,.088,.095),char)
            for i in [-1,1]:beam((0,y-.47,0),(i*.58,y,0),.048,iron,'Paint')
        cyl((.234,h-1.916,0),.19,.63,'80888a',n=12)
        for y in [h-1.63,h-2.223]:
            cyl((.234,y,0),.22,.052,iron,n=12)
        cord([(.296,h-1.592,0),(.473,h-1.406,0),(.414,h-.961,0),(.163,h-.916,0),(.028,h-1.038,0)],.018,ink)
        solid((0,1.812,0),(.26,3.625,.261),'Utility pole')
def crossing(p,y):
    with at(p,y):
        from foundry import signal_cowl,crossing_foot
        crossing_foot()
        cyl((0,.116,0),.192,.229,iron,n=12)
        cyl((0,1.615,0),.073,3.203,gold,n=28)
        for i in range(8):cyl((0,.349+i*.378,0),.074,.189,ink,n=28,cap=False)
        for a in [-42,42]:
            with at((0,2.793,-.095 if a<0 else -.17),0,0,a):
                box(O,(1.238,.124,.064),gold)
                for k in [-2,-1,1,2]:box((k*.263,0,0),(.105,.126,.069),ink)
        box((0,2.13,-.091),(.708,.098,.081),ink)
        for k in [-1,1]:
            with at((k*.245,2.13,-.176),0,-90):
                cyl(O,.208,.142,ink,n=40)
                signal_cowl()
                cyl((0,.08,0),.158,.051,brick,n=18)
                orb((0,.101,0),(.277,.068,.277),'ff3d21' if k==1 else 'a2282e','Glow' if k==1 else 'Paint',n=36,m=12)
                if k==1:halo((0,.135,0),.859,'ff5634')
        trim((0,1.552,-.096),.811,.157,.069,'caution',iron,gap=.012)
        solid((0,1.216,0),(.25,2.432,.25),'Crossing signal')
def railcar():
    # Parked on a low siding. All window bays, drivetrain and pantograph are meshes.
    with batch('08 Railcar'):
        for x in [8.4,9.606]:
            box((x,-.485,-1.948),(.102,.126,18.52),char)
            box((x,-.417,-1.948),(.146,.043,18.52),iron)
        for i in range(27):
            board((9,-.608,-10.974+i*.697),(2.791,.129,.225),nut)
        with at((9.037,0,-2.841)):
            box((0,-.062,0),(2.462,.332,12.66),nav)
            for z in (-4.129,4.129):
                for x in (-.655,.655):
                    for dz in (-.813,.813):
                        with at((x,-.167,z+dz),0,0,90):
                            cyl(O,.232,.303,char,n=22)
                    box((x,-.126,z),(.324,.336,2.557),iron)
            coach()
            soft((0,2.761,0),(2.674,.471,12.991),iron,'Paint',n=22,m=9,exp=.31)
            for z in [3.17,-3.17]:
                arch((0,3.049,z),(1.808,.223,2.672),.164,'859396')
                for i in range(7):
                    box((0,3.168,z-.85+.262*i),(1.302,.034,.101),iron)
            for x in [-.501,.501]:
                for z in [-.97,1.359]:
                    beam((x,3.017,z),(x,3.846,.353),.05,char,'Paint')
                    beam((x,3.846,.353),(x,4.646,z*.824),.049,char,'Paint')
            for z in [-.81,1.108]:box((0,4.666,z),(1.956,.067,.127),char)
            for i in range(5):
                box((1.134,.209+.483*i,6.515),(.124,.036,.082),iv)
def pier():
    with batch('09 Promenade'):
        # Hand-nailed cedar jetty and a wider sunset platform
        for z0,z1,x0,x1 in [(6.921,17.697,2.632,5.248),(17.697,22.008,.958,6.922)]:
            w0=x1-x0;length=z1-z0;xc=(x0+x1)/2;zc=(z0+z1)/2
            board((xc,-.193,zc),(w0,.198,length),bark,skip='u')
            solid((xc,-.129,zc),(w0,.261,length),'Pier')
            count=round(length/.234)
            for i in range(count):
                z=z0+(i+.5)*length/count
                with at((xc,-.053,z)):
                    board(O,(w0+r(-.032,.027),.103,length/count-.006),shade(plank,.139),skip='d')
                    if i%2==0:
                        for k in [-1,1]:disk((k*(w0/2-.184),.052,0),.017,iron,sides=6)
            for x in (x0+.068,x1-.068):
                for i in range(round(length/1.65)+1):
                    z=z0+.016+length*i/round(length/1.65)
                    # The piles end below the deck, including at the open stairs.
                    cyl((x,-.777,z),.13,1.352,nut,'Wood',n=24)
                if z0>17 and x>6.7:
                    fence((x,0,z0),(x,0,20.027),style=1)
                    fence((x,0,21.655),(x,0,z1),style=1)
                else:fence((x,0,z0),(x,0,z1),style=1)
        fence((1.027,0,17.76),(2.63,0,17.76),style=1)
        fence((5.242,0,17.76),(6.84,0,17.76),style=1)
        # Low curb along the photo viewpoint, clear foreground.
        board((3.945,.073,21.894),(5.784,.144,.164),nut)
        solid((3.94,.332,21.924),(5.788,.721,.144),'End of pier')
        bench((2.666,0,19.529),0,2.223,3)
        bench((5.762,0,19.443),-26,1.701,2)
        for z in [7.037,12.37,17.723,21.873]:
            for x in ([1.038,6.856] if z>17.8 else [2.705,5.174]):
                lantern((x,1.098,z),.774)
        for x in [1.087,6.759]:
            board((x,1.571,18.072),(.133,3.146,.134),nut,block='Light post')
            cyl((x,3.151,18.072),.111,.097,gold,n=32)
        bunting((1.087,3.094,18.072),(6.759,3.094,18.072),.426,13)
        pot((1.584,0,18.419),1.23,jade,True)
        card=(4.05,.441,20.359)
        cyl((4.05,.197,20.359),.18,.394,nut,'Wood',12)
        cyl(card,.314,.092,ash,'Wood',22)
        solid((4.05,.249,20.359),(.516,.505,.524),'Pier table')
        # Postcards sit just in front of the folding brass festival switch.
        letters((3.987,.488,20.198),-8,4)
def mainland():
    with batch('05 Platform'):
        box((-.824,-.824,-.5),(16.435,1.504,15.002),'e3e3da','Quay')
        solid((-.826,-.155,-.489),(16.425,.31,14.973),'Quay')
        for j in range(13):
            for i in range(14):
                x=-9.049+(.5+i)*1.174;z=-8+(.5+j)*1.154
                if -7.03<x<2.15 and -5.15<z<1.461: continue
                box((x,-.062,z),(1.167,.123,1.146),shade('c3bba7',.073),'Stone',skip='d')
        for z in [-7.782,6.807]:
            for i in range(20):
                box((-8.613+.816*i,-.104,z),(.807,.224,.361),shade('e7e0cf',.086),'Stone')
        for i in range(25):
            z=-7.699+i*.6
            box((7.156,-.08,z),(.488,.165,.592),shade(iron),'Stone')
            box((6.807,.002,z),(.222,.019,.591),gold)
            for k in [-1,0,1]:box((6.807,.015,z+k*.172),(.14,.009,.023),rice)
        for a,b in [((-8.82,0,6.81),(-5.441,0,6.81)),((-3.407,0,6.81),(2.588,0,6.81)),((5.307,0,6.81),(7.169,0,6.81)),((-8.822,0,6.82),(-8.822,0,-7.797)),((-8.82,0,-7.796),(3.16,0,-7.796)),((6.538,0,-7.796),(7.18,0,-7.796))]:
            fence(a,b)
        for z0,z1 in [(-8.,.945),(2.141,6.988)]:
            solid((7.394,.51,(z0+z1)/2),(.107,1.02,z1-z0),'Track edge')
        box((7.56,.019,1.543),(.463,.132,1.226),iron)
        solid((7.574,.011,1.543),(.494,.147,1.209),'Train step')
        for dx in (7.392,7.511,7.632):box((dx,.087,1.543),(.026,.009,1.166),sand)
        for z in [5.963,4.26,-7.363]:
            board((7.204,.48,z),(.115,.956,.115),teal)
        board((7.204,.812,5.122),(.111,.119,1.798),iv)
        board((7.204,.812,-6.646),(.112,.117,1.477),iv)
        # Verandah at the seaward facade
        for j in range(9):
            board((-2.424,.011,2.344+.209*j),(10.402,.035,.204),shade(ash,.08),skip='d')
        solid((-2.424,-.014,3.171),(10.399,.083,1.889),'Veranda')
        bench((-3.298,.029,2.864),0,2.367,3,tt)
        mailbox((2.363,.015,4.262),-103)
        garden((-7.013,5.963),2.713)
        garden((-2.873,5.924),1.143)
        garden((-6.546,2.994),1.913)
        garden((-.403,6.121),3.346)
        garden((6.295,5.804),1.763)
        garden((3.414,.828),2.331,90)
        garden((3.454,-5.629),1.553,90)
        garden((-8.251,-.821),6.898,90)
        tree((-7.938,0,5.649),1.416)
        tree((-1.915,0,6.181),1.144)
        tree((5.944,0,6.048),1.055)
        tree((-8.213,0,-7.136),1.518)
        tree((2.71,0,-7.301),1.212)
        from greenery import sea_daisies
        for j in range(13):
            sea_daisies((3.237+.116*sin(j*1.9),.008,-7.65+.097*j),1.16+.21*cos(j),52+j,['fff8de','f29eb4','fbe39e'][j%3])
        for j in range(5):
            sea_daisies((3.49+.064*sin(j),.007,-7.52+.134*j),.93,108+j,'bfa2ee' if j%2 else 'fff6d9')
        for i in range(13):
            x=(-7.32+.827*i) if i<11 else (1.774 if i==11 else 3.624)
            plants((x,0,-7.238),min(r(.89,1.472),1.06 if i in (0,11,12) else 1.36))
        for x,z in [(-4.818,2.965),(-1.69,2.983),(.016,3.489),(3.192,-.794)]:
            pot((x,.026,z),r(1.056,1.238),choice([rust,tt,iv]),True)
        vending((-7.223,0,4.416),-117)
        with at((.48,1.537,6.016),0):
            trim(O,2.189,.739,.096,'station',pine,gap=.021)
            for x in [-.83,.83]:
                cyl((x,-.687,.077),.047,1.827,iron,n=24)
                cyl((x,-1.44,.077),.086,.195,pine,n=24)
            solid(O,(2.13,.691,.124),'Station sign')
        with at((3.643,.698,-3.843),-63):
            for xx in [-.355,.355]:
                beam((xx,-.679,-.169),(xx,.651,0),.049,oak)
                beam((xx,-.679,.347),(xx,.651,0),.049,oak)
            with at((0,.301,-.093),x=8):trim(O,.862,.676,.06,'help',nut,gap=.023)
            from suzumi import seeded
            with seeded(437):
                for dx in (-.344,.344):
                    board((dx,.677,.007),(.043,.31,.046),nut,bevel=.004)
                with at((0,.795,-.042),x=4):
                    trim(O,.89,.273,.062,'s_author',nut,gap=.02)
                    for dx in (-.433,.433):
                        for dy in (-.118,.118):
                            orb((dx,dy,-.032),(.014,.014,.008),gold,'Glaze',10,6)
            solid(O,(.846,1.297,.416),'Signboard')
        crossing((6.582,0,3.927),30)
        for z in [-7.145,5.167]:
            pole((6.927,0,z),6.363)
        for i in range(2):
            for x in [6.352,6.927,7.502]:
                h=6.223-.938*i
                cable((x,h,-7.145),(x,h,5.167),.345+i*.132,.011)
        from shiomi import terminus
        terminus()
        bunting((2.731,2.862,3.206),(6.928,3.734,5.166),.574,11)
        bunting((-7.452,3.006,2.875),(-.834,2.923,3.194),.393,16)
        bunting((3.24,2.854,-3.761),(6.913,3.006,-7.154),.38,11)
    railcar()
    pier()
