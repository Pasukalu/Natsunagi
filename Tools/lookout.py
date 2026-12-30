"""West pier and the co-op. The guard opening is centred between two moorings."""
from minato import *
steel='28555a'; edge='508480';sunny='f4b64b';milk='f3e4bf';oxide='b2472e'
def enamel(p,a,b,key,color=steel):
    trim(p,a,b,.047,'port_'+key,color,'Bindery',gap=.015)
def co_op_wrap(index):
    # Align the sleeve and the glass cross-sections. Print directly on
    # the front paper instead of placing a second surface over a blank band.
    key='port_jar'+str(index)
    uv=label_uv(key)
    _,_,pw,ph=labels[key]
    radius=.0593
    width=radius*2.5
    height=width*(ph-2)/(pw-2)
    p=[];ns=[];st=[];t=[]
    for k in range(17):
        u=k/16
        theta=2.5*(u-.5)
        normal=V(sin(theta),0,-cos(theta))
        for v in range(2):
            ns.append(normal)
            p.append(normal*radius+Y*(.061+(v-.5)*height))
            st.append((uv[0][0]+(uv[2][0]-uv[0][0])*u,uv[v][1]))
        if k:t.extend([(2*k-2,2*k-1,2*k+1),(2*k-2,2*k+1,2*k)])
    mesh(p,t,white,'Bindery',st,ns)
    meta['printChecks'].append(dict(tag=key,physical=[width,height],pixels=[pw-2,ph-2]))
    back=[];ns=[];t=[]
    for k in range(26):
        a=1.25+(tau-2.5)*k/25
        normal=V(sin(a),0,-cos(a))
        for v in range(2):
            back.append(normal*radius+Y*(.061+(v-.5)*height))
            ns.append(normal)
        if k:t.extend([(2*k-2,2*k-1,2*k+1),(2*k-2,2*k+1,2*k)])
    mesh(back,t,milk,'Paint',n=ns)

def office():
    with at((-4.05,0,-19.225)):
        # A deep display recess behind the three-seat waiting bench.
        board((0,1.726,-.093),(3.277,1.233,.13),nut,skip='b')
        for j in range(18):
            board(((j-8.5)*.172,1.724,-.163),(.168,1.065,.027),shade('705042',.15),skip='b')
        for y in (1.141,2.29):
            board((0,y,-.243),(3.342,.092,.343),oak,bevel=.006)
        for x in (-1.571,-.578,.673,1.571):
            board((x,1.722,-.294),(.07,1.08,.134),steel)
        for shelf,x in enumerate((-1.07,1.13)):
            board((x,1.521,-.278),(.922,.037,.239),ash)
            for j in range(4):
                cx=x+(j-1.5)*.158
                tall=.151+.019*((j*7)%4)
                with at((cx,1.541,-.26)):
                    tone=(jade,'ab5d38','597b75',iv)[j]
                    lathe(O,[(.049,0),(.055,.004),(.058,.013),(.058,tall-.067),(.056,tall-.054),(.047,tall-.042),(.027,tall-.032),(.022,tall-.022),(.021,tall)],tone,'Glaze',28)
                    cyl((0,tall,0),.024,.023,brass,n=24)
                    torus((0,tall+.008,0),.024,.002,gold,'Glaze',22,5)
                    with at(y=(-11 if shelf==0 else 11)+(j-1.5)*3):
                        co_op_wrap(shelf*4+j)
            for j in range(3):
                board((x-.246+.222*j,1.344,-.237),(.197,.241,.136),shade('b89e72'),bevel=.004)
                state=rnd.getstate()
                trim((x-.246+.222*j,1.379,-.309),.144,.062,.009,'port_card'+str(shelf*3+j),brass,'Bindery',gap=.004)
                rnd.setstate(state)
                for _ in range(12):rnd.random()
                box((x-.246+.222*j,1.321,-.314),(.051,.012,.011),nut)
        enamel((.029,1.712,-.199),.835,.997,'tide',ash)
        with at((-1.149,1.976,-.198),z=4):enamel(O,.367,.499,'tour',bark)
        # Clock face, recessed rim and porcelain hour batons.
        with at((1.093,1.976,-.231),x=-90):
            cyl(O,.225,.088,oxide,n=48)
            cyl((0,.049,0),.196,.018,milk,n=48)
            torus((0,.054,0),.204,.009,brass,n=48,h=7)
            for j in range(12):
                with at(y=j*30):box((0,.061,.158),(.012,.005,.033),steel)
            # Minute ticks are recessed below the three working hands.
            for j in range(60):
                if j%5:
                    with at(y=j*6):box((0,.060,.169),(.0038,.003,.011),steel,bake=False)
            cyl((0,.094,0),.017,.009,oxide,n=24)
        for j,(suffix,length,width,tone) in enumerate((
                ('Hours',.109,.014,steel),('Minutes',.152,.009,steel),('Seconds',.165,.004,oxide))):
            pt=V(1.093,1.976,-.231-.069-.009*j)
            with batch('Clock Port '+suffix):
                meta['hands'].append(dict(n='Clock Port '+suffix,p=w(pt).tolist(),y=yaw()))
                box(pt+Y*(length-.028)*.5,(width,length+.028,.004),tone,bake=False)
                if j==2:orb(pt-Y*.026,(.010,.010,.0025),oxide,n=10,m=4)
        for x in (-1.32,1.32):
            beam((x,1.971,-.348),(x,2.388,-.925),.038,steel,'Paint')
            pendant((x*.61,2.154,-.572),.253,.463)
        # Faded canvas, edge binding and rolled valance.
        with at((0,2.522,-.557),x=-14):
            for j in range(19):
                x=(j-9)*.191
                tone=milk if j%6 in (0,1) else ('327375' if j%2 else '387d7c')
                box((x,0,0),(.191,.032,1.137),tone,skip='lr')
                box((x,-.072,-.558),(.191,.123,.024),tone,skip='lr')
            pipe((-1.835,-.138,-.559),(1.835,-.138,-.559),.015,milk,n=12,cap=True)
        enamel((0,2.836,-.787),2.315,.455,'dispatch',bark)
        for side in (-1,1):
            pipe((side*.935,2.463,-.76),(side*.935,2.896,-.76),.024,steel)
        for x in (-.94,.94):lamp((x,1.846,-.632),1.941,1.71)
        # The wall between the two sheds carries a numbered storage cabinet.
        with at((-3.886,0,-.285)):
            arch((0,.939,0),(1.018,1.862,.484),.048,steel,n=5)
            solid((0,.94,0),(1.023,1.879,.483),'Net store')
            for i in (-1,1):
                x=i*.241
                arch((x,.933,-.246),(.462,1.724,.057),.018,edge,axis='z')
                for j in range(6):box((x,1.65-j*.041,-.282),(.291,.019,.017),steel)
                box((x-i*.15,.873,-.297),(.039,.193,.044),brass)
            enamel((.234,1.232,-.292),.327,.163,'lock')
            enamel((-.245,1.041,-.299),.379,.537,'tour')
def rail(a,b):
    a=np.array(a);b=np.array(b)
    d=b-a;n=max(1,round(np.linalg.norm(d)/1.34))
    for j in range(n+1):
        q=a+d*(j/n)
        cyl(q+Y*.522,.036,1.04,steel,n=14)
        cyl(q+Y*.045,.071,.09,edge,n=16)
        cyl(q+Y*.891,.039,.083,milk,n=14,cap=False)
    for j,y in enumerate((.163,.575,1.036)):
        pipe(a+Y*y,b+Y*y,.034 if j==2 else .018,sunny if j==2 else steel,n=14,cap=True)
    angle=-degrees(atan2(d[2],d[0]))
    with at((a+b)/2+Y*.54,angle):
        solid(O,(np.linalg.norm(d)+.034,1.092,.074),'Pier guard')
def west():
    # Local z points back towards shore. Fourteen even risers over a
    # single inclined collider, with a flat landing at both ends.
    top=2.24;run=4.116
    for side in [-1,1]:
        x=.899*side
        for dy,c,radius in ((-.141,steel,.083),(.56,edge,.018),(1.012,sunny,.036)):
            pipe((x,dy,0),(x,top+dy,-run),radius,c,n=16,cap=True)
        # The quay already has an oak mooring at this position. Socket
        # the rising rail into its cap, without a second post through it.
        cyl((x,.991,0),.052,.044,brass,n=20)
        for j in range(1,5):
            h=top*j/4;z=-run*j/4
            cyl((x,h+.436,z),.038,1.164,steel,n=16)
            cyl((x,h+.865,z),.041,.097,milk,n=16)
        solid((x,top/2+.49,-run/2),(.086,1.124,mathlen(run,top)), 'Lookout handrail',degrees(atan2(top,run)))
    for i in range(14):
        y=(i+1)*.16;z=-(i+.5)*.294
        box((0,y-.053,z),(1.815,.106,.29),steel)
        board((0,y-.015,z-.006),(1.729,.038,.263),shade('b18a5b',.099))
        box((0,y+.006,z+.119),(1.728,.007,.024),sunny if i%4==1 else milk,skip='d')
        for x in [-.774,.774]:cyl((x,y+.008,z),.015,.009,iron,n=8)
        # Folded front nosing, timber insert and bolted plates on the
        # sides of the visible risers, supported by two parallel stringers.
        box((0,y-.021,z+.147), (1.782,.012,.009), edge,skip='d')
        for side in (-1,1):
            x=side*.816
            box((x,y-.063,z+.147),(.093,.062,.008),edge)
            for dx in (-.026,.026):
                pipe((x+dx,y-.063,z+.151),(x+dx,y-.063,z+.161),.009,brass,n=8,cap=True)
    for side in (-1,1):
        x=side*.787
        beam((x,-.122,0),(x,top-.122,-run),.137,steel,'Paint',.175)
        pipe((x+.073*side,-.081,0),(x+.073*side,top-.081,-run),.019,edge,n=10)
    # Upper face hits the first lip at 8 cm and the deck at 2.24 m.
    slope=degrees(atan2(top,run))
    solid((0,top/2-.031,-run/2),(1.786,.2,mathlen(run,top)+.055),'Lookout stairs',slope)
    for x in (-1.907,.06,2.179):
        for z in (-4.36,-7.264):
            cyl((x,.224,z),.171,3.502,steel,n=32)
            # Thick rubber guards and a coiled mooring line just above the tide.
            cyl((x,-.57,z),.187,.432,'3b4949',n=32,cap=False)
            for k in range(4):torus((x,-.303+.041*k,z),.184,.021,'b59b74',n=26,h=7)
            cyl((x,1.67,z),.174,.132,sunny,n=26,cap=False)
            for y in (-.857,1.88):
                cyl((x,y,z),.186,.174,edge,n=24,cap=False)
                cyl((x,y+.084,z),.189,.028,brass,n=24,cap=False)
        beam((x,-.434,-4.36),(x,1.968,-7.264),.103,edge,'Paint')
        beam((x,1.968,-4.36),(x,-.434,-7.264),.087,steel,'Paint')
        box((x,2.038,-5.802),(.229,.22,3.38),steel)
    with at((0,top,0)):
        solid((.12,-.152,-5.804),(4.596,.305,3.389),'West pier deck')
        for z in (-4.193,-7.416):
            box((.12,-.172,z),(4.596,.263,.146),edge)
            box((.12,-.068,z),(4.612,.026,.165),milk)
        for j in range(21):
            z=-4.115-(j+.5)*.161
            board((.12,-.044,z),(4.592,.088,.157),shade('b79065',.094))
            for x in (-1.905,.06,2.179):
                cyl((x,.001,z),.013,.005,iron,n=8)
        # Fine bindings at each end of the planks.
        for x in (-2.126,2.366):
            box((x,.013,-5.807),(.113,.023,3.385),edge,skip='d')
            for j in range(11):
                cyl((x,.027,-4.205-.32*j),.013,.007,brass,n=8)
        # Shared corner posts are excluded at the second edge.
        rail((-2.096,0,-4.198),(-.913,0,-4.198))
        rail((.913,0,-4.198),(2.335,0,-4.198))
        rail((-2.096,0,-7.409),(2.335,0,-7.409))
        for x in (-2.096,2.335):
            for y,r,c in ((.163,.018,steel),(.575,.018,steel),(1.036,.034,sunny)):
                pipe((x,y,-7.409),(x,y,-4.198),r,c,n=14)
            cyl((x,.522,-5.803),.036,1.044,steel,n=16)
            solid((x,.538,-5.803),(.074,1.094,3.22),'Pier side')
        bench((1.147,0,-4.742),180,1.811,2,'3d7772')
        for x in (-1.884,2.138):
            for z in (-4.4,-7.21):
                cyl((x,.037,z),.098,.074,steel,n=20)
                cyl((x,.067,z),.104,.014,brass,n=20,cap=False)
                lantern((x,.154,z),.553)
        # A weather mast above a two-person shelter. Amber navigation lamps
        # and the reverse of the same name board mark the stairs after dark.
        for x in (-1.923,2.147):
            box((x,1.327,-4.426),(.112,2.654,.112),steel,block='Pier shelter')
            beam((x,1.893,-4.426),(x,2.523,-5.621),.071,edge,'Paint')
            box((x,2.54,-5.116),(.143,.106,1.804),steel)
        box((.112,2.656,-5.101),(4.406,.127,1.879),edge)
        for j in range(22):
            box((-2.014+j*.202,2.729,-5.101),(.041,.035,1.859),steel,skip='d')
        for z in (-6.027,-4.184):
            box((.112,2.617,z),(4.42,.082,.05),milk)
        with at((.112,2.441,-4.112),180):
            enamel(O,2.064,.516,'west')
        for x in (-1.313,1.462):pendant((x,2.146,-5.323),.445,.674)
        with at((-1.794,0,-4.613)):
            cyl((0,2.393,0),.048,4.786,milk,n=18)
            for i in range(3):cyl((0,4.54-.46*i,0),.05,.204,oxide,n=18,cap=False)
            cyl((0,4.848,0),.091,.17,'ff8354','Glow',24)
            cyl((0,4.949,0),.111,.046,steel,n=24)
            pipe((-.297,4.327,0),(1.377,4.327,0),.029,steel,n=14,cap=True)
            for j in range(3):
                x=.292+j*.407
                c=(oxide,milk,'276392')[j]
                # A continuous fabric strip. Shared row positions, constrained
                # at the head, permit normal motion without opening seams.
                for dx in (-.14,.14):
                    pipe((x+dx,4.33,0),(x+dx,4.231,0),.007,sand,n=6)
                def hem(k,side):
                    f=k/12
                    return (x+.143*side+.172*f,4.231-.621*f+.014*side*f,.042*sin(6.2*f)+.012*side*f)
                for k in range(12):
                    v=[hem(k,-1),hem(k+1,-1),hem(k+1,1),hem(k,1)]
                    uv=[(j/3,k/12),(j/3,(k+1)/12),((j+1)/3,(k+1)/12),((j+1)/3,k/12)]
                    mesh(v,QUAD,c if k not in (4,5,6) else (milk,oxide,sunny)[j],'Drapery',uv,n=-Z)
        lifering((-1.461,.619,-4.086),180,.316)
        with at((1.36,.659,-4.064),180):enamel(O,.754,.198,'west')
    for side in (-1,1):
        for i in (1,6,12):
            y=i*.16;z=-i*.294
            pipe((side*.828,y+.014,z),(side*.997,y+.014,z),.034,steel,n=10,cap=True)
            cyl((side*.989,y+.049,z),.069,.087,edge,n=16)
            lantern((side*.989,y+.147,z),.541)
def mathlen(a,b):return sqrt(a*a+b*b)
def lookout():
    state=rnd.getstate();rnd.seed(74119)
    with batch('40 Shiomi pier'):
        with at((-14.323,0,-22.685)):west()
    with batch('41 Co-op window'):office()
    rnd.setstate(state)
