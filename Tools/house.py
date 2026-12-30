from props import *
from linen import bedding
from keeper import calico
from heirlooms import journal, saucer, wagashi
def framewall(length,openDoor=False,sill=.58,grids=3,posts=None):
    # Local Z+ points out to sea
    for x in (-length*.5,length*.5):
        # Adjoining bays share a single post, shoe and cap, including where
        # the gables turn the corner. Use the centre in world millimetres.
        key=tuple(np.rint(w(V(x,0,0))[[0,2]]*1000).astype(int))
        if posts is not None:
            if key in posts:
                # face() assigns two random grain offsets per face. Retire
                # the three duplicate boxes without reseeding later trees,
                # pottery or deck boards elsewhere on the island.
                for _ in range(3*6*2):rnd.random()
                continue
            posts.add(key)
        corner=key in ((-7600,2200),(2800,2200))
        board((x,1.51,0),(.18 if corner else .151,3.02,.18),bark,block='Timber post')
        board((x,.102,0),(.2 if corner else .195,.201,.2),pine)
        board((x,2.72,0),(.228 if corner else .212,.165,.228),oak)
    # Seat the lintel 15 mm behind both faces of the post and hide 8 mm
    # of each end inside the mortise. No coplanar faces, even from inside.
    board((0,2.46,0),(length-.135,.124,.150),nut)
    for pos in [-1,1]:
        board((0,2.959,.072*pos),(length,.171,.12),bark)
    for j in range(grids*2-1):
        board(((j+1)*length/(grids*2)-length/2,2.7,0),(.046,.427,.096),oak)
    if not openDoor:
        panelh=2.42-sill
        for x in [-.055,.055]:
            board((0,sill,x),(length,.12,.122),jade)
        box((0,sill/2,0),(length-.13,sill,.122),rice,'Paint')
        for i in range(4):
            board((0,(i+.5)*sill/4,.064),(length-.14,sill/4-.008,.04),shade('895636'))
        board((0,.109,-.072),(length,.166,.061),nut)
        board((0,sill,-.125),(length,.08,.186),ash)
        for i in range(grids):
            px=(i+.5)*length/grids-length*.5
            board((px,2.058,0),(length/grids,.044,.081),jade)
            if i:board((px-length/grids*.5,(2.42+sill)/2,0),(.063,panelh,.107),pine)
        solid((0,1.28,0),(length,2.57,.126),'Glazing')
    else:
        for x in (-1,1):
            with at((x*(length*.5-.145),0,0)):
                board((0,1.2,0),(.194,2.4,.08),bark)
                board((0,1.2,-.059),(.08,2.4,.054),oak)
                for zz in [-1,1]:box((-.035*x,1.04,.078*zz),(.037,.287,.046),gold)
                solid((0,1.2,0),(.18,2.4,.1),'Door jamb')
def slats(p,width,height,yaw0=0):
    with at(p,yaw0):
        for j in range(int(width/.16)):
            board((.08+j*.16-width*.5,0,0),(.155,height,.038),shade(ash))
        for side in [-1,1]:
            board((0,height*side/2,-.02),(width,.063,.05),nut)
def drape(p,wid,h,c,pull=.34):
    # A scalloped folded linen curtain, gathered just below half height
    nx,ny=35,15
    pt=[];uv=[];tri=[];ns=[]
    for j in range(ny+1):
        t=j/ny
        gathers=1-pull*np.exp(-((t-.6)**2)/.021)
        for i in range(nx+1):
            a=i/nx
            fold=sin(a*9.5*pi+.9*t)
            pt.append(p+V((a-.5)*wid*gathers,-t*(h+.031*fold),fold*.048*gathers+.025*sin(t*6)+.012*sin(a*15)))
            ns.append(norm(V(-.73*cos(a*9.5*pi+.9*t),.02,-1)))
            uv.append((a,t))
            if i and j:
                u=j*(nx+1)+i
                tri.extend(((u-nx-2,u-1,u),(u-nx-2,u,u-nx-1)))
    mesh(pt,tri,c,'Drapery',uv,ns)
    if pull:
        arch((p[0],p[1]-h*.6,p[2]),(wid*(1-pull)+.043,.062,.159),.04,indigo,'Linen')
        for d in [-1,1]:
            arch((p[0],p[1]-h*.6+d*.024,p[2]),(wid*(1-pull)+.047,.005,.163),.04,sand)
        for j in (-1,1):
            a=p+V(j*.018,-h*.6,-.085)
            cord([a,a+V(j*.025,-.045,-.014),a+V(j*.026,-.121,0)],.004,gold,n=5)
            cyl(a+V(j*.026,-.143,0),.015,.05,brass,n=8,rt=.008)
def clothpanels(p,width,count,depth,c):
    with at(p,180):
        for i in range(count):
            x=(i+.5)*width/count-width/2
            w0=width/count-.015
            with at((x,0,0),0,r(0,4)):
                box((0,-depth/2,0),(w0,depth,.014),shade(c,.026),'Linen')
                box((0,-depth+.042,-.008),(w0,.009,.003),rice)
                for z0 in (-1,1):
                    box((0,-depth+.063,.009*z0),(w0,.004,.003),rice)
                if i==count//2:
                    for z0 in (-.011,.011):
                        for yy in [.3,.45]:box((0,-depth*yy,z0),(depth*.45,.021,.003),iv)
                        box((0,-depth*.597,z0),(.022,depth*.30,.003),iv)
def roof():
    # Ridge is parallel to the arrival platform.
    with batch('02 Roof'):
        with at((-2.4,0,-1.8)):
            for side in [0,180]:
                with at(y=side):
                    sl=np.hypot(5.02,1.61)
                    with at((0,3.861,2.51),x=degrees(atan2(1.61,5.02))):
                        board(O,(11.97,.144,sl),bark)
                        box((0,.078,0),(12.02,.072,sl+.04),pine)
                        for i in range(41):
                            x=(i-20)*.298
                            box((x,.116,0),(.043,.062,sl+.04),shade('545a65'))
                            pipe((x,.105,sl/2-.02),(x,.105,sl/2+.071),.046,jade,n=8,cap=True)
                        for i in range(13):
                            board(((i-6)*.941,-.105,0),(.098,.115,sl),nut)
                        for i in (-1,1):
                            box((i*5.985,.018,0),(.094,.282,sl+.088),jade)
                            box((i*6.04,.039,0),(.027,.076,sl+.11),gold)
                        board((0,0,sl/2),(12.09,.217,.122),jade)
                        box((0,-.048,sl/2+.07),(12.14,.049,.044),sand)
                    board((0,2.994,4.71),(12.04,.122,.183),nut)
            cylpos=4.711
            pipe((-6.14,cylpos,0),(6.14,cylpos,0),.124,pine,n=12,cap=True)
            for x in (-5.196,5.196):
                pts=[(x,2.95,-4.01),(x,4.68,0),(x,2.95,4.01)]
                mesh(pts,[(0,1,2),(2,1,0)],iv,'Foliage')
                for dx in [-.042,.042]:
                    xx=x+dx
                    for j in [-3,-2,-1,0,1,2,3]:
                        h=1.65-abs(j)*.36
                        board((xx,2.98+h/2,j*.86),(.13,h,.112),nut)
                    board((xx,3.08,0),(.18,.17,8.15),bark)
                    board((xx,3.54,0),(.14,.10,5.537),oak)
            for x in [-4.02,-1.04,1.62,4.01]:
                board((x,3.082,0),(.152,.214,8.33),bark)
                beam((x,3.18,-2.0),(x,4.43,.0),.084,nut)
                beam((x,3.18,2.0),(x,4.43,.0),.084,nut)
                board((x,3.854,0),(.126,1.31,.126),nut)
            board((0,4.495,0),(10.62,.17,.229),bark)
            for dz in [-2.25,2.25]:
                board((0,3.72,dz),(10.68,.136,.141),nut)
            # Tie beams are above reach. Prevent jumping through the ceiling.
            solid((0,3.14,0),(10.45,.14,8.02),'Ceiling')
    with batch('01 Facade'):
        with at((.94,0,2.72),180):
            for side in [-1,1]:
                board((side*1.735,1.49,-.42),(.147,2.98,.147),nut,block='Porch post')
                beam((side*1.735,2.15,-.42),(side*1.735,2.94,.39),.092,oak)
                beam((side*1.735,2.29,-.42),(side*1.16,2.82,-.42),.1,oak)
                lantern((side*1.473,2.37,-.59),1.18)
                cyl((side*1.473,2.76,-.59),.011,.43,iron,n=6)
                board((side*1.735,.14,-.42),(.217,.287,.212),pine)
                for h in (.31,1.81,2.74):board((side*1.735,h,-.42),(.175,.054,.177),gold)
            trim((0,2.848,-.587),3.512,.746,.119,'office',bark,gap=.048)
            for yy in [2.459,3.228]:board((0,yy,-.596),(3.68,.068,.2),oak)
            board((0,3.318,-.37),(3.93,.103,.819),pine)
            box((0,3.377,-.423),(3.988,.068,.901),'6b727e')
            for i in range(16):
                box(((i-7.5)*.245,3.42,-.423),(.028,.038,.913),jade)
            furin((.97,2.44,-.66))
        clothpanels((.94,2.447,2.405),2.49,5,.336,indigo)
        with at((-2.69,2.562,2.397),180):
            trim(O,1.526,.492,.076,'counter',nut,gap=.024)
        # Gable clock on the eastern face
        with at((2.988,3.513,-1.79),-90):
            with at(x=-90):
                cyl(O,.446,.137,ink,n=40)
                cyl((0,.079,0),.409,.029,gold,n=40)
            sign((0,0,-.1),.806,.806,'clock')
            for name,shift,ln,wf,cf in [('Hours',.052,.243,.028,ink),('Minutes',.093,.327,.014,ink),('Seconds',.114,.347,.006,red)]:
                offset={'Hours':0,'Minutes':.007,'Seconds':.014}[name]
                with batch('Clock '+name):
                    pt=V(0,0,-.108-offset)
                    meta.setdefault('hands',[]).append(dict(n='Clock '+name,p=w(pt).tolist(),y=yaw()))
                    box(pt+Y*(ln-shift)*.5,(wf,ln+shift,.004),cf,bake=False)
            orb((0,0,-.124),(.048,.048,.014),brass,n=14,m=6)
            for i in (-1,1):
                board((i*.926,.002,0),(.572,.047,.122),oak)
                board((i*.85,-.117,0),(.394,.028,.115),gold)
        with at((3.058,2.496,-2.47),-90):trim(O,2.218,.55,.08,'train',oak,gap=.024)
        for z in [-3.823,-1.048]:
            beam((2.81,2.14,z),(3.34,2.92,z),.088,nut)
            pipe((3.272,2.956,z),(3.272,2.573,z),.013,char)
            lantern((3.272,2.34,z),1.08)
        with at((2.834,1.358,.956),-90):
            trim((0,0,-.086),.921,.762,.051,1,nut,'Art')
        with at((2.862,1.392,-4.59),-90):
            trim(O,.88,.942,.06,'timetable',bark,gap=.034)
def shell():
    with batch('01 Facade'):
        box((-2.4,-.085,-1.8),(10.54,.17,8.166),nut,'Wood')
        for i in range(37):
            board((-2.4,.011,2.19-(i+.5)*.216),(10.39,.031,.2148),shade(plank,.12),skip='dlr')
        solid((-2.4,-.037,-1.8),(10.46,.124,8.09),'Floor')
        posts=set()
        for x1,x2,hole in [(-7.6,-5.04,False),(-5.04,-2.74,False),(-2.74,-.54,False),(-.54,2.417,True),(2.417,2.8,False)]:
            with at(((x1+x2)/2,0,2.2)):framewall(x2-x1,hole,sill=.572,grids=1 if x2-x1<1 else 2,posts=posts)
        for z1,z2,hole in [(-5.8,-3.775,False),(-3.775,-1.16,True),(-1.16,.24,False),(.24,2.2,False)]:
            with at((2.8,0,(z1+z2)/2),90):framewall(z2-z1,hole,sill=.7,grids=2,posts=posts)
        for z1,z2 in [(-5.8,-2.084),(-2.084,2.2)]:
            with at((-7.6,0,(z1+z2)/2),-90):framewall(z2-z1,False,sill=.58,grids=3,posts=posts)
        assert len(posts)==12
        box((-2.4,1.507,-5.8),(10.533,3.05,.162),rice,block='South wall')
        for i in range(17):
            board((-2.4,.086+i*.171,-5.894),(10.43,.165,.092),shade(teal if i<6 else rice))
        for x in [-7.59,-5.86,-4.14,-2.18,-.66,2.73]:
            board((x,1.525,-5.781),(.114,3.05,.255),nut)
        for yy in [.118,.907,2.694]:
            board((-2.4,yy,-5.689),(10.492,.124,.083),nut)
        from muslin import window
        window((-4.024,2.43,1.85),0,4.866,2.113,'TeaSash','开合茶室窗帘 · Curtains',0)
        for xx in [-7.1,-3.95,-1.03]:pot((xx,.613,2.079),.5,teal,True)
        roof()
def controls(p,y=180):
    # One portable local controller. Only its brass handle is a pickup.
    from amenities import pivot
    with at(p,y):
        with pivot('Handset',O):
            arch(O,(.463,.343,.042),.028,nut,'Wood',axis='z',n=7)
            arch((0,0,-.022),(.449,.329,.012),.022,pine,axis='z',n=6)
            sign((-.079,.111,-.0286),.237,.059,'s_header')
            # Music has a separate local mute, reachable in either room.
            arch((.129,.112,-.035),(.155,.061,.021),.011,brass,axis='z',n=5)
            sign((.122,.112,-.0463),.126,.046,'m_radio')
            meta['buttons'].append(dict(p=w((.129,.112,-.05)).tolist(),y=yaw(),index=6,d=[.154,.062,.023]))
            with pivot('LED6',O):
                orb((.195,.112,-.047),(.01,.01,.006),'acffbe','Glow',n=12,m=6)
            pts=[(-.109,.16,0),(-.109,.208,0),(-.101,.222,0),(-.09,.228,0),
                (.09,.228,0),(.101,.222,0),(.109,.208,0),(.109,.16,0)]
            cord(pts,.009,gold,'Glaze',n=10)
            pipe((-.084,.228,0),(.084,.228,0),.014,oak,'Wood',18,cap=True)
            for side in (-1,1):
                cyl((.109*side,.17,0),.018,.012,brass,'Glaze',16)
                for a in range(2):
                    orb((side*.208,a*.292-.146,-.03),(.008,.008,.004),gold,'Glaze',10,4)
            meta['remote']=dict(n='Handset',p=w(O).tolist(),y=yaw(),d=[.398,.068,.067])
            for pos,i in enumerate((4,5,0,1,2,3)):
                x=.137*((pos%3)-1)
                yy=.017 if pos<3 else -.092
                arch((x,yy,-.032),(.131,.093,.021),.009,brass,axis='z',n=3)
                if i==2:
                    for area in ('Lobby','Room'):
                        with pivot(area+' label',O):
                            sign((x,yy,-.0434),.126,.082,'s_'+area.lower())
                else:sign((x,yy,-.0434),.126,.082,'key'+str(i))
                meta['buttons'].append(dict(p=w((x,yy,-.047)).tolist(),y=yaw(),index=i,d=[.133,.099,.022]))
                if i!=3:
                    with pivot('LED'+str(i),O):
                        orb((x+.049,yy-.027,-.045),(.01,.01,.006),'ff9b40' if pos<3 else '76c5ff','Glow',n=10,m=6)
        with batch('06 Switchboard'):
            arch((0,0,.063),(.527,.477,.049),.029,nut,'Wood',axis='z')
            arch((0,.012,.038),(.493,.43,.018),.026,jade,axis='z')
            for side in (-1,1):
                arch((side*.158,-.184,.001),(.072,.023,.107),.008,brass,'Glaze')
        recall((0,-.291,.02),0)
def recall(p,index):
    with batch('06 Switchboard'),at(p):
        arch(O,(.312,.079,.033),.016,brass,'Glaze',axis='z')
        sign((0,0,-.0175),.296,.062,'s_hook')
        meta.setdefault('docks',[]).append(dict(n='Call panel '+str(index),p=w((0,0,-.024)).tolist(),y=yaw(),index=index,d=[.315,.087,.035]))
def mirror():
    with batch('06 Switchboard'):
        with at((.968,1.35,-5.526),180):
            board(O,(3.258,2.535,.103),pine)
            for y in [-1.24,1.246]:
                board((0,y,-.079),(3.39,.118,.156),oak)
                box((0,y*.942,-.081),(3.288,.021,.07),gold)
            for i in [-1,1]:
                board((1.587*i,0,-.079),(.112,2.443,.141),oak)
                box((1.52*i,0,-.072),(.018,2.399,.07),gold)
            # Real SDK mirror overlays a gallery of four postcards when enabled.
            for i in range(4):
                with at(((i-1.5)*.726,.067,-.067),0,0,r(-5,5)):
                    trim(O,.677,.764,.03,i,iv,'Art',.04)
                    box((0,.385,-.029),(.116,.063,.012),sand)
            sign((0,-.728,-.059),1.204,.274,'ticket')
            sign((0,.793,-.059),1.336,.301,'train')
            solid((0,0,.001),(3.29,2.532,.13),'Mirror backing')
        meta['mirror']=dict(p=[.968,1.35,-5.384],y=180.,d=[3.02,2.33])
    controls((-1.495,1.387,-5.426))
def sleep():
    with batch('04 Sleeping alcove'):
        # Corner screens, two open views of the water and a low soft bed.
        box((-5.86,1.53,-1.096),(3.515,3.035,.122),rice,block='Reading screen')
        for x in (-7.52,-6.23,-5.185,-4.107):
            board((x,1.523,-1.096),(.113,3.05,.18),nut)
        for y in (.195,1.05,2.6):
            board((-5.86,y,-1.096),(3.56,.127,.187),nut)
        for z,w0 in [(-5.34,.92),(-1.769,1.34)]:
            box((-4.116,1.515,z),(.125,3.027,w0),rice,block='Bed screen')
            for side in (-1,1):board((-4.116,1.55,z+w0*side*.5),(.193,3.11,.139),nut)
            for y in (.125,.825,2.5):board((-4.116,y,z),(.165,.112,w0),nut)
        board((-4.116,2.715,-3.659),(.189,.592,2.49),nut)
        with at((-3.997,2.626,-3.671),-90):trim(O,1.726,.388,.066,'pillow',oak,gap=.022)
        for z in (-2.559,-4.774):
            with at((-4.067,2.445,z),-90):
                drape(O,.235,2.249,'d9c89e',.41)
        box((-5.841,.041,-3.423),(3.341,.036,4.315),sand,'Linen')
        for j in range(4):
            box((-5.84,.065,-5.019+j*1.062),(3.34,.008,.051),jade)
        for i,x in enumerate((-6.77,-5.399)):
            c=('9c836b','c87558')[i]
            z=-3.918
            soft((x,.132,z),(1.274,.182,2.746),iv,n=24,m=12,exp=.29)
            soft((x,.223,z-.209),(1.249,.14,2.31),rice,n=22,m=10,exp=.31)
            bedding(x,z,i)
            solid((x,.113,z),(1.271,.228,2.666),'Futon')
            solid((x,.255,z-.92),(1.249,.076,.457),'Pillow rest')
            solid((x,.301,z+.4),(1.264,.153,1.902),'Duvet')
        board((-5.836,.314,-5.437),(3.272,.575,.284),oak,block='Headboard')
        for x in [-7.15,-4.606]:
            lantern((x,.772,-5.431),.77)
            meta['comfort'].append(dict(n='Lamp '+str(x),index=2,p=[x,.78,-5.431],d=[.28,.34,.275],y=0,
                label='床头灯 · 调暗 / 关灯 / 点亮'))
        frame((-5.872,1.633,-5.637),180,3,.966)
        from muslin import window
        window((-7.25,2.43,-3.721),-90,2.956,1.894,'WestSash','开合卧室窗帘 · Curtains',1)
        bunting((-7.04,2.498,-5.488),(-4.325,2.487,-5.502),.329,9)
        bunting((-7.04,2.477,-1.373),(-7.04,2.498,-5.488),.313,10)
        for z in (-1.943,-4.812):
            furin((-6.91,2.382,z))
        # Small bedside table and a folded throw
        board((-7.191,.229,-1.667),(.524,.416,.681),plank,block='Night stand')
        board((-7.191,.452,-1.667),(.608,.065,.721),ash)
        lamp0=(-7.217,.594,-1.682)
        lantern(lamp0,.73)
        letters((-7.087,.489,-1.473),0,3)
        # The bedroom print conceals a second, room-specific VRChat mirror.
        with at((-5.827,1.464,-1.231)):
            board(O,(2.637,1.824,.063),nut)
            arch((0,0,-.043),(2.519,1.719,.042),.022,rice,'Linen',axis='z')
            face((0,0,-.065),X*2.392,Y*1.595,white,'Moonrise',UV,bake=False)
            for side in (-1,1):
                board((side*1.275,0,-.067),(.077,1.819,.071),oak)
                board((0,side*.867,-.067),(2.635,.081,.071),oak)
                box((side*1.232,0,-.071),(.012,1.659,.013),gold)
                box((0,side*.822,-.071),(2.46,.012,.013),gold)
            meta['roomMirror']=dict(p=w((0,0,-.092)).tolist(),y=yaw(),d=[2.459,1.643])
            recall((1.016,-.972,-.041),1)
def pickup(p,y,size,name,fn,coat,label):
    with batch('Hold '+name),at(p,y):
        fn()
        meta['pickups'].append(dict(n='Hold '+name,p=w((0,size[1]*.5,0)).tolist(),d=list(size),y=yaw(),label=label))
def tea():
    with batch('03 Tea lounge'):
        # Four upholstered stools around the cedar table.
        with at((-2.63,.028,.135)):
            arch((0,.014,0),(3.39,.025,3.263),.32,'765845','Linen')
            arch((0,.029,0),(3.261,.009,3.133),.294,rice,'Linen')
            arch((0,.037,0),(3.2,.012,3.068),.292,'b38d7b','Linen')
            for a in range(4):
                with at(y=a*90):
                    # A continuous inset weave. The ottoman feet now sit on cloth.
                    for _ in range(60):rnd.random()
                    for z,half in ((1.448,1.184),(1.471,1.15)):
                        extent=half+(.08 if not a%2 else 0)
                        face((0,.04365,z),X*extent*2,Z*.0072,'cba583','Linen',UV,bake=False)
                    with at((0,.043,-1.067)):
                        arch((0,.105,0),(.726,.194,.63),.095,nut,'Wood')
                        soft((0,.249,0),(.826,.192,.694),'b35440' if a%2 else 'e1bc7d',n=28,m=13)
                        soft((0,.234,0),(.83,.025,.699),rice,n=28,m=7,exp=.39)
                        solid((0,.15,0),(.765,.30,.628),'Zabuton')
                        seat((0,.354,0),'Relax · お茶',(.794,.058,0),.68)
            for a in range(4):
                with at(y=45+90*a):
                    beam((.423,.041,0),(.33,.528,0),.093,nut)
            cyl((0,.511,0),.607,.103,nut,'Wood',32)
            lathe(O,[(.635,.549),(.698,.55),(.717,.556),(.724,.569),(.724,.612),(.715,.627),(.702,.630),(.673,.630)],oak,'Wood',72)
            disk((0,.549,0),.693,nut,'Wood',64,flip=True)
            torus((0,.630,0),.695,.0036,gold,n=64,h=5)
            disk((0,.631,0),.676,ash,'Wood',72,bake=True)
            # A central box with narrow support strips under the round tabletop.
            solid((0,.316,0),(1.023,.632,1.023),'Tea table')
            for i in range(4):
                with at(y=i*90):
                    solid((0,.589,.559),(.801,.084,.10),'Table edge')
                    solid((0,.589,.645),(.491,.084,.075),'Table edge')
            arch((0,.648,0),(.564,.032,.455),.064,brick)
            arch((0,.666,0),(.531,.012,.421),.054,bark)
            teapot((-.073,.672,.044))
            wagashi((.137,.673,-.013))
            letters((.348,.635,.297),-24,2)
            for j,xx in enumerate([-.479,.479]):
                saucer((xx,.632,-.052),j==0)
                pickup((xx,.645,-.052),[158,-32][j],(.111,.113,.111),['Umi','Sora'][j],lambda:mug(O,indigo if j==0 else porcelain,j==0),None,['蓝瓷杯 · Tea','白瓷杯 · Tea'][j])
            with at((.356,.654,-.339),y=-12,x=69):
                trim(O,.205,.083,.007,'s_tea',nut,gap=.003)
            journal((.015,.632,-.431),-3)
            with at((-.333,.632,-.327),y=8):
                arch((0,.007,0),(.171,.014,.057),.008,nut,'Wood',n=3)
                with at((0,.0146,0),x=90):sign(O,.165,.0475,'reading')
            # A folded cotton napkin and dessert pick sit behind the tea service.
            for j in range(2):
                with at((-.301,.635+.004*j,.301),-27+j*3):
                    arch(O,(.176,.004,.166),.008,iv if j else blue,'Linen')
                    for k in (0,1):face((.062+k*.008,.0027,0),X*.003,Z*.161,cobalt,'Linen')
            solid((.015,.648,-.431),(.396,.034,.259),'Open book')
            solid((0,.716,0),(.55,.171,.432),'Tea service')
        # Café counter, pigeonholes, stationery and island keeper.
        board((-5.747,.455,-.595),(3.091,.872,.707),nut,block='Counter')
        for j in range(19):
            board((-7.173+.158*j,.403,-.228),(.151,.716,.043),shade('854e31',.13))
        for h in [.136,.739]:
            board((-5.75,h,-.205),(3.073,.063,.074),oak)
        board((-5.75,.899,-.6),(3.218,.104,.89),ash)
        solid((-5.75,.915,-.6),(3.215,.072,.89),'Countertop')
        from mailroom import sorting_case
        sorting_case()
        letters((-6.172,.959,-.419),5,6)
        calico((-5.53,.958,-.48),180)
        solid((-5.52,1.075,-.48),(.564,.216,.34),'Cat')
        fanpos=(-7.005,.958,-.393)
        with at(fanpos,146):fan(O)
        with at((-4.543,1.237,-.393),164,13):trim(O,.405,.527,.034,'serving',nut,gap=.017)
        pot((-6.561,.96,-.481),.506,red,True)
        pickup((-4.973,.969,-.341),-33,(.124,.232,.13),'Melon float',lambda:cream_soda(O),None,'メロンソーダ')
        solid((-6.172,.975,-.419),(.211,.034,.139),'Envelope stack')
        pickup((-6.172,.998,-.419),-9,(.222,.013,.141),'Summer letter',lambda:letters(O,0,2),None,'夏の手紙')
        # Tall bookshelf, open toward the main aisle
        with at((-3.521,0,-1.755),-90):
            board((0,1.244,0),(1.071,2.345,.302),nut,block='Bookcase')
            for i in range(6):
                u=.156+i*.374
                board((0,u,-.169),(1.093,.045,.238),ash)
                if i==5:continue
                for k in range(13):
                    ind=i*13+k
                    xx=-.437+k*.0725
                    height=.243+.034*(.5+.5*cos(ind*1.692))+.009*(ind%3)
                    thick=height*.206+.002
                    with at((xx,u+.023,-.224-.012*cos(1.98*ind)),z=[0,-1,1,0,0][ind%5]):
                        book(O,standing=True,thick=thick,index=ind,height=height)
                for end in [-1,1]:
                    with at((.4785*end,u+.128,-.217)):
                        board(O,(.012,.211,.17),oak)
                        box((0,-.082,0),(.015,.036,.18),gold)
            for j in [-1,1]:board((j*.509,1.169,-.146),(.047,2.324,.309),plank)
            letters((0,2.059,-.219),8,5)
            trim((.129,2.247,-.166),.655,.116,.033,'library',nut,gap=.008)
            pot((-.317,2.064,-.168),.504,teal)
        with at((-3.018,0,-5.364),180):
            board((0,.382,0),(1.45,.732,.479),jade,block='Chest')
            board((0,.782,0),(1.53,.086,.59),ash)
            solid((0,.794,0),(1.53,.062,.59),'Chest top')
            for i in range(3):
                for j in range(2):
                    x=(j-.5)*.69;y=.198+i*.208
                    board((x,y,-.253),(.669,.193,.038),'955834')
                    box((x,y,-.299),(.156,.036,.063),gold)
            frame((0,1.725,.256),0,0,.958)
            pot((.426,.832,.007),1,iv,True)
            for j in range(3):book((-.376,.828+.048*j,-.06),r(-12,12),col=choice([red,teal,iv]),art=True,thick=.048,index=j)
            pickup((-.028,.838,-.043),16,(.122,.234,.125),'Peach float',lambda:cream_soda(O,'ee9089'),None,'桃ソーダ')
        for p,h,s in [((-2.63,2.206,.135),1.54,1.14),((.993,2.489,-2.405),.61,.95),((-5.922,2.34,.06),1.378,.92),((-2.62,2.277,-4.868),1.012,.75)]:
            pendant(p,h,s)
        furin((-2.381,2.434,1.482))
        bunting((-7.293,2.734,1.626),(-.608,2.743,1.665),.393,16)
        # Display rail for the four souvenir prints
        bunting((-7.247,2.624,-.679),(-4.407,2.624,-.654),.165,7,False)
def build_house():
    shell()
    mirror()
    sleep()
    tea()
