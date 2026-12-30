"""Shiomi. A tide-stained masonry portal cut through a hill and a terraced port.
Local origin sits on the centre sleeper at the mouth, looking into positive z."""
from coast import *
from railway import terminus,viaduct,level,BORE,CX
from shallows import stone
from lightstation import scrub

def cottage(p,angle,width,height,slate,second=False):
    with at(p,angle):
        from inlet import decorate
        decorate(width,height,second)
        d=3.737
        finish=choice(['eddac1','eee3c7','d1dfd6','ecd5ac','f9ebc8','d5e4df'])
        frame=choice(['503c31','514438','313e40','443226'])
        f=-d*.5
        # Broad dressed foundation follows the terrace instead of floating above it.
        box((0,-.426,0),(width+.109,.962,d+.118),'adbaa8','Quay',skip='d',bake=False)
        box((0,height*.5,0),(width,height,d),finish,'Far',skip='db')
        box((0,.459,f-.049),(width,.819,.102),frame,'Far',skip='db')
        for side in [-1,1]:
            a=side*.5*width
            for z in [-1.876,1.828]:
                box((a,height*.5,z),(.131,height,.138),frame,'Far')
            # Gable triangle and bargeboards.
            mesh([(a,height-.064,f),(a,height-.064,-f),(a,height+1.109,0)],TRI,finish,'Far',n=side*X)
            box((a,height-.013,0),(.123,.127,3.865),frame,'Far')
            for z0 in [-1,1]:
                beam((a,height+.933,0),(a,height-.242,z0*2.165),.117,frame,'Far')
        for side in [-1,1]:
            with at((0,height+.39,1.13*side),x=side*27.6):
                span=width+.798
                box(O,(span,.119,2.576),'39403e','Far')
                face((0,.064,0),X*span,Z*(-side*2.557),slate,'Kawara',UVrect(0,0,span/2.71,1.235),bake=False)
                box((0,.011,1.274*side),(span+.031,.187,.144),'415157','Far')
                # End courses project past the rafters and shade the plaster.
                if not second:
                    for j in range(round(span/.335)):
                        x=(j+.5)*span/round(span/.335)-span*.5
                        box((x,-.108,1.114*side),(.087,.113,.362),nut,'Far',skip='ub')
        pipe((-width*.5-.478,height+1.033,0),(width*.5+.478,height+1.033,0),.149,'2f393e','Far',9,cap=True)
        for floor in range(2 if height>4.406 else 1):
            y=height-1.281-floor*2.23
            box((0,y+.792,f-.241),(width-.174,.135,.758),'4b4f49','Far')
            box((0,y+.66,f-.078),(width-.493,.155,.046),'927964','Far')
            box((0,y-.713,f-.176),(width-.23,.099,.372),'5b4036','Far')
            for i in [-1,1]:
                x=width*.23*i
                box((x,y,f-.06),(width*.396,1.387,.117),frame,'Far')
                for j in [-1,1]:
                    dx=x+width*.096*j
                    lit=r(0,1)<.52
                    c=shade(iv,.054) if lit else choice(['54737c','6a858e','93a6a6'])
                    face((dx,y,f-.131),X*(width*.176-.031),Y*1.237,c,'LanternWindow' if lit else 'Far',UV)
                    if not second:box((dx,y-.186,f-.155),(.037,1.,.049),frame,'Far',skip='db')
                box((x,y+.257,f-.156),(width*.396,.047,.052),frame,'Far')
            if not floor and not second and height>4.3:
                box((0,y-.739,f-.416),(width+.012,.146,.885),'613e2b','Far')
                box((0,y+.033,f-.787),(width+.016,.073,.087),frame,'Far')
                for k in range(15):
                    box(((k/14-.5)*width,y-.35,f-.787),(.042,.799,.051),frame,'Far',skip='ud')
                # A short line of laundry and a bath towel spotting the lane with colour.
                if rnd.random()<.74:
                    box((0,y+.337,f-.53),(width,.028,.034),iron,'Far')
                    for k in range(3):
                        with at(((k-1)*.731,y-.159,f-.557),y=r(-14,10),z=r(-7,7)):
                            box(O,(.597,.929,.022),[iv,'7199a2','ebe1ca'][k],'Far')
                            face((0,-.35,-.015),X*.595,Y*.039,'394f71','Far',UV)
        for side in (-1,1):
            pipe((width*.484*side,height-.099,f-.17),(width*.484*side,.156,f-.17),.043,'606e65','Far',6)
        if rnd.random()<.62:
            x=width*.298
            box((x,height+1.715,0),(.032,2.351,.039),iron,'Far')
            for i in range(3):box((x,height+2.261+i*.193,0),(.974,.027,.033),ink,'Far')
        if not second:
            box((-.343*width,.563,f-.258),(.873,.625,.443),'bcb8a2','Far')
            pipe((-.343*width,.567,f-.489),(-.343*width,.567,f-.541),.245,'545f56','Far',10,cap=True)
            for m in range(5):box((-.343*width,.388+m*.084,f-.552),(.559,.031,.021),'9b9e8c','Far',skip='db')

def tunnel_detail():
    # All fittings use the same track datum and existing material batches.
    metal='354748'; patina='51716a'; gilt='c7a26a'; pale='ded2b6'
    def block(p,d,c,edge=0):
        box(p,d,c,'Far',bake=False,bevel=edge)
    def rod(p,q,r,c=metal,n=10):
        pipe(p,q,r,c,'Far',n,cap=True)
    def pin(p,r=.018):
        with at(p,x=-90):
            cyl(O,r,.021,gilt,'Far',8)
            cyl((0,.014,0),r*.49,.012,metal,'Far',6)
    # A continuous intrados with a distance-filtered brick bond. The
    # cylindrical UV unwrap continues down both spring lines.
    sections=[(-2.105,-.31,-3.927),(-2.105,3.617,0)]
    for i in range(1,65):
        t=i*pi/64
        sections.append((-2.105*cos(t),3.617+2.105*sin(t),t*2.105))
    sections.append((2.105,-.31,pi*2.105+3.927))
    for i,((x,y,v),(a,b,u)) in enumerate(zip(sections,sections[1:])):
        n=norm(V(y-b,a-x,0))
        mesh([(x,y,-.415),(x,y,11.28),(a,b,11.28),(a,b,-.415)],QUAD,'b99d80','Far',
             [(30-.415,v),(41.28,v),(41.28,u),(30-.415,u)],n=n)
    # Quoins, cornice, keystone, enamel lettering surround and copper gutters.
    for side in (-1,1):
        X0=side*2.366
        for i in range(6):
            block((X0,1.194+.411*i,-.494),(.523,.398,.072),tint('bdaf97',.88+.124*cos(i*2.6+side)),.012)
        for y,dx,dy,z in ((1.002,.647,.093,-.547),(3.422,.665,.097,-.562),(3.716,.753,.063,-.601)):
            block((X0,y,z),(dx,dy,.168),pale,.013)
        for i in range(3):
            block((side*3.71,.629+2.22*i,-.551),(.455,.124,.126),'9e9984',.01)
        block((side*4.395,3.794,-.632),(1.527,.15,1.389),pale,.018)
        x=side*3.296
        rod((x,.61,-.437),(x,6.719,-.437),.069,patina,18)
        cord([(x,6.651,-.437),(x,6.789,-.438),(x,6.835,-.469),(x,6.882,-.52),(x,7.069,-.52)],.069,patina,'Far',14)
        block((x,6.928,-.503),(.259,.231,.209),metal,.026)
        block((x,6.995,-.509),(.31,.04,.238),patina,.007)
        for y in (.832,1.983,3.471,4.963,6.409):
            block((x,y,-.321),(.211,.117,.221),metal,.009)
            cyl((x,y,-.437),.081,.062,gilt,'Far',18)
        cord([(x,.749,-.437),(x,.569,-.437),(x,.453,-.482),(x,.366,-.584),(x,.332,-.768)],.07,patina,'Far',16)
        with at((x,.332,-.765),x=-100):
            cyl(O,.082,.064,metal,'Far',18)
            disk((0,.033,0),.061,'101e22','Far',18)
        for y in (6.378,6.857):
            pin((side*1.268,y,-.426),.025)
        block((side*1.332,6.617,-.351),(.058,.73,.154),metal,.009)
        for k in range(6):
            block((side*3.007,1.236+k*.886,-.228),(.66,.025,.048),'706958')
    for y in (6.259,6.976):
        block((0,y,-.346),(2.722,.046,.172),metal,.008)
    block((0,6.986,-.412),(2.879,.049,.31),patina,.009)
    block((0,7.128,-.611),(8.108,.057,.064),patina,.009)
    for k in range(10):
        x=(k-4.5)*.863
        block((x,7.387,-.015),(.144,.084,.152),metal,.009)
        if k<9:
            for j in (1,2,3):block((x+.863*j/4,7.87,-.012),(.016,.495,.022),metal)
    # Lamp cages, porcelain insulators, handrail brackets and raised gutters.
    for k,z in enumerate((.03,1.765,3.93,6.34,8.87)):
        fade=min(.91,z*.092)
        def dim(c):return tint(c,fade,'111820')
        for s in (-1,1):
            for y in (.76,1.039):
                h=y+.019*z
                block((s*1.965,h,z),(.204,.064,.091),dim(metal))
                with at((s*1.846,h,z),x=90):
                    cyl(O,.047,.073,dim(gilt),'Far',12)
            block((s*1.998,3.605,z),(.262,.136,.31),dim('907e67'),.016)
            block((s*2.005,.267,z),(.24,.689,.312),dim('675d52'),.016)
        # The left side carries an insulated feeder on cantilever brackets.
        block((-1.911,3.183,z),(.254,.058,.13),dim(metal))
        for h in (3.234,3.269,3.304):cyl((-1.832,h,z),.064,.026,dim('d2c6a7'),'Far',12)
        with at((1.898,2.556,z)):
            block((.062,0,0),(.084,.312,.314),dim(metal),.013)
            block((-.038,0,0),(.163,.191,.441),dim('977348'),.018)
            block((-.055,.117,0),(.232,.047,.511),dim(metal),.009)
            box((-.123,0,0),(.05,.15,.407),tint('ffd896',fade,'b57642'),'Glow',bake=False,bevel=.011)
            for j in (-1,0,1):
                rod((-.155,-.092,j*.173),(-.155,.099,j*.173),.007,dim(metal),6)
            for j in (-1,1):
                block((-.12,0,j*.219),(.082,.198,.024),dim(metal))
    for j in range(3):
        rod((-1.832,3.349+j*.065,-.288),(-1.832,3.349+j*.065,10.63),.017,'222c32')
    for s in (-1,1):
        for j in range(18):
            z=-.807+j*.652
            fade=min(.97,max(0,z*.107))
            h=z/65
            block((s*1.649,h-.143,z),(.459,.25,.643),tint('8b8571',fade,'101419'),.012)
            block((s*1.633,h-.012,z),(.207,.019,.615),tint('353e40',fade,'101419'))
            for r0 in range(6):
                block((s*1.633,h+.002,z+(r0-2.5)*.102),(.212,.018,.035),tint('76786e',fade,'101419'))
    # A dark backing inside the last arch hides the hillside behind it.
    face((0,2.722,9.743),X*4.242,Y*6.229,'080f19','Far',UV)
    for x in (-.603,.603):
        for j in range(14):
            z=11.671+(49+j)*.682-BORE
            for s in (-1,1):
                block((x+s*.106,z/65-.114,z),(.086,.049,.126),tint('826449',min(.95,z*.11),'161a22'),.008)
    # Twining plants emerge from the coping without obscuring the sign.
    for side in (-1,1):
        for j in range(11):
            x=side*(1.591+j*.206)
            length=.22+.87*(.5+.5*sin(j*2.05+side))**2
            def tip(t):
                return V(x+.063*sin(7*t+j),7.386-length*t,-.656+.26*t-.058*cos(4*t+j))
            pts=[tip(t) for t in np.linspace(0,1,11)]
            cord(pts,.007,'666435','Far',5)
            for i in range(10):
                t=(i+.5)/10
                pos=tip(t);scale=(.127+.047*sin(13*t+j))*(1-.42*t)
                u=V((-1)**i,-.63+.29*cos(i+j),-.217)*scale
                v=V(-u[1],u[0],0)*.43
                tone=choice(['779444','537632','98a84b','567b3d','adbb53'])
                edge=[pos+u*t+v*s for t,s in ((0,0),(.19,.61),(.39,.88),(.63,.67),(1,0),(.63,-.67),(.39,-.88),(.19,-.61))]
                mesh(edge+[pos+.48*u-Z*.021],[(j,(j+1)%8,8) for j in range(8)],tone,'Far',n=norm(V(.15*sin(i),.5,-1)))

def portal():
    # The bore continues 11 metres behind its arched rim. Interior colours fade
    # with distance down the masonry rings. No flat occluder at the mouth.
    radius=2.105
    crown=3.617
    outer=radius+.507
    from suzumi import seeded
    with seeded(1932):tunnel_detail()
    def archPoint(a,rad,z):return V(rad*cos(a),crown+rad*sin(a),z)
    archs=24
    for k in range(archs):
        t=k*pi/archs;s=(k+1)*pi/archs
        def ring(ri,ro,z,faceCol,material):
            mesh([archPoint(t+.002,ri,z),archPoint(s-.002,ri,z),archPoint(s-.002,ro,z),archPoint(t+.002,ro,z)],QUAD,faceCol,material,n=-Z)
        # A recessed bed of mortar closes the small spaces between voussoirs.
        # From the bridge the blue sky used to show through their radial joints.
        mesh([archPoint(t,radius,-.365),archPoint(s,radius,-.365),archPoint(s,outer+.089,-.365),
              archPoint(t,outer+.089,-.365)],QUAD,'514940','Far',n=-Z)
        ring(radius,outer,-.395,shade('ece2c9',.109),'Concrete')
        ring(outer,outer+.091,-.428,'9d9b87','Concrete')
        ring(radius-.023,radius+.048,-.433,'736f61','Far')
        # Fill the cliff face above the arch without a coplanar front cap.
        # The spandrel and wing masonry meet on one vertical edge.
        join=3.117-1.455*.5
        p0=archPoint(t,join,-.212);p1=archPoint(s,join,-.212)
        mesh([p0,p1,V(p1[0],7.172,-.212),V(p0[0],7.172,-.212)],QUAD,'bfc2af','Quay',n=-Z)
        mesh([archPoint(t,outer+.087,-.422),archPoint(s,outer+.087,-.422),archPoint(s,outer+.087,.121),archPoint(t,outer+.087,.121)],QUAD,'bdbcaa','Concrete',n=norm(V(cos(t),sin(t),0)))
        # Recessed radial joints and a continuous inner return.
        for ang in (t+.002,s-.002):
            mesh([archPoint(ang,radius,-.395),archPoint(ang,outer,-.395),archPoint(ang,outer,-.363),archPoint(ang,radius,-.363)],QUAD,'8c7b63','Far')
        mesh([archPoint(t,radius-.023,-.433),archPoint(s,radius-.023,-.433),archPoint(s,radius,-.376),archPoint(t,radius,-.376)],QUAD,'91836f','Far')
    # Dressed centre stone and a slightly projecting rain lip.
    mesh([(-.177,5.689,-.449),(-.22,6.26,-.449),(.22,6.26,-.449),(.177,5.689,-.449)],
         QUAD,'f9eccf','Concrete',n=-Z)
    for side in (-1,1):
        x=side*(radius+.261)
        box((x,1.655,-.324),(.527,3.963,.297),'c7bdac','Quay',skip='ub')
        box((x,3.581,-.355),(.713,.247,.618),'f4ecd3','Concrete')
        box((x,.301,-.352),(.705,1.371,.422),'bbb8a4','Quay')
        for z in [.03,1.765,3.93,6.34,8.87]:
            box((side*2.018,1.714,z),(.174,3.854,.23),tint('645e4b',max(.17,1.-z*.113)),'Far')
            if side>0:
                for _ in range(12):r(0,1)
                cord([archPoint(k*pi/48,1.996,z) for k in range(49)],.087,tint('554f43',max(.172,1.-z*.107)),'Far',10)
        for y in [.76,1.039]:
            pipe((side*1.846,y,-.275),(side*1.846,y+.209,10.68),.034,'66685a','Far',6)
        # Wing walls slant forward to either side of the cutting.
        box((side*3.117,3.124,.704),(1.455,8.079,1.832),'cac8b8','Quay')
        box((side*3.7,3.134,-.28),(.448,7.985,.481),'bdbbae','Concrete')
        box((side*4.396,1.426,-.632),(1.431,4.603,1.303),'b8b29c','Quay')
    box((0,7.221,-.109),(8.166,.251,.784),'e9e0c7','Concrete')
    box((0,7.09,-.261),(8.064,.15,.703),'545348','Far')
    for i in range(10):
        x=(i-4.5)*.863
        box((x,7.71,-.015),(.048,.953,.054),iron,'Far')
    for y in [7.619,8.144]:box((0,y,-.012),(7.819,.054,.053),iron,'Far')
    with at((0,6.617,-.319)):trim(O,2.623,.679,.183,'s_portal','a8a08a',gap=.046)
    face((0,2.777,11.074),X*4.238,Y*6.287,'0c1116','Far',UV)
    # Continue the live contact wire inside the mouth. Follow the track's
    # 1:65 grade and dim the railheads towards the last pool of lamplight.
    # The live catenary in railway._electric already extends into the bore.
    for z in [1.765,3.93,6.34,8.87]:
        h=5.098+z/65
        box((0,h+.217,z),(3.751,.06,.06),iron,'Far')
        for dx in [-.97,.97]:
            beam((dx,h+.214,z),(.812*dx,5.476,z),.037,iron,'Far')
        box((-.09+.0147*z,h+.105,z),(.023,.212,.023),iron,'Far')
    def railshade(x,width,height,tone):
        pts=[];shades=[];tri=[]
        for k,z in enumerate([.11,.76,2.41,4.36,7.81,11.11]):
            c=tint(tone,[.0,.31,.645,.818,.957,1.][k],'0b1015')
            for side in (-1,1):
                pts.append((x+side*width*.5,height+z/65,z))
                shades.append(c)
            if k:
                i=k*2
                tri.extend(((i-2,i,i-1),(i-1,i,i+1)))
        mesh(pts,tri,np.asarray(shades),'Far',n=Y)
    railshade(0,4.19,-.204,'51493e')
    for x in (-.603,.603):
        railshade(x,.116,.006,'bec3be')
        railshade(x,.204,-.112,'46413d')
    for i in range(50,65):
        z=11.671+.682*i-BORE
        tone=tint('654435',min(1.,z/8.5),'151819')
        box((0,-.156+z/65,z),(2.72,.047,.237),tone,'Far',skip='db')
    # Ocher and black signal guard with a hooded two-aspect signal.
    # Offset from the overhead-line mast so the lenses can be seen on approach.
    with at((-3.018,.514,-1.972)):
        cyl((0,1.146,0),.074,2.951,iron,'Far',10)
        box((0,.351,0),(.377,1.181,.341),'d0c9b0','Concrete')
        arch((0,2.613,0),(.538,1.114,.19),.231,ink,'Far',axis='z',n=5)
        for i in [0,1]:
            y=2.374+i*.476
            pipe((0,y,-.088),(0,y,-.211),.197,nav,'Far',16,cap=True)
            pipe((0,y,-.209),(0,y,-.218),.149,'fe3924' if i else '2a4541','Glow' if i else 'Far',16,cap=True)
            for j in range(10):
                a=j*pi/10;b=(j+1)*pi/10
                def visor(theta,end):
                    return (.196*cos(theta),y+.196*sin(theta),-.157-end*(.115+.156*sin(theta)))
                mesh([visor(a,0),visor(a,1),visor(b,1),visor(b,0)],QUAD,ink,'Far')
            if i:halo((0,y,-.227),1.424,'ff5835')
        for i in range(3):cyl((0,1.098+i*.333,0),.077,.141,gold,'Far',10,cap=False)

def waterfront(side):
    # One gently curving seawall. Each run ends on the *same* vertices as
    # its neighbour, including the coping, the posts and both railing wires.
    # The inner edge abuts the bridge shoe and the outer edge turns inland.
    def edge(u):
        return V(u*side,.469+.036*u,-2.561+.014*(u-2.8)**2)
    def dressed(pts,c,mat='Quay'):
        mesh(pts if side==1 else pts[::-1],QUAD,c,mat)
    for j in range(10):
        u0=2.839+j*2.189
        a=edge(u0);b=edge(u0+2.189)
        from inlet import quay
        quay(side,j,a,b)
        lo=a-Y*(a[1]+1.78);hi=b-Y*(b[1]+1.78)
        w0=a+Y*.098-Z*.055;w1=b+Y*.098-Z*.055
        dressed([lo,a,b,hi],shade('cccfbf',.055))
        dressed([w0-Y*.113,w0,w1,w1-Y*.113],shade('e4ddc6',.077),'Concrete')
        dressed([w0,w0+Z*8.21,w1+Z*8.21,w1],shade('c5c3ae',.076),'Concrete')
        if not j:
            dressed([lo,lo+Z*8.21,w0+Z*8.21,w0],'a7a88e')
        if j==9:
            dressed([hi,w1,w1+Z*8.21,hi+Z*8.21],'bebeb0')
        for k in range(2+(j==9)):
            p=(w0+w1)*.5 if k==1 else w1 if k==2 else w0
            box(p+V(0,.358,.186),(.074,.734,.087),'bbc3b9','Far',skip='d')
            box(p+V(0,.044,.186),(.132,.099,.121),'737970','Far',skip='d')
        for y in (.353,.704):
            beam(w0+V(0,y,.186),w1+V(0,y,.186),.046 if y<.5 else .059,'d2d6c9','Far')
        if j not in (1,3,7):
            h=r(.35,1.548)
            stone((a+b)*.5-V(0,1.68+.036*u0,.166),(r(1.25,2.27),h,r(.952,1.831)))
        if j==(4 if side>0 else 6):
            # Galvanised quay ladder, with the curved rails bolted into
            # two concrete shoes just above the barnacle line.
            with at((a+b)*.5,-degrees(atan2(b[2]-a[2],2.189))*side):
                for m in [-1,1]:
                    x=m*.294
                    cord([(x,.11,.049),(x,.292,.037),(x,.334,-.112),(x,.238,-.299),
                          (x,-.196,-.304),(x,-2.399,-.304)],.036,'685f52','Far',6)
                    for y in [-.279,-1.463]:
                        pipe((x,y,-.33),(x,y,.008),.047,iron,'Far',6)
                for i in range(7):
                    y=-.087-.322*i
                    pipe((-.313,y,-.307),(.313,y,-.307),.028,'968c72','Far',6)

def town():
    with at((CX,level(BORE),-BORE),180):
        portal()
        # The bridge terminates just in front of the tunnel. Cut the coping
        # below the track bed and raise the stone courses beyond both parapets.
        box((0,-.911,-1.261),(5.913,1.328,2.632),'ccc8b0','Quay')
        for side in [-1,1]:
            waterfront(side)
            for j in range(4):
                x=side*(6.647+4.902*j)
                z=2.493+.013*(abs(x)-3.1)**2
                y=1.153+j*.397+r(-.077,.135)
                with at((x,y,z)):
                    box((0,-1.636,1.791),(4.932,3.295,8.795),'bbb8a6','Quay',skip='bd',bake=False)
                    h=choice([3.264,4.793,5.019])
                    cottage(O,r(-2.3,2.3),r(3.513,3.816),h,choice(['d2e8f0','f4edcb','d5e4dc','cad2ce','cfa28c']))
                for k in range(4):
                    scrub((x+r(-2,2),y+r(-.083,.234),z-2.886),r(1.034,1.763),'c5db9b',.249)
                for k in range(3):
                    scrub((x+(k-1)*1.321,y+h-r(.38,1.48),z+2.882),
                          r(1.714,2.051),'b8d397',.302)
                if j in (0,2):
                    poleX=x+side*2.29
                    pipe((poleX,y-1.38,z-3.24),(poleX,y+5.486,z-3.24),.071,'5a5047','Far',8)
                    pole=V(poleX,y+5.139,z-3.24)
                    box(pole,(1.34,.089,.109),pine,'Far')
                    for offset in [-.447,.447]:
                        pin=V(offset,.117,0)
                        cyl(pole+pin,.058,.178,rice,'Far',n=6,cap=False)
                        if j==2:cable(previous+pin,pole+pin,.536,.014,ink,11)
                    previous=pole
            for j in range(5):
                x=side*(4.852+4.871*j)
                y=5.941+r(-.628,1.146)
                z=8.589+.011*x*x
                # Retain the upper lane down to bedrock. Foliage hides the
                # stepped edge but does not carry the foundations.
                box((x,(y-1.756)*.5,z+1.958),(4.926,y+1.784,9.356),'b7b6a1','Quay',skip='db',bake=False)
                cottage((x,y,z),r(-3.5,3.5),r(3.437,3.708),r(2.781,4.038),
                        choice(['dbe0e3','ccc4b7','ccdbeb','bacad4']),True)
                for k in range(4):
                    scrub((x+(k-1.5)*1.02,y-r(.107,1.849),z-2.862),
                          r(1.437,1.76),'c6da8d',.173)
            # Carry the land around the end of the seawall. No unsupported
            # brush sticking through the houses or hanging over open sea.
            with at((side*27.28,-1.093,14.386),y=7*side):
                for i in range(10):
                    z=i*1.249-5.341
                    stone((side*.92,1.827,z),(r(4.41,6.58),r(8.12,11.026),r(4.871,6.469)),'b0b896',8)
                    for k in range(2):
                        scrub((side*r(.571,2.642),r(3.11,6.172),z),r(3.41,5.674),'bcdc99')
        # Broken, wind-shaped shade trees soften the wall from the bridge.
        for x in [-20.3,-15.7,-10.64,-6.78,5.23,9.67,14.66,20.66]:
            h=r(2.,3.256);z=-1.858+.014*(abs(x)-2.8)**2
            pipe((x,.44,z),(x-.11,h,z),.116,bark,'Far',n=7,rt=.073)
            for k in range(4):
                q=V(x+r(-.68,.8),h+r(-.214,1.019),z+r(-.38,.38))
                pipe((x-.09,h-.48,z),q,.056,nut,'Far',n=6,rt=.023)
                scrub(q,r(1.532,2.477),'ccdfac',.542)
        # Tie the crest into the existing background ridge without intruding
        # into the railway clearance below the six-metre masonry crown.
        for i in range(15):
            x=(i-7)*2.907
            y=10.946+r(-.813,.787)-.0077*x*x
            z=16.21+.011*x*x
            stone((x,4.021,z),(r(5.11,8.042),2*(y-3.81),r(6.22,8.911)),'acc098',7)
            for k in range(3):
                scrub((x+r(-1.48,1.48),y+r(-1.43,.294),z-.341+r(-.668,.623)),r(3.19,6.584),'b6cd9a')
        box((0,6.631,6.128),(6.854,1.693,11.927),'a49f86','Quay',skip='db',bake=False)
        for i in range(12):
            scrub((r(-2.47,2.47),7.62+r(-.102,.425),r(1.286,4.29)),r(2.31,3.223),'b7ce85')
