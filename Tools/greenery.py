"""Solid foliage for the arcade, planters, spring garden and trellis.
All dimensions in metres. Geometry is baked by zone and shares the existing
wind field and vertex colour material. No card textures or runtime objects.
"""
from studio import *

def seed_at(p=O):
    a,b,c=w(p)
    return round(a*13807+b*7159+c*41927)

def frame(d,normal):
    u=norm(d)
    n=normal-u*np.dot(normal,u)
    if np.dot(n,n)<1e-7:
        v=X if abs(u[0])<.8 else Z
        n=v-u*np.dot(v,u)
    n=norm(n)
    return n,cross(u,n)

def shoot(path,radius,tone='59813d',sides=5):
    cord(path,radius,tone,'Foliage',sides)

def blade(base,tip,width,face0,tone,phase=0,kind='tooth',steps=9):
    # A closed lens, with a raised midrib and a thinner, folded underside.
    # The two edge vertices weld upper and lower skins. The lobes of the
    # heart are pulled behind the petiole, without a rectangular leaf base.
    axis=tip-base
    n,v=frame(axis,face0)
    f=norm(axis)
    heart=kind=='heart'
    P=[base];N=[norm(n-f*.34)];C=[rgb(tone)*.64];UV=[(-2.,0.)];tri=[]
    for j in range(1,steps):
        u=j/steps
        t=sin(pi*u)
        depth=t*(.26 if heart else .35)
        curl=.145*sin(phase+3.1*u)
        shape=t**(.60 if heart else .79)*(1.32-.74*u if heart else 1.07-.13*u)
        if kind=='tooth':shape*=1+.088*(j%2)
        if heart:shape*=1+.137*cos(2*pi*u)
        rib=base+axis*u+width*(n*depth+v*(.121*sin(phase+u*3.4)*t))
        tangent=norm(axis+width*(n*.953*cos(pi*u)+v*.09*cos(phase+u*3.4)))
        up=norm(cross(v,tangent))
        for k,(side,drop) in enumerate(((-1.,.238),(0.,0.),(1.,.238),(0.,.062))):
            lobe=(.75*(1.-u)**3 if heart else .027*cos(phase+u*3.6))*abs(side)
            s=width*shape
            fold=side*curl+drop+.047*abs(side)*sin(u*6.+phase)
            point=rib+s*(side*v-up*fold-f*lobe)
            P.append(point)
            normal=norm(up+v*(.48*side+curl)+f*.106*(u-.5))
            N.append(-normal if k==3 else normal)
            C.append(rgb(tone)*(.72+.34*u+(.112 if k==1 else -.093 if k==3 else .023*side)))
            UV.append((-2.-u,side))
        i=len(P)-4
        for k in range(4):
            a=i+k;b=i+(k+1)%4
            if j==1:tri.append((0,b,a))
            else:tri.extend(((a-4,b-4,b),(a-4,b,a)))
    j=len(P);P.append(tip);N.append(norm(n+f*.48));C.append(rgb(tone)*1.17);UV.append((-3.,0.))
    for k in range(4):tri.append((j-4+k,j-4+(k+1)%4,j))
    o=mesh(P,tri,np.array(C),'Foliage',n=N)
    o.surface=np.asarray(UV)

def border(size,phase):
    # Leaf pairs on branching shoots replace the two crossed basal prints.
    rng=random.Random(round(phase*628))
    for j in range(6):
        a=j*2.39996+phase;d=X*cos(a)+Z*sin(a)
        side=cross(Y,d)
        start=size*(Y*.014+d*.029)
        node=size*(Y*rng.uniform(.138,.254)+d*rng.uniform(.067,.159))
        shoot([start,.69*start+.31*node+Y*.034*size,node],.0043*size)
        for sign in (-1,1):
            tip=node+size*(d*rng.uniform(.121,.193)+side*.139*sign+Y*rng.uniform(-.043,.216))
            blade(node,tip,size*rng.uniform(.081,.101),Y+.35*d+side*.19*sign,
                  rng.choice(('50834e','71963f','86a747','478556','6c9b43')),j+sign*.6,'tooth',8)

def trumpet(base,axis,radius,hue,phase):
    # Five radial folds run from the ivory throat to the scalloped rolled rim.
    f=norm(axis);n,v=frame(f,Y)
    p=[];ns=[];c=[];uv=[];tri=[]
    count=20
    palette=(('e7ecc6','dce3ff','5277d7','3456af','8eacf4'),
             ('eceabe','fff1de','ffaaa9','ed778c','ffd2bd'),
             ('f4ecbd','fff1d8','bb96e6','8e62c9','deb4f4'))[hue]
    for j,(r0,h,tilt) in enumerate(((.105,.0,-.013),(.17,.518,.134),(.435,.844,.57),
                                    (.796,.984,1.28),(1.,1.014,2.49),(.976,.942,3.13))):
        for k in range(count):
            a=tau*k/count+phase
            pleat=cos(5*a-phase*5)
            fan=n*cos(a)+v*sin(a)
            rho=r0*(1.+(.035+.046*r0)*pleat)
            depth=h+r0*r0*(.072*pleat+.046*sin(3*a))
            p.append(base+radius*(rho*fan+f*depth))
            ns.append(norm(f*sin(tilt)-fan*cos(tilt)+.075*pleat*n))
            col=rgb(palette[min(4,j)])
            star=.36 if k%4==0 and j in (2,3) else .023
            c.append(col*(1-star)+rgb('fff5eb')*star)
            uv.append((-4.-min(1.,r0),sin(a*5)))
            if j:
                t=j*count+k;u=j*count+(k+1)%count
                tri.extend(((t-count,t,u),(t-count,u,u-count)))
    t0=len(p);p.append(base+.272*radius*f);ns.append(f);c.append(rgb('ffe699'));uv.append((-4.,0))
    for k in range(count):tri.append((k,(k+1)%count,t0))
    o=mesh(p,tri,np.array(c),'Foliage',n=ns);o.surface=np.asarray(uv)
    for k in range(3):
        a=k*tau/3+phase
        q=base+(.55+.097*(k%2))*radius*f+radius*(.071*cos(a)*n+.071*sin(a)*v)
        shoot([base+f*.22*radius,q],.017*radius,'fff0cf',4)
        orb(q,(.089*radius,)*3,'ffe497','Foliage',5,3)

def garland(p,size,idx,angle,lean,roll):
    rng=random.Random(seed_at(p))
    with at(p,angle,lean,roll),breeze():
        width,height=size
        s=min(width/.795,height/.903)
        # The attachment wraps over the timber. The outer stems finish higher.
        shoot([V(0,.013,.094),V(.024,.011,-.024),V(0,-.047,-.081)],.007*s,'6b7840',6)
        tones=('558249','77a540','8eb94a','78a94d','90b956','9cbc54')
        for j,side in enumerate((0,-1,1)):
            reach=(.94 if j==0 else rng.uniform(.57,.79))*height
            phase=rng.uniform(0,tau)
            def pt(t):
                return V(width*(side*.205*sin(t*2.138)+.047*sin(t*8.+phase)*t),-.047-t*reach,
                         -.081-.078*s*sin(t*2.85)+s*.086*sin(7*t+phase)*t)
            samples=16 if j==0 else 12
            shoot([pt(t/samples) for t in range(samples+1)],.0048*s,'557e3b',5)
            for k in range(samples):
                t=(k+.32)/samples
                a=phase+2.4*k
                outward=cos(a)*X+sin(a)*Z
                size0=s*(1.12-.53*t*t)*rng.uniform(.83,1.16)
                at0=pt(t)
                joint=at0+size0*(outward*.054+Y*.01)
                shoot([at0,joint],.0029*size0,'719044',4)
                # Project the heart leaves outward as well as down the vine.
                tip=joint+size0*(outward*.117-Y*rng.uniform(.08,.168))
                blade(joint,tip,.078*size0,outward+Y*.56,tones[rng.randrange(6)],a,'heart',8)
                if k in ((1,5,9,13) if not j else (1+j,7+j)):
                    sideway=rng.uniform(-.52,.52)+side*.34
                    axis=norm(V(sideway,rng.uniform(-.55,.24),-1))
                    throat=at0+axis*.138*size0+Y*.014
                    shoot([at0,at0+axis*.063*size0+Y*.026,throat],.0038*size0,'648444')
                    trumpet(throat,axis,rng.uniform(.061,.078)*size0,2 if idx==0 and k%3==0 else idx,a)
                if k in (4,samples-2):
                    bud=joint+Y*.033*size0
                    shoot([joint,bud],.0025*s)
                    with at(bud,y=degrees(a),z=-23):
                        lathe(O,[(.005*s,0),(.013*s,.015*s),(.011*s,.033*s),(0,.065*s)],
                              'f99fa9' if idx else '8693e5','Foliage',7)
            shoot([pt(1)+V(.027*s*sin(u),-.009*s*u,.022*s*(1-cos(u))) for u in np.linspace(0,5.5,10)],
                  .0021*s,'82a24a',4)

def pinna(base,tip,radius,up,tone):
    # Short, tapered pinnae share the two pointed ends of a closed section.
    direction=tip-base
    n,v=frame(direction,up)
    mid=base+direction*.43+radius*.36*n
    points=[base,mid-v*radius,mid+n*.29*radius,mid+v*radius,mid-n*.082*radius,tip]
    ts=[]
    for i in range(4):
        a=i+1;b=(i+1)%4+1
        ts.extend(((0,b,a),(a,b,5)))
    ns=[norm(n-.4*norm(direction)),norm(n-v*.48),n,norm(n+v*.48),-n,norm(n+.38*norm(direction))]
    c=np.array([.65,.91,1.13,.99,.76,1.22])[:,None]*rgb(tone)
    o=mesh(points,ts,c,'Foliage',n=ns)
    o.surface=np.array([(-2,0),(-2.43,-1),(-2.43,0),(-2.43,1),(-2.43,0),(-3,0)])

def fern_rosette(p,h,seed):
    rng=random.Random(seed)
    with at(p),breeze():
        for j in range(9):
            a=j*2.399963+seed%19
            d=X*cos(a)+Z*sin(a)
            side=cross(Y,d)
            height=h*rng.uniform(.98,1.35)
            span=.228+.055*j
            def rachis(t):
                return height*(d*(span*t**1.34)+Y*((1.-.052*j)*t-.51*t**2.75)+side*.034*sin(5*t+j)*t)
            pts=[rachis(t/10) for t in range(11)]
            shoot(pts,.0056*h,'a3b659',4)
            for i in range(12):
                t=.152+.067*i
                for sign in (-1,1):
                    node=rachis(t+.012*sign)
                    length=height*(.14-.063*t)*sin(t*pi)**.44
                    tip=node+length*(side*sign+d*(.44+.27*t)+Y*(.76-.88*t))
                    pinna(node,tip,length*.176,Y+side*.311*sign,
                          rng.choice(('84b74c','98c44d','7ba447','99c54f','80ad44')))
            blade(pts[-2],pts[-1]+h*.052*(d-Y*.2),.018*h,Y,'94b642',a,'fern',5)

def meadow(p,h,seed):
    rng=random.Random(seed)
    with at(p),breeze():
        for i in range(34):
            a=i*2.4+seed
            d=X*cos(a)+Z*sin(a)
            base=d*rng.uniform(.0,.084)*h
            tip=h*(d*rng.uniform(.17,.52)+Y*rng.uniform(.136,.69))
            blade(base,tip,h*rng.uniform(.009,.022),Y+.38*d,
                  rng.choice(('8eb44e','a5c45c','648d3b','a8be5d')),a,'grass',5)
        for i in range(14):
            a=i*2.399+seed%100
            d=X*cos(a)+Z*sin(a)
            tip=h*(d*rng.uniform(.08,.4)+Y*rng.uniform(.47,.94))
            mid=tip*.55+Y*.045*h
            shoot([O,mid,tip],.0039*h,'88a446',4)
            for k in range(3):
                start=mid+(tip-mid)*(.24+.38*k)
                side=cross(Y,d)*(1 if k%2 else -1)
                q=start+h*(.051*side+Y*.037+d*.034)
                shoot([start,q],.0026*h,'96a649',4)
                tone=rng.choice(('ffe7b3','fff5da','ffb5a4','ffbf9c'))
                size=rng.uniform(.026,.047)*h
                n=norm(Y+d*.87+side*.43)
                u=norm(cross(d,n));v=cross(n,u)
                P=[q];T=[];C=[rgb('ffba58')];N=[n]
                for j in range(5):
                    angle=j*tau/5+a
                    ray=u*cos(angle)+v*sin(angle);perp=cross(ray,n)
                    idx=len(P)
                    for dx,dy,dz in ((.42,.31,.14),(.87,.33,.33),(1.,0,.29),(.78,-.38,.34),(.53,0,.044)):
                        P.append(q+size*(dx*ray+dy*perp+dz*n));C.append(rgb(tone)*(.76+.27*dx))
                        N.append(norm(n-ray*dz-perp*dy))
                    T.extend([(0,idx,idx+4),(idx,idx+1,idx+4),(idx+1,idx+2,idx+4),(idx+2,idx+3,idx+4),(idx+3,0,idx+4)])
                mesh(P,T,np.array(C),'Foliage',n=N)
                orb(q+n*.14*size,(size*.43,)*3,'ffc55e','Foliage',5,3)

def shade_mat(width):
    # Climbing branches meander through the horizontal trellis slats.
    rng=random.Random(seed_at())
    with breeze():
        for j in range(4):
            a=j*1.57+rng.uniform(-.39,.39)
            d=V(cos(a),sin(a),.028)
            t=cross(d,Z)
            line=[width*(d*.086*k+t*.065*sin(j+1.5*k)-Z*(.048+.071*sin(.79*k))) for k in range(6)]
            shoot(line,.0054,'536c39')
            for i,b in enumerate(line[1:]):
                s=(-1)**i
                blade(b,b+width*(d*.082+t*s*.153-Z*.052),.082*width,-Z,'77a546' if s>0 else '628642',i+j,'heart',7)

def distant_spray(p,width,height,depth,tone):
    # Wind-shaped crowns made of closed, interlocking boughs. Give the
    # trees along the cut a fringe of real folded leaflets. Horizon trees
    # get only the three scalloped volumes. The shared hills shader supplies
    # the pigment detail in object space, including on the back of a crown.
    rng=random.Random(seed_at(p))
    center=rgb(tone)*V(.523,.73,.504)
    with at(p):
        x,y,z=w(O)
        close=abs(z+44)<10.5 and abs(x-8.5)<19.
        pts=[];ns=[];c=[];tri=[]
        for j in range(5 if close else 3):
            r=width*(.247 if close else .284)
            extent=V(r,height*rng.uniform(.275,.411),depth*rng.uniform(.42,.62))
            pos=V(width*(j-1)*.207,height*(.056-.161*abs(j-1)),depth*.268*sin(j*3.9)) if j<3 else V(
                 width*(j-3.44)*.42,height*rng.uniform(-.354,-.083),depth*rng.uniform(-.24,.24))
            phase=rng.random()*6.28
            sides=10 if close else 6
            layers=3 if close else 2
            i0=len(pts)
            pts.append(pos+extent*Y);ns.append(Y);c.append(center*1.08)
            for l in range(layers):
                lat=pi*(l+1)/(layers+1)
                for k in range(sides):
                    a=phase+(k+.321*l)*tau/sides
                    n=V(cos(a)*sin(lat),cos(lat),sin(a)*sin(lat))
                    pt=pos+extent*(n*rng.uniform(.791,1.205)+Y*rng.uniform(-.172,.135))
                    pts.append(pt);ns.append(norm(n+.134*Y))
                    c.append(center*(rng.uniform(.842,1.086)+.222*n[1]))
                    u=i0+1+l*sides+k
                    v=i0+1+l*sides+(k+1)%sides
                    if not l:tri.append((i0,v,u))
                    else:tri.extend(((u-sides,v-sides,u),(u,v-sides,v)))
                    if l==layers-1:tri.append((u,v,i0+1+sides*layers))
            pts.append(pos-extent*Y);ns.append(-Y);c.append(center*.64)
            if close:
                for i in range(17):
                    a=tau*i/17+phase
                    ray=V(cos(a),rng.uniform(-.59,.63),sin(a))
                    root=pos+extent*.65*ray
                    side=norm(cross(ray,Y))
                    for k in (-1,0,1):
                        idx=len(pts)
                        end=pos+extent*(ray*rng.uniform(1.02,1.42)+side*.26*k+Y*rng.uniform(.05,.45))
                        mid=.458*root+.542*end
                        tangent=side*width*.043
                        pts.extend([root,mid-tangent,end,mid+tangent,mid+Y*.026*height])
                        ns.extend([norm(Y+ray*.69+side*b) for b in (0.,-.54,.13,.54,0.)])
                        c.extend([center*(b+.16*ray[1]) for b in (.66,.92,1.31,.93,1.1)])
                        tri.extend((idx+l,idx+(l+1)%4,idx+4) for l in range(4))
        mesh(pts,tri,np.array(c),'Hills',uv=[(-7.,0.)]*len(pts),n=ns)

def basin_flower(p,w0,kind):
    with at(p):
        for j in range(4):
            with at(y=90*j):
                blade(O,w0*V(.396,.102,0),w0*.185,Y,'ebabc9' if kind else '8091ce',j,'petal',6)
        orb((0,w0*.024,0),(w0*.143,)*3,'fff1b1','Foliage',6,4)

def sea_daisies(p,scale,seed,colour):
    """Short, cupped daisies with paired leaflets, pollen and a central floret."""
    rng=random.Random(seed)
    with at(p),breeze():
        for k in range(9):
            a=k*2.39996+seed
            d=V(cos(a),0,sin(a))
            tip=scale*(.14*d+Y*rng.uniform(.032,.102))
            blade(O,tip,.033*scale,Y+.28*d,rng.choice(['3d8048','79a63d','518b37']),a,'tooth',6)
        for k in range(6):
            a=k*2.39996+seed
            d=V(cos(a),0,sin(a))
            axis=norm(Y+d*.76)
            c=scale*(Y*rng.uniform(.09,.185)+d*rng.uniform(.031,.121))
            shoot([O,c*.6-Y*.011,c],.003*scale,'448340',4)
            u=norm(cross(axis,d));v=cross(axis,u)
            rad=scale*rng.uniform(.029,.044)
            pts=[];tri=[];ns=[];cs=[]
            for j in range(8):
                q=j*tau/8+.73*k
                ray=u*cos(q)+v*sin(q);across=cross(axis,ray)
                b=len(pts)
                for x,y,z in [(.04,0,0),(.6,-.24,.16),(.93,-.23,.32),(1,0,.36),(.93,.23,.32),(.6,.24,.16),(.65,0,.062)]:
                    pts.append(c+rad*(ray*x+across*y+axis*z))
                    ns.append(norm(axis-ray*z-across*y))
                    cs.append(rgb(colour)*(.74+.37*x))
                for l in range(6):tri.append((b+l,b+(l+1)%6,b+6))
            mesh(pts,tri,np.array(cs),'Foliage',n=ns)
            orb(c+axis*rad*.12,(rad*.59,rad*.41,rad*.59),'ffbb38','Foliage',8,5)
def station_border():
    from botanical import hydrangea
    state=rnd.getstate()
    rnd.seed(3692)
    for side in (-1,1):
        for j in range(10):
            x=-.676+.151*j
            z=side*(.253+.025*sin(j*1.56))
            sea_daisies((x,.31,z),.76+.18*cos(j*.82),j+side*30,
                ['fff2dc','fffaf3','fc8f83','ffb89d','fcd576'][j%5])
    for j in range(6):
        x=-.646+j*.258
        with at((x,.301,.089 if j%2 else -.072)),breeze():
            s=.232+.071*sin(j*2.24)
            border(.524,j+4.)
            shoot([O,Y*s],.004,'477139',5)
            with at(Y*s):hydrangea(.166+(j%3)*.026,j%2,1.51*j,27)
    for k in range(7):
        with at((-.683+k*.214+.028*sin(2*k),.316,.307)),breeze():
            path=[V(.032*sin(j*1.1+k)+j*.008*cos(k*3.1),(-.008*j-.0067*j*j)*(.79+.21*sin(k*2.3)),.044*j) for j in range([6,5,6,5,7,5,6][k])]
            path=[V(q[0],q[1] if j>2 else .019*sin(j*1.46),min(.146,q[2])) for j,q in enumerate(path)]
            shoot(path,.003,'47793c',4)
            for j in range(2,len(path)):
                for dx in [-1,1]:
                    blade(path[j],path[j]+V(dx*.057,-.033,.037),.029,Z+Y*.44,'82b24c' if j%2 else '61a453',k+j,'heart',6)
    rnd.setstate(state)
