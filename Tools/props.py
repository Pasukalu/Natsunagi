from studio import *
# Summer after rain. Paint, ironwork, livery, fabric and wood are independent.
ink='292B33';nav='22252d';char='3c3834';iron='595e64'
jade='4e4740';teal='a6754e';pine='35353a';tt='d8ccb5'
red='d93d24';ver='f14a27';brick='962f22';rust='ae5937'
iv='fff6df';rice='f3e7d4';sand='eacb9d';bone='fffaf6';white='ffffff';gold='dfaa59';brass='b57741'
oak='a96740';ash='d5a46c';nut='75462e';bark='503327';ebony='382a24';plank='b98357'
sky='c4ddfa';violet='8c84ba';pink='e89b9e';blue='4562a2';glass='a9d4ff'
porcelain='fff7ea';cobalt='2b51af';indigo='223765';rail='b82a34'
def shade(c,t=.06):return tint(c,r(1-t,1+t))
def trim(p,w,h,e,key,edge=nut,mat='Ink',gap=.038,k='ffffff'):
    if key in ('s_portal','m_return','s_author'):
        # The enamel lettering is the actual front face. A second full
        # wooden front just 2.4 mm behind it breaks up at track distances.
        centre=np.asarray(p)-Z*(e*.5)
        a,b=w-2*gap,h-2*gap
        _,_,nx,ny=labels[key]
        ratio=(nx-2)/(ny-2)
        a,b=min(a,b*ratio),min(b,a/ratio)
        # Retain the mapping seed of the original panel for adjacent buildings.
        u,v=r(0,1),r(0,1)
        box(p,(w,h,e),edge,'Wood',skip='f')
        def panel(x,y,dx,dy):
            x0=u+(x-dx*.5)*.43;y0=v+(y-dy*.5)*1.35
            face(centre+V(x,y,0),X*dx,Y*dy,edge,'Wood',UVrect(x0,y0,x0+dx*.43,y0+dy*1.35))
        for s in (-1,1):
            panel(s*(w+a)*.25,0,(w-a)*.5,h)
            panel(0,s*(h+b)*.25,a,(h-b)*.5)
        sign(centre,a,b,key,mat,k)
        return
    box(p,(w,h,e),edge,'Wood')
    sign(p-Z*(e*.5+.0024),w-gap*2,h-gap*2,key,mat,k)
    if key in ('train','timetable','office','station','garden','counter','help','local'):
        for side in [-1,1]:
            for up in [-1,1]:
                pt=p+V(side*(w*.5-gap*.55),up*(h*.5-gap*.55),-e*.5-.002)
                orb(pt,(gap*.51,gap*.51,.009),'b5aba2',n=8,m=4)
                with at(pt,z=(35*side+12*up)):
                    face((0,0,-.0048),X*gap*.32,Y*.0017,iron)
        for up in [-1,1]:
            board(p+V(0,up*(h*.5-.004),-e*.5-.004),(w+.012,.012,.014),nut if key!='local' else iron,bake=False)
def halo(p,d,c='ffd89f'):
    face(p,X*d,Y*d,c,'Halo',UV)
def lantern(p,scale=1):
    s=scale
    with at(p):
        cyl((0,0,0),.15*s,.24*s,'fff0d1','Glow',22)
        for y in [-.13,-.095,.095,.13]:
            cyl((0,y*s,0),.158*s,(.035 if abs(y)>.11 else .008)*s,bark,n=22)
        for i in range(4):
            a=i*pi/2+.785
            box((.106*s*cos(a),0,.106*s*sin(a)),(.018*s,.265*s,.018*s),nut)
        cyl((0,.168*s,0),.195*s,.077*s,iron,n=22,rt=.082*s)
        orb((0,.215*s,0),(.064*s,.062*s,.064*s),brass,n=8,m=4)
        from minami import paper_lamp
        paper_lamp(s)
        halo(O,1.2*s)
        lamp((0,-.14*s,0),1.7*s,1.8)
def pendant(p,drop=.7,scale=1):
    s=scale
    with at(p):
        cyl((0,drop/2,0),.012,drop,char,n=6)
        cyl((0,drop,0),.09,.055,bark,n=10)
        cyl((0,.09*s,0),.065*s,.13*s,brass,n=12)
        lathe(O,[(.3*s,-.115*s),(.312*s,-.10*s),(.295*s,-.075*s),(.21*s,-.025*s),(.14*s,.05*s),(.06*s,.065*s)],indigo,sides=40)
        torus((0,-.105*s,0),.306*s,.009*s,gold,n=40,h=6)
        disk((0,-.106*s,0),.30*s,'fff0b7','Glow',sides=40,flip=True)
        orb((0,-.118*s,0),(.17*s,.21*s,.17*s),'fff8e6','Glow',n=18,m=9)
        from minami import pier_lamp
        pier_lamp(s)
        halo((0,-.19*s,0),1.82*s)
        lamp((0,-.26*s,0),3.25*s,1.56)
def bunting(a,b,drop,count,bulbs=True):
    cable(a,b,drop,.009)
    for i in range(1,count+1):
        p=sag(a,b,drop,i/(count+1))
        if bulbs:
            cyl(p-Y*.036,.022,.072,char,n=12)
            cyl(p-Y*.012,.023,.018,'564340',n=12,rt=.015)
            orb(p-Y*.101,(.078,.099,.078),'ffefd6','Glow',18,10)
            for dy in (.048,.059):
                cyl(p-Y*dy,.0235,.005,brass,n=12,cap=False)
            halo(p-Y*.107,.59)
        else:
            with at(p,0,0,r(-12,12)):
                mesh([(-.103,0,0),(0,-.274,.046),(.103,0,0)],[(0,1,2),(2,1,0)],(ver,rice,teal,gold)[i%4],'Paint')
def bench(p,y=0,length=2.18,places=3,color=teal):
    with at(p,y):
        for x in (-length*.38,length*.38):
            for z in (-.196,.196):
                box((x,.205,z),(.075,.41,.07),pine)
                box((x,.055,z),(.098,.076,.09),gold)
            box((x,.375,0),(.086,.075,.58),pine,bevel=.006)
            beam((x,.28,-.205),(x,.91,-.305),.069,pine,'Paint')
            beam((x,.54,-.25),(x,.25,.215),.046,pine,'Paint')
        for i in range(4):
            board((0,.443,-.213+i*.142),(length,.063,.131),shade(ash),bevel=.006)
            for side in (-1,1):
                disk((side*length*.38,.475,-.213+i*.142),.0095,brass,sides=12)
        for i in range(3):
            with at((0,.595+.139*i,-.245-.025*i),0,-10):
                board(O,(length,.127,.052),shade(color),bevel=.006)
                for x in (-length*.38,length*.38):orb((x,0,.027),(.028,.028,.012),sand,n=10,m=5)
        solid((0,.22,0),(length,.45,.526),'Bench')
        solid((0,.672,-.264),(length,.451,.086),'Bench back')
        for j in range(places):
            xx=(j-(places-1)*.5)*length/places
            seat((xx,.48,0),'Sit · 腰かけ',(xx,.07,.84),length/places-.042)
def frame(p,y,key=0,size=.56):
    with at(p,y):
        trim(O,size,size,.048,key,bark,'Art',.037)
        for s in [-1,1]:
            box((s*(size/2-.028),0,-.026),(.008,size-.05,.005),gold)
            box((0,s*(size/2-.028),-.026),(size-.05,.008,.005),gold)
def book(p,y=0,col=jade,standing=False,thick=.04,art=False,index=0,height=.258):
    from heirlooms import volume
    with at(p,y):volume(col,standing,thick,art,index,height)
def letters(p,y=0,n=3,key='airmail'):
    with at(p,y):
        for i in range(n):
            with at((r(-.01,.01),.003+.006*i,r(-.012,.012)),r(-11,11)):
                box(O,(.205,.0058,.134),shade(iv,.026))
                if i==n-1:
                    with at((0,.0032,0),0,90):sign(O,.205,.134,key)
def mug(p,col=bone,hot=True):
    from heirlooms import teacup
    with at(p):teacup(col,hot)
def cream_soda(p,syrup='96c968'):
    from amenities import fizzy
    fizzy(p,syrup)
def teapot(p):
    from heirlooms import kettle
    with at(p):kettle()
def petal(p,sz,col):
    # Curved scalloped petals on a small cup, with a throat and pollen.
    with at(p):
        pts=[];tri=[];cols=[];ns=[]
        for i in range(5):
            m=rot(i*72+3*sin(i*5.),6*sin(i*7.),6*cos(i*4.))
            for j in range(6):
                u=j/5
                for k in range(5):
                    t=k*.5-1
                    width=.216*(.09+.91*sin(pi*u**1.45)**.54) if j<5 else .066
                    z=.035+.512*u-.055*t*t*u-.026*max(0,1-abs(t)*2)*u**5
                    y=.149*u+.072*t*t*sin(pi*u)+.048*sin(pi*u*1.5)+.041*u**4
                    pts.append(m@V(t*width,y,z)*sz)
                    ns.append(m@norm(V(-t*.56,1.,-.29+.31*sin(pi*u))))
                    shade0=rgb(col)*(.82+.22*u+.036*t*t)-V(0,31,64)*(1-u)**3
                    cols.append(np.clip(shade0,0,255))
                    if j and k:
                        v=len(pts)-1
                        tri.extend([(v-6,v-1,v),(v-6,v,v-5)])
        petals=mesh(pts,tri,np.asarray(cols),'Foliage',n=ns)
        petals.surface=np.array([(-4.-j/5,k*.5-1) for i in range(5) for j in range(6) for k in range(5)])
        orb((0,.067*sz,0),(.212*sz,.154*sz,.212*sz),'eda132',n=12,m=6)
        for i in range(7):
            a=i*tau/7
            with at((.087*sz*cos(a),.122*sz,.087*sz*sin(a))):
                orb(O,V(.048,.064,.048)*sz,'ffdc79',n=6,m=3)

def _blade(depth,h,b,i,c):
    # The blade rolls away from its midrib as it arcs out of the pot.
    # Let the centre line lift the shallow leaves clear of the clay rim.
    pts=[];cols=[];ns=[];tri=[]
    lift=depth*(.22+.11*cos(i*2.411))
    for j,t in enumerate((0,.28,.59,.832,1.)):
        z=depth*t**1.48
        y=h*t+lift*sin(t*pi)
        dz=depth*1.48*max(t,.075)**.48
        dy=h+lift*pi*cos(t*pi)
        up=norm(V(0,dz,-dy))
        width=(.062,.64,1.,.746,.012)[j]*b*1.14
        along=V(b*.362*t*sin(i*3.783+t),y,z)
        for side in (-1,0,1):
            rise=side*.317*sin(i*2.471+3.*t)
            pts.append(along+X*width*side+up*width*(rise+.21*abs(side)))
            ns.append(norm(up-X*(rise+.27*side)))
            cols.append(tint(c,(.57+.49*t)*(1.119 if side==0 else 1.)))
        if j:
            for k in (j*3,j*3+1):
                tri.extend(((k-3,k,k+1),(k-3,k+1,k-2)))
    blade=mesh(pts,tri,np.asarray(cols),'Foliage',n=ns)
    blade.surface=np.array([(-2.-a,b) for a in (0.,.28,.59,.832,1.) for b in (-1.,0.,1.)])

def leaves(p,size=1,count=11,flor=False):
    for i in range(count):
        with at(p,i*137.508):
            s=size*r(.79,1.16)
            d=r(.145,.31)*s;h=r(.03,.33)*s
            b=r(.026,.057)*s
            _blade(d,h,b,i,choice(['679044','91ad4d','9ebb56','4a793d']))
            if flor and i%2==0:
                yy=r(.33,.55)*size
                top=V(.022*size*cos(i*.7),yy,d*.688)
                cord([O,top*V(.51,.61,.33),top],.0041*size,'7d9445',n=4)
                with at(top,x=43+17*cos(i*2.47),z=11*sin(i)):
                    petal(O,(.084+.011*sin(i*5.1))*size,choice(['fff1da','fffbf5','ef8e8a']))
def pot(p,s=1,c=rust,flor=False):
    with at(p):
        # One revolved surface, including the slip and raised lip. No nested shells.
        profile=[(0,0),(.089,0),(.097,.001),(.103,.006),(.104,.014),(.104,.019),
                 (.111,.044),(.129,.12),(.14,.172),(.141,.176),(.143,.178),(.145,.19),
                 (.145,.193),(.146,.199),(.152,.201),(.158,.206),(.162,.216),(.163,.23),
                 (.16,.241),(.154,.247),(.145,.248),(.137,.245),(.132,.237),(.128,.222),(.126,.21)]
        rim=lathe(O,[(a*s,h*s) for a,h in profile],c,'Glaze',40)
        rim.c=np.vstack([np.repeat([rgb(iv if 10<=j<=11 else c)*(.78 if j<6 or j>=22 else 1.15 if 15<=j<20 else 1.)],41,axis=0) for j in range(len(profile))])
        disk((0,.234*s,0),.132*s,bark,sides=40)
        if flor or s>.9:
            for i in range(14):
                t=2.39996*i+s*6.7
                u=(.048+.076*sqrt((i+.3)/14))*s
                q=.008+.006*cos(5.194*i)
                orb((u*cos(t),.2344*s,u*sin(t)),V(q,.006,.011)*s,('9c7c5a','704731','a1947d','68442d')[i%4],n=5,m=3)
        with breeze((0,.234*s,0)):leaves((0,.234*s,0),s,11,flor)
def fan(p):
    from amenities import fan as ventilator
    ventilator(p)

def _bell_paint(s,stroke,col,lift=0):
    # Bend the pigment around the blown bulb. Use a narrow raised layer
    # for the goldfish's eye and scales to keep the visible facets apart.
    pts=[];ns=[]
    for x,y in stroke:
        a=x/.073
        radius=.0733+lift-max(-.083-y,0)*.30-max(y+.052,0)*.48
        ns.append((sin(a),0,-cos(a)))
        pts.append(V(sin(a)*radius,y,-cos(a)*radius)*s)
    tri=[(0,i,i+1) for i in range(1,len(pts)-1)]
    if np.dot(normal(pts),ns[0])<0:
        tri=[(i,k,j) for i,j,k in tri]
    mesh(pts,tri,col,n=ns)

def _goldfish_bell(s,c):
    def brush(path,col,lift=0):
        _bell_paint(s,[(x*.001,-.064+y*.001) for x,y in path],col,lift)
    def spot(x,y,r0,col,lift=0):
        brush([(x+r0*cos(i*tau/9),y+r0*sin(i*tau/9)) for i in range(9)],col,lift)
    # Two thin forked tail fins, folded pectorals and a crescent brush mark.
    brush([(-8,1),(-18,9),(-30,11),(-26,6),(-21,3),(-15,0)],c)
    brush([(-8,1),(-17,-5),(-30,-10),(-28,-4),(-24,1),(-17,3)],c)
    brush([(8,4),(3,11),(-5,13),(-4,5)],c)
    brush([(5,-5),(1,-11),(-4,-13),(-4,-6)],c)
    brush([(-14,0),(-5,6),(3,8),(10,7),(15,4),(16,0),(14,-5),(8,-8),(0,-8),(-7,-5)],c,.0005)
    brush([(-10,1),(-3,4),(4,4),(0,2)],'ffd481',.0011)
    spot(10,3,2.55,'fff2cf',.0014)
    spot(10,3,1.5,ink,.0018)
    for x,y,r0 in [(21,4,2.1),(25,10,2.7),(22,16,1.5)]:
        spot(x,y,r0,'d4e9ff')
    for j in (-1,1):
        stroke=[(-21,-18+j*2),(-6,-17+j*2),(9,-20+j*2),(20,-20+j*2)]
        for (x,y),(u,v) in zip(stroke,stroke[1:]):
            brush([(x,y),(u,v),(u,v-1.1),(x,y-1.1)],'82bed6')

def _wish(key,s):
    # Both sides use the original 120 x 446 print. The eyelet is 27 px
    # below the cropped top. The local zero is exactly at this hole so the
    # GPU's rotation never lets go of the stationary brass bead.
    width=.0605*s
    height=width*446/120
    top=27/446
    (u0,v0),(_,v1),(u1,_),_=label_uv(key)
    for side in (-1,1):
        points=[];uv=[];tri=[];ns=[]
        for j,t in enumerate((-top,0,.27,.608,1-top)):
            angle=.249*t*t
            curl=height*.098*t*t
            for k,u in [(-1,u0),(1,u1)]:
                xx=-k*side*width*.5
                points.append((xx*cos(angle),-height*t,curl+xx*sin(angle)+side*.00044))
                uv.append((u,v1+(v0-v1)*(t+top)))
                ns.append(norm(V(-sin(angle),.196*t,cos(angle)))*side)
            if j:
                a=2*j-2
                tri.extend(((a,a+1,a+2),(a+2,a+1,a+3)))
        piece=mesh(points,tri,white,'Chit',uv,ns)
        piece.shade=w(O)
    meta.setdefault('printChecks',[]).append(dict(tag=key,physical=[width,height],pixels=[120,446]))

def furin(p,number=0,drop=.208,scale=1,twist=22):
    # Real blown-glass shell, copper eyelet and calligraphy slip. The
    # wind pivots each slip from its own suspension point in the GPU.
    s=scale
    c=[indigo,red,blue,ver,'754890',blue,ver,brass][number%8]
    large=s>1.35
    with at(p):
        top=w(O)
        if (top[0]<-10 and top[2]<-10.7) or (top[0]<-6.7 and top[2]<-1.4) or (abs(top[0]+2.381)<.01):
            bells=meta.setdefault('touchBells',[])
            bells.append(dict(n='Glass bell '+str(len(bells)+1),p=w((0,-drop-.142*s,0)).tolist(),
                              d=[.208,.384,.214],y=yaw()))
        cyl((0,-drop*.5,0),.0022,drop,ink,n=5,cap=False)
        with at((0,-drop,0),y=twist):
            profile=[(.065,-.109),(.073,-.083),(.073,-.052),(.061,-.027),
                     (.038,-.008),(.016,0),(0,.002)]
            if large:
                profile=[(.065,-.109),(.071,-.095),(.073,-.083),(.074,-.066),
                         (.073,-.052),(.068,-.038),(.061,-.027),(.051,-.017),
                         (.038,-.008),(.016,0),(0,.002)]
            lathe(O,[(a*s,h*s) for a,h in profile],glass,'Glass',36 if large else 16)
            torus((0,-.109*s,0),.065*s,.0026*s,c,n=32 if large else 16,h=4)
            cyl(O,.011*s,.012*s,brass,n=9)
            cyl((0,-.09*s,0),.00164*s,.18*s,gold,n=5,cap=False)
            lathe(O,[(0,-.13*s),(.009*s,-.125*s),(.012*s,-.108*s),
                     (.004*s,-.097*s),(0,-.096*s)],c,sides=12 if large else 7)
            if large:
                with at((0,.013*s,0),x=90):
                    torus(O,.008*s,.0019*s,gold,n=15,h=5)
                for yy in (-.115,-.11):
                    cyl((0,yy*s,0),.0125*s,.002*s,gold,n=16,cap=False)
                torus((0,-.103*s,0),.068*s,.00095*s,'f2ce7f',n=32,h=4)
                orb((0,-.18*s,0),(.0072*s,.008*s,.0072*s),brass,n=10,m=5)
            for k in range(5):
                with at(y=k*72+r(-4,4)):
                    level=-.065+r(-.009,.009)
                    if large and k in (0,2,4):
                        _goldfish_bell(s,('e34725','2b579d','db6331')[k//2])
                    elif (k+number)%2:
                        # A four-pointed glint. Four triangles meet at the centre.
                        for side in (-1,1):
                            _bell_paint(s,[(0,level),(0,level-.013),(.0035*side,level-.003),
                                (.011*side,level),(.0035*side,level+.003),(0,level+.013)],c)
                    else:
                        _bell_paint(s,[(.0074*cos(i*tau/8),level+.0074*sin(i*tau/8)) for i in range(8)],c)
                        _bell_paint(s,[(.0025*cos(i*tau/6),level+.0025*sin(i*tau/6)) for i in range(6)],'ffd885',.0009)
            with at((0,-.18*s,0),x=-8,z=4):
                _wish('wish'+str(number%8),s)
