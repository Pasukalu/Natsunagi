"""Close-range objects. All dimensions in metres. Yaw zero faces the tea-table reader."""
from props import *
import studio

def volume(col,standing,thick,art,index,h):
    if not standing:
        arch((0,thick*.5,0),(.174,thick-.007,.247),.005,rice,n=2)
        for s in (.002,thick-.002):
            arch((0,s,0),(.18,.004,.258),.007,col,n=2)
        with at((-.084,thick*.5,0),x=90):
            cyl(O,thick*.5,.252,col,n=14,ell=.45)
        for j in range(1,6):
            face((0,.003+(thick-.006)*j/6,-.1237),X*.165,Y*.00055,'bd9f7e')
        if art:
            with at((0,thick+.0007,0),0,90):sign(O,.177,.254,'cover'+str(index%4),'Bindery')
        return
    # Linen boards around an inset book block, curved foil-stamped binding
    # and a different printed vertical title on every volume.
    depth=.172+h*.082
    u0,v0,dx,dy=labels['spine'+str(index)]
    cloth=['253957','D5C4AC','8D424A','EDDDBD','526DA2','995D45','DDDDE0','404761','AF835C','8596B6','A84039','EFD7CB','574858']
    col=cloth[(index*7+index//13*3+index//5)%len(cloth)]
    for j in [-1,1]:
        box((j*(thick/2-.0023),h/2,0),(.0046,h,depth),col,skip='d')
    box((0,h/2,.0003),(thick-.008,h-.009,depth-.011),tint(rice,index%4*.028,'855d4f'),skip='dlrf')
    for k in (-1,1):
        face((thick*.121*k,h-.00425,.003),X*.0007,Z*(depth-.014),'c8b091')
    # Lay out the type at its native aspect; exposed cloth borders absorb
    # differences in book width. Arc length is compensated in the mapping.
    a=thick/2;b=.00078;rounding=.0058
    z=-depth/2
    title=min(thick*.976,(h-.004)*(dx-2)/(dy-2))
    hh=title*(dy-2)/(dx-2)
    pt=[];ns=[];indices=[];uv=[]
    for i in range(7):
        q=i/3-1
        xx=q*title*.5
        zz=z-rounding*(1-(xx/a)**2)
        no=norm(V(2*rounding*xx/(a*a),0,-1))
        for j in range(2):
            pt.append((xx,h/2+hh*(j-.5),zz-b))
            ns.append(no)
            uv.append(((u0+1+(dx-2)*i/6)/4096,1-(v0+1+(1-j)*(dy-2))/4096))
        if i:indices.extend([(2*i-2,2*i-1,2*i+1),(2*i-2,2*i+1,2*i)])
    mesh(pt,indices,white,'Bindery',uv,ns)
    meta.setdefault('printChecks',[]).append(dict(tag='spine'+str(index),physical=[title,hh],pixels=[dx-2,dy-2]))
    for j in range(6):
        q1=j/3-1;q2=(j+1)/3-1
        p1=V(a*q1,0,z-rounding*(1-q1*q1)+.0004)
        p2=V(a*q2,0,z-rounding*(1-q2*q2)+.0004)
        face((p1+p2)*.5+Y*h/2,p2-p1,Y*h,col,bake=False)
    face((0,h,z-.002),X*thick,Z*.015,col,bake=False)

def band(p,rad,h,col,sides=48,mat='Glaze'):
    cyl(p,rad,h,col,mat,sides,cap=False)

def teacup(col,hot):
    # Closed foot, bellied body, rolled lip and a straight 98 mm bore.
    body='244ea4' if hot else 'fffaf1'
    inside='faf3e2'
    accent='fff3d9' if hot else '3156a6'
    lathe(O,[(0,.004),(.027,.004),(.029,.001),(.032,0),(.035,.0006),(.036,.0035),
             (.035,.007),(.039,.009),(.045,.012),(.050,.017),(.053,.024),(.054,.032),
             (.0546,.063),(.055,.096),(.0559,.105),(.0555,.110),(.0545,.112)],body,'Glaze',56)
    lathe(O,[(.0545,.112),(.053,.1134),(.051,.1134),(.0497,.112),(.049,.11),
             (.049,.033),(.048,.028),(.046,.021),(.040,.016),(.024,.013),(0,.013)],inside,'Glaze',56)
    for yy,rr,hh,cc in [(.0048,.0364,.0015,brass),(.026,.05365,.0022,accent),
                      (.0302,.0543,.00085,accent),(.099,.0555,.0015,accent),(.104,.05591,.0014,gold)]:
        band((0,yy,0),rr,hh,cc,56)
    torus((0,.1129,0),.0525,.00132,'edbc71','Glaze',48,6)
    # Curved cobalt / reserved-white seigaiha painted on the cylinder.
    petals=lathe(O,[(.05434,.035),(.05482,.064),(.05525,.094)],accent,'Kiln',56)
    petals.uv[:,0]*=2
    petals.uv[:,1]=(petals.uv[:,1]-.035)/.059
    # A tapered loop joined by two thumb pads. The 3D handle is open.
    loop=[]
    for a in np.linspace(0,pi,27):
        loop.append((.054+.041*sin(a)**.82,.061+.033*cos(a)+.005*sin(2*a),0))
    cord(loop,.0076,body,'Glaze',11)
    for yy in [.028,.094]:
        orb((.056,yy,0),(.013,.023,.019),body,'Glaze',n=14,m=7)
    for j in [-1,1]:
        with at((.057,.061+j*.033,0),z=90):
            band(O,.008,.002,gold,14)
    # Concentric rings are actually displaced by the liquid shader. Normals,
    # contact line and out-of-plane ripples are separate for each pickup.
    level=.082
    lathe(O,[(.04925*i/12,level) for i in range(12,-1,-1)],'b96623' if hot else 'c07823','Liquid',56)
    for i in range(2):
        face((i*.014-.007,level+.075,.005),X*.066,Y*.15,'fffaf5','Vapour',UV)
    # Maker's seal is recessed into the base.
    disk((0,.0036,0),.017,accent,'Glaze',24,flip=True)

def saucer(p,hot):
    with at(p):
        lathe(O,[(0,.003),(.042,.003),(.043,0),(.049,0),(.052,.004),
            (.069,.005),(.087,.009),(.105,.015),(.109,.018),(.109,.020),
            (.107,.0215),(.104,.021),(.088,.016),(.072,.012),(.054,.010),(0,.010)],porcelain,'Glaze',46)
        for rr,yy,size,cc in [(.105,.0213,.00135,gold),(.092,.0176,.0018,cobalt),(.088,.0162,.00074,cobalt),(.053,.0105,.0007,gold)]:
            torus((0,yy,0),rr,size,cc,'Glaze',44,4)
        for i in range(16):
            with at(y=i*22.5):
                with at((.078,.01385,0),z=13):
                    orb(O,(.011,.0014,.005),cobalt if i%2 or hot else brass,'Glaze',7,4)
        solid((0,.005,0),(.176,.01,.176),'Saucer')

def kettle():
    lathe(O,[(0,0),(.062,0),(.069,.002),(.074,.006),(.076,.011),
        (.086,.014),(.1,.023),(.111,.04),(.116,.061),(.115,.082),(.109,.102),
        (.099,.116),(.085,.128),(.067,.137),(.067,.141),(.073,.146),(.072,.15)],porcelain,'Glaze',48)
    for hh,rr,rad,cc in [(.007,.074,.0023,cobalt),(.039,.111,.0023,indigo),(.045,.113,.0009,gold),(.11,.104,.0018,cobalt),(.144,.070,.0025,brass),(.149,.072,.0015,gold)]:
        torus((0,hh,0),rr,rad,cc,'Glaze',44,5)
    petals=lathe(O,[(.1149,.055),(.11645,.061),(.11545,.082),(.1094,.102)],cobalt,'Kiln',48)
    petals.uv[:,0]*=5
    petals.uv[:,1]=(petals.uv[:,1]-.055)/.047
    lathe(O,[(.071,.15),(.072,.153),(.069,.157),(.052,.163),(.034,.166),(.016,.168),(0,.168)],indigo,'Glaze',42)
    cyl((0,.170,0),.012,.014,brass,'Glaze',20)
    orb((0,.183,0),(.043,.023,.043),porcelain,'Glaze',24,9)
    torus((0,.181,0),.021,.0015,gold,'Glaze',22,5)
    orb((-.036,.166,0),(.008,.004,.008),ink,n=9,m=4)
    # Hollow swept spout, tapering before a small curled rim.
    pts=[];ns=[];tr=[]
    curve=[(-.078,.047,.042),(-.109,.06,.037),(-.134,.079,.029),(-.151,.104,.021),(-.16,.128,.018),
           (-.173,.143,.018),(-.18,.147,.02),(-.181,.15,.019),(-.179,.152,.015),(-.17,.143,.013),(-.158,.128,.011)]
    for j,(x,y,rr) in enumerate(curve):
        a,b=curve[max(0,min(7,j)-1)],curve[min(7,j+1)]
        side=norm(V(b[1]-a[1],a[0]-b[0],0))
        for k in range(22):
            d=side*cos(tau*k/22)+Z*sin(tau*k/22)
            pts.append(V(x,y,0)+rr*d);ns.append(d*(1 if j<8 else -1))
            if j:
                i=(j-1)*22+k;t=(j-1)*22+(k+1)%22
                tr.extend([(i,i+22,t),(t,i+22,t+22)])
    mesh(pts,tr,porcelain,'Glaze',n=ns)
    pipe((-.155,.119,0),(-.16,.13,0),.013,ink,n=20,cap=True)
    # Loop handle in rattan with a wrapped top grip and dark ferrules.
    with at(y=-9):
        arc=[(.102*cos(a),.107+.173*sin(a),.014*sin(a)) for a in np.linspace(0,pi,35)]
        cord(arc,.0085,nut,'Wood',9)
        for q in (.08,pi-.08):
            orb((.101*cos(q),.11,0),(.032,.041,.026),cobalt,'Glaze',16,8)
        for i in range(26):
            a=pi*.283+pi*.431*i/26
            b=a+pi*.431*.95/26
            pipe((.102*cos(a),.107+.173*sin(a),.014*sin(a)),(.102*cos(b),.107+.173*sin(b),.014*sin(b)),
                 .012,ash if i%3 else sand,'Wood',8)
    face((-.036,.238,0),X*.068,Y*.145,white,'Vapour',UV)

def wagashi(p):
    with at(p):
        lathe(O,[(.043,0),(.049,.002),(.066,.009),(.067,.014),(.064,.014),(.044,.006),(0,.006)],iv,'Glaze',24,ell=2.41)
        for j in range(3):
            z=(j-1)*.092
            cc=['f2aab6','fff3dc','b8cb8c'][j]
            with at((0,.009,z),j*33):
                orb((0,.026,0),(.079,.056,.079),cc,'Linen',16,9,.8)
                for k in range(5):
                    with at(y=k*72):
                        orb((.021,.034,0),(.044,.043,.036),tint(cc,.08,white),'Linen',12,7)
                orb((0,.053,0),(.018,.008,.018),gold,'Glaze',10,6)
        pipe((.052,.018,-.11),(.048,.017,.14),.0028,ash,'Wood',6,cap=True)

def journal(p,yaw0):
    with at(p,yaw0):
        # Ready for local page turning. Object origin is the bottom of the gutter.
        meta['journal']=dict(p=w((0,.014,0)).tolist(),y=yaw())
        arch((0,.003,0),(.414,.006,.278),.013,indigo,n=5)
        for side in [-1,1]:
            with at((0,0,0),y=0 if side>0 else 180):
                arch((.1,.009,0),(.198,.009,.268),.005,rice,n=3)
                # Individually bowed signatures and deckled edges.
                for j in range(5):
                    with at((.101,.012+j*.00225,-.0002*j),z=1+j*.22):
                        arch(O,(.198-.0009*j,.0029,.265-.0005*j),.004,tint(iv,.1+(j%2)*.14,'b9875a'),n=2)
                for k in range(2):
                    box((.198,.0031,(-1)**k*.128),(.026,.007,.017),brass)
        with at((-.148,.004,-.149),y=8):
            box(O,(.013,.002,.092),red)
            box((0,.001,-.041),(.016,.002,.009),gold)
        with at((.116,.004,.148),y=-4):box(O,(.014,.003,.054),'dc9b42')
        # Curved rest sheets & two faces of a flexible turning leaf.
        with batch('17 Field notes'):
            for layer in range(4):
                pts=[];uv=[];ns=[];tr=[]
                for k in range(7):
                    for m in range(27):
                        u=m/26;v=k/6
                        pts.append((.197*u,.014,.262*(v-.5)))
                        uv.append((u,v));ns.append((0,1,0))
                        if k*m:
                            a=k*27+m
                            tr.extend([(a-28,a-1,a),(a-28,a,a-27)])
                # Vertex red channel encodes screen side or flying front/back.
                mesh(pts,tr,(layer*64,255,255),'Journal',uv,ns)
        for side in [-1,1]:
            meta.setdefault('leaves',[]).append(dict(n='Page '+('back' if side<0 else 'forward'),index=side,
                p=w((side*.101,.034,0)).tolist(),d=[.19,.035,.255],y=yaw()))
