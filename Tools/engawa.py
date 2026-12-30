"""Summer at the inn. Extra joinery, sewn seams and the bedside still life.

All objects use the existing materials and world-space batches. Call engawa()
after the main house has been assembled, before the static lighting pass.
"""
from props import *


def _fit_fabric():
    # Match only uncharted soft undersides by their stock size and placement.
    # Colours can be changed freely in house.py and linen.py.
    for part in groups.get(('04 Sleeping alcove', 'Linen'), ()):
        if part.p.shape != (275, 3):
            continue
        span = np.ptp(part.p, axis=0)
        center = part.p.min(axis=0) + span * .5
        if (np.allclose(span, (1.281, .162, 1.89), atol=.0001)
                and np.allclose(center[1:], (.236, -3.508), atol=.0001)):
            # The quilt has gathered sides. Recess the padding at the edges,
            # preserving loft in the middle and the bed's collision profile.
            scale = V(.943, .907, .948)
            part.p = (part.p-center)*scale + center - .009*Y
            part.n = unit(part.n/scale)

    # Close the narrow shadow gap under the wavy hem. Use the edge of the
    # generated sheet itself, tucking the return just under the top mattress.
    with batch('04 Sleeping alcove'):
        for sheet in groups.get(('04 Sleeping alcove','Quilt'), ()):
            if sheet.p.shape != (38*48,3):
                continue
            grid = sheet.p.reshape(48,38,3)
            edge = np.vstack([grid[0],grid[1:,-1],grid[-1,-2::-1],grid[-2::-1,0]])
            mid = edge.mean(axis=0)
            lower = mid + (edge-mid)*V(.937,0,.952)
            lower[:,1] = np.minimum(.186,edge[:,1]-.035)
            count = len(edge)
            faces = []
            for k in range(count):
                nxt = (k+1)%count
                faces.extend([(k,nxt,k+count),(nxt,nxt+count,k+count)])
            ns = unit(np.cross(np.roll(edge,-1,axis=0)-np.roll(edge,1,axis=0),lower-edge))
            mesh(np.vstack([edge,lower]), faces, sheet.c*.79, 'Linen', n=np.vstack([ns,ns]))

    # The visible seam of a zabuton belongs on the *actual* cushion edge.
    # Take the mean of the equator's two adjacent rings of the same soft
    # mesh. This follows the four rounded corners without broken white dashes.
    linen = groups.get(('03 Tea lounge', 'Linen'), [])
    cushions = {}
    for obj in linen:
        if obj.p.shape != (406, 3):
            continue
        span = np.ptp(obj.p, axis=0)
        center = obj.p.min(axis=0) + span * .5
        if abs(center[1]-.320)<.001 and np.allclose(np.sort(span), (.192,.692,.824), atol=.002):
            cushions[tuple(np.round(center[[0,2]], 3))] = obj
    with batch('03 Tea lounge'):
        for liner in tuple(linen):
            if liner.p.shape != (232, 3):
                continue
            span = np.ptp(liner.p, axis=0)
            center = liner.p.min(axis=0) + span * .5
            cushion = cushions.get(tuple(np.round(center[[0,2]], 3)))
            if (cushion is None or abs(center[1]-.305)>.001
                    or not np.allclose(np.sort(span), (.025,.692,.822), atol=.002)):
                continue
            ring = cushion.p.reshape(14,29,3)[6:8].mean(axis=0)
            linen.remove(liner)
            cord(ring,.0052,'f0dfbf','Linen',n=5)


def _sewn_binding(x, index):
    # Cotton sashiko follows the front fold of the same turned-back coverlet
    # as bedding() in linen.py, in local metres. Make the stitches short
    # enough to leave the weave visible in the gaps.
    with at((x,.392,-4.354),-1.73 if index else 1.17):
        def on_fold(dx, dz):
            y = .052 * max(0,1-abs(dx/.6345)**(2/.53)-abs(dz/.0755)**(2/.53))**(.53/2)
            return V(dx,y+.0012,dz+.108)
        c = 'a55a3e' if index else '9c7956'
        for j in range(-10,11):
            center = j*.051
            for side in (-1,1):
                a = on_fold(center-side*.018,.025)
                b = on_fold(center+side*.018,.049)
                for t in (.0,.61):
                    # Two segments leave a small opening in each crossing.
                    m = (1.-t-.195)*a+(t+.195)*b
                    face(m,side*(b-a)*.39,Z*.0041,c,'Linen',bake=False)
        for dz in (.012,.057):
            cord([on_fold(t,dz) for t in np.linspace(-.543,.543,27)],.00175,c,'Linen',n=4)


def _lamp_socket(x):
    # Match the raised lower hoop of the two existing paper lanterns.
    with at((x,.6015,-5.431)):
        lathe(O,[(.118,0),(.121,.009),(.117,.015),(.096,.019),(.081,.027),
                 (.081,.047),(.102,.051),(.103,.059),(0,.059)],bark,'Wood',20)
        cyl((0,.036,0),.0817,.009,'be8554','Paint',20,cap=False)
        for j in range(8):
            a = tau*j/8
            xx,zz=.1159*cos(a),.1159*sin(a)
            pipe((xx,.072,zz),(xx,.264,zz),.00275,'754130','Paint',n=5)
        for h in (.158,.183):
            cyl((0,h,0),.1157,.003,'ddaf73','Paint',22,cap=False)


def _sash(width, sill, panes):
    # A second timber stile, twin bronze tracks and a thumb catch. Only the
    # meeting rails receive hardware. Do not divide the sea view horizontally.
    for z in (-.087,-.045):
        box((0,sill+.062,z),(width-.161,.005,.006),'a27554',skip='d')
    for j in range(1,panes):
        with at((width*(j/panes-.5),0,0)):
            h=2.035-sill-.061
            board((.019,sill+.061+h*.5,-.058),(.021,h,.012),'885438',skip='b')
            board((-.014,sill+.061+h*.5,-.056),(.031,h,.008),'72402c',skip='b')
            with at((-.002,sill+.547,-.063)):
                box(O,(.043,.091,.008),'614031',skip='b')
                box((0,0,-.006),(.037,.084,.006),'b38961',skip='b')
                for dy in (-.033,.033):
                    pipe((0,dy,-.009),(0,dy,-.012),.004,'e5c69f',n=6,cap=True)
                pipe((0,0,-.009),(0,0,-.022),.012,'593726',n=12,cap=True)
                cord([(0,0,-.023),(.009,-.011,-.027),(.024,-.015,-.029),
                      (.043,-.009,-.028),(.042,.018,-.024)],.0048,'c89661',n=6)
                pipe((0,0,-.022),(0,0,-.03),.007,'ebc295',n=8,cap=True)
                box((.038,.011,-.011),(.027,.024,.022),'86644a',skip='b')


def _joinery():
    with batch('03 Tea lounge'):
        for x0,x1 in [(-7.6,-5.04),(-5.04,-2.74),(-2.74,-.54)]:
            with at(((x0+x1)/2,0,2.2)):
                _sash(x1-x0,.572,2)
        with at((-7.6,0,.058),-90):
            _sash(4.284,.58,3)
    with batch('04 Sleeping alcove'):
        with at((-7.6,0,-3.942),-90):
            _sash(3.716,.58,3)


def _fan_print(points, z0, color):
    # Counter-clockwise or clockwise strokes all face into the room.
    pts = np.asarray([(x,y,z0) for x,y in points])
    idx = [(0,j,j+1) for j in range(1,len(pts)-1)]
    if normal(pts)[2] > 0:
        idx = [(a,c,b) for a,b,c in idx]
    mesh(pts,idx,color,n=-Z)


def _goldfish(c, scale):
    def stroke(points,z,col):
        _fan_print([(x*scale,y*scale) for x,y in points],z,col)
    # Split, swept tail and side fins, seen from above.
    stroke([(-.032,0),(-.051,.024),(-.073,.033),(-.065,.008),(-.051,-.001)],-.0045,c)
    stroke([(-.033,.004),(-.074,-.008),(-.063,-.02),(-.045,-.016)],-.0045,c)
    for sign0 in (-1,1):
        stroke([(.015,.01*sign0),(.005,.034*sign0),(-.01,.037*sign0),(-.004,.009*sign0)],-.0046,c)
    stroke([(-.046,.0),(-.019,-.013),(.005,-.021),(.027,-.019),(.038,-.01),
            (.041,0),(.036,.012),(.023,.02),(.006,.021),(-.02,.012)],-.0052,c)
    stroke([(-.024,.003),(-.004,-.005),(.004,.0005),(-.013,.005)],-.0056,'e9a561')
    for s in (-1,1):
        with at((.024*scale,s*.014*scale,-.006),x=-90):
            disk(O,.0036*scale,rice,sides=9)
            disk(Y*.00045,.0024*scale,ebony,sides=8)


def _uchiwa():
    # Handcrafted bamboo uchiwa. A short loop hangs on a wooden wall peg.
    name='Hold Goldfish fan'
    with batch(name),at((-4.913,1.671,-5.645),180,0,-12):
        meta['pickups'].append(dict(n=name,p=w((0,-.071,0)).tolist(),d=[.418,.683,.041],y=180,label='拿起金鱼团扇 · Fan'))
        # The reverse of the fan is visible once lifted off the peg.
        diskBack=[(.217*cos(a)*(1+.133*sin(a)),.184*sin(a)+.011,.001) for a in np.linspace(0,tau,48,endpoint=False)]
        mesh([(0,0,.001)]+diskBack,[(0,j+1,(j+1)%48+1) for j in range(48)],'f1d7ac','Linen',n=Z)
        for a in np.linspace(.14,pi-.14,12):
            cord([(0,-.18,.003),(.11*cos(a),.005,.003),(.186*cos(a),.161*sin(a),.003)],.0012,'be8443','Wood',4)
        def edge(a,f=1.):
            return V(f*.217*cos(a)*(1+.133*sin(a)),f*.184*sin(a)+.011,0)
        rim = [edge(j*tau/48) for j in range(48)]
        mesh([O]+rim,[(0,(j+1)%48+1,j+1) for j in range(48)],'f7e4b7','Linen',n=-Z)
        cord(rim+[rim[0]],.0047,'a56837','Wood',5)
        cord([edge(j*tau/48,.951)-Z*.0014 for j in range(49)],.002,'c89054','Paint',4)
        for j in range(21):
            a = -.61 + j*(pi+1.22)/20
            start = V((10-j)*.0019,-.196,-.0007)
            tip = edge(a,.943)-Z*.0007
            mid = (tip*.48 + start*.52) + V(.0005*(10-j),0,0)
            cord([start,mid,tip],.00072,'e4c692','Paint',4)
        # Bamboo spine, bound grip, two fish and their small ripples.
        pipe((0,-.424,0),(0,-.171,0),.012,'ce8c4a','Wood',10,.015,True)
        for k in range(4):
            cyl((0,-.213-k*.009,0),.0154,.006,'844229',n=10,cap=False)
        with at((-.061,.042,0),z=32):
            _goldfish('db4429',1.34)
        with at((.056,-.047,0),z=-141):
            _goldfish('60483e',1.08)
        for x,y,r0 in [(.015,.106,.013),(.044,.12,.007),(.058,.138,.004),
                       (-.032,-.097,.006),(-.016,-.087,.009)]:
            with at((x,y,-.003),x=90):
                torus(O,r0,.00118,'9a6742',n=12,h=4)
        for j in range(3):
            cord([(.077+k*.014,.064+j*.011+.005*sin(1.143*k+j*.6),-.0026)
                  for k in range(7)],.0014,'a08155','Paint',4)
        with at((.139,-.056,-.003),z=-7):
            face(O,X*.03,Y*.031,'c4432b')
            for d in (.007,.001):
                face((0,d,-.0007),X*.02,Y*.0025,iv)
            face((0,-.005,-.0007),X*.003,Y*.012,iv)
        cord([(-.084,.169,.001),(0,.286,.016),(.084,.169,.001)],.0029,'86532f',n=5)
    with at((-4.913,1.671,-5.645),180,0,-12):
        pipe((0,.286,.086),(0,.286,-.002),.013,nut,'Wood',10,cap=True)
        pipe((0,.286,.006),(0,.286,-.004),.018,'ad7942',n=12,cap=True)


def _lantern_husk(pt, s, warm):
    # Hozuki seed pods have five lobes tapering to one point. The pale
    # shoulders and raised ribs are geometry, visible from all angles.
    with at(pt,y=29*s,x=-9*s,z=12*s):
        pts=[]; colors=[]; idx=[]; normals=[]
        for j,(r0,h,c) in enumerate([(.001,-.067,'b84220'),(.024,-.048,'d94c1c'),
                                    (.033,-.027,warm),(.026,-.011,'fa8231'),(.005,0,'db972e')]):
            for i in range(10):
                a=tau*i/10.
                radius=r0*(1 if i%2 else .875)
                pts.append((s*radius*cos(a),s*h,s*radius*sin(a)))
                colors.append(rgb(c)*(1. if i%2 else .862))
                normals.append(norm(V(cos(a),.58*(j-2),sin(a))))
                if j:
                    t0=(j-1)*10+i
                    t1=(j-1)*10+(i+1)%10
                    idx.extend([(t0,t0+10,t1),(t1,t0+10,t1+10)])
        mesh(pts,idx,np.asarray(colors),n=normals)
        disk(O,s*.0058,'ae6f36',sides=7)
        disk((0,-s*.067,0),s*.0013,'b84220',sides=5,flip=True)
        for i in range(1,10,2):
            cord([pts[i+j*10] for j in range(5)],.00085*s,'fab15b',n=4)


def _sprig():
    with at((-6.566,.6015,-5.439),180):
        lathe(O,[(.046,0),(.051,.005),(.052,.012),(.059,.026),(.062,.053),
                 (.058,.08),(.049,.098),(.021,.116),(.016,.137),(.017,.153),
                 (.02,.157),(.018,.162),(.013,.162),(.012,.143)],'f6e2b7',sides=22)
        disk((0,.144,0),.0128,ebony,sides=18)
        for y,r0 in [(.018,.056),(.0215,.0576),(.152,.0176)]:
            cyl((0,y,0),r0,.0023,'9c5638',n=22,cap=False)
        nodes=[V(0,.143,0),V(.008,.217,.001),V(-.008,.29,-.008),
               V(-.035,.36,-.003),V(-.028,.422,.017),V(-.057,.479,.036)]
        cord(nodes,.003,'776331',n=6)
        for j,dx in enumerate([.08,-.097,.078,-.061]):
            root=nodes[j+1]; u=root+V(dx,.036,-.026)
            cord([root,root+V(dx*.63,.053,-.009),u],.002,'82783b',n=5)
            _lantern_husk(u,[.9,1.03,.845,.72][j],['ee5b15','fc6a1d'][j%2])
            with at(root,19-30*j,z=16):
                d=-1 if dx>0 else 1
                pts=[O,(.053*d,.017,.026),(.038*d,.018,-.018),(.049*d,.024,.006),
                     (.092*d,.027,.004)]
                faces=[(0,1,3),(0,3,2),(3,1,4),(2,3,4)]
                for up,colour in [(1,'82863e'),(-1,'63642e')]:
                    tris=faces if up*d>0 else [(a,c,b) for a,b,c in faces]
                    mesh(pts,tris,colour,n=norm(V(-.39*d,1,.12))*up)
                cord([O,pts[3],pts[4]],.001,'beb052',n=4)


def _spectacles():
    # The tortoiseshell frame rests face-up. The two folded temples
    # overlap under the lenses at different heights.
    with at((.005,.0135,-.063),-13):
        for sign0 in (-1,1):
            x=.033*sign0
            ring=[(x+.0275*cos(t),.0012*sin(t),.0247*sin(t))
                  for t in np.linspace(0,tau,31)]
            cord(ring,.0019,'69372a',n=6)
            disk((x,0,0),.0267,white,'Glass',sides=30,ell=.884)
            pipe((x+sign0*.025,.0002,.008),(x+sign0*.032,.0002,.008),
                 .0026,'b88044',n=8)
            cyl((x+sign0*.032,0,.008),.0023,.005,'c39665',n=8)
            y=-.0096+.0023*sign0
            cord([(.065*sign0,0,.008),(.062*sign0,y,.008),(.018*sign0,y,.006),
                  (-.018*sign0,y,.002),(-.047*sign0,y,-.009)],.00145,'94542e',n=6)
            cord([(-.017*sign0,y,.002),(-.043*sign0,y,-.005),
                  (-.057*sign0,y,-.012),(-.064*sign0,y,-.013)],.0021,'572a1d',n=6)
            orb((.0085*sign0,-.0013,-.008),(.004,.005,.011),'dbc599',n=7,m=4)
        cord([(-.008,0,.007),(-.005,.003,.007),(0,.005,.008),
              (.005,.003,.007),(.008,0,.007)],.00165,'bd8649',n=6)


def _bedside():
    for x in (-7.15,-4.606):
        _lamp_socket(x)
    for i,x in enumerate((-6.77,-5.399)):
        _sewn_binding(x,i)
    _uchiwa()
    _sprig()
    # A little brass strip catches the light underneath the wooden shelf.
    board((-5.836,.575,-5.288),(3.244,.039,.021),'613822',skip='f')
    box((-5.836,.586,-5.276),(3.205,.004,.005),'b68144',skip='f')
    for xx in [-7.127,-6.584,-6.041,-5.498,-4.955]:
        board((xx,.361,-5.294),(.009,.383,.007),bark,skip='f')
    # Two books share the existing Bindery batch with the library; their
    # covers, the small ticket bookmark and the white page edges are all 3D.
    with at((-6.209,.6015,-5.438),177):
        with batch('03 Tea lounge'):
            book(O,3,col='713528',thick=.037,art=True,index=2)
            book((.011,.037,0),0,col='435482',thick=.031,art=True,index=3)
        box((-.038,.052,-.126),(.011,.001,.058),'c13a28','Linen')
        box((-.038,.052,-.155),(.014,.003,.004),brass)
        with at((.011,.0688,0)):
            _spectacles()
    with at((-5.865,.602,-5.44),165):
        # A heavy rag-paper postcard, pen and a narrow one-way ticket.
        arch((0,.002,0),(.198,.004,.136),.005,'f6e8ce',n=2)
        with at((0,.0045,0),x=90):
            sign(O,.194,.129,'airmail')
        with at((-.031,.006,-.059),16,90):
            sign(O,.157,.0357,'ticket')
        with at((-.022,.006,.092),y=-6):
            pipe((-.083,0,0),(.045,0,0),.0048,'5a352a',n=9,cap=True)
            pipe((.024,0,0),(.076,0,0),.0057,'a7492b',n=9,cap=True)
            for xx in [.025,.061,.07]:
                pipe((xx,0,0),(xx+.002,0,0),.0059,gold,n=9)
            cord([(.034,.006,0),(.037,.0074,0),(.065,.0074,0),
                  (.068,.004,0)],.0014,'d3a35e',n=5)
    # Drawers beneath the lamp at the other end of the room.
    with at((-6.928,.229,-1.667),-90):
        for dy in [-.091,.091]:
            board((0,dy,0),(.603,.168,.023),nut,skip='b')
            board((0,dy,-.013),(.567,.134,.014),'af724c',skip='b')
            arch((0,dy,-.024),(.11,.052,.011),.022,'5c4133',axis='z',n=3)
            for side in (-1,1):
                pipe((.034*side,dy,-.032),(.034*side,dy,-.055),
                     .0072,'b58550',n=8,cap=True)
            cord([(.036*cos(a),dy-.029*sin(a),-.05) for a in np.linspace(0,pi,12)],
                 .0037,'c49959',n=6)


def engawa():
    # UV placement in studio.face consumes the shared generator. Confine its
    # random stream to this group, even if another scene is generated later.
    saved=rnd.getstate()
    try:
        rnd.seed(1589)
        _fit_fabric()
        _joinery()
        with batch('04 Sleeping alcove'):
            _bedside()
        cam('123 Before bed',(-6.03,1.176,-4.645),(-6.268,.781,-5.441),56)
        cam('124 Goldfish fan',(-5.22,1.409,-4.766),(-4.979,1.59,-5.642),59,dusk=True)
    finally:
        rnd.setstate(saved)
