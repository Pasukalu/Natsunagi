"""Mugi, the post-office calico. A single draw: the cat's UVs are motion weights."""
from props import *
import studio

def patch(part,zone,y=None):
    part.uv[:,0]=zone
    if y is not None:part.uv[:,1]=y
    return part

def calico(p,y=0):
    with batch('25 Mugi'),at(p,y):
        meta['cat']=dict(n='Mugi',p=w((-.074,.173,-.072)).tolist(),y=yaw(),d=[.549,.32,.371])
        mat='Calico';off='fff3da';ear='db8435';dark='493931';cinnamon='a76534'
        def oval(pos,d,c,n=15,m=9,zone=0,e=1):
            return patch(orb(pos,d,c,mat,n,m,e),zone)
        def line(pts,radius,c,n=6,zone=0):
            cord(pts,radius,c,mat,n)
            return patch(studio.groups[studio.group,mat][-1],zone)
        def taper(points,radii,c,n=8,zone=0):
            # Parallel-transported rings, with tapered, rounded ends. The
            # original longitudinal motion coordinate follows the new tail.
            pts=np.asarray(points)
            p=[];t=[];ns=[];uv=[];rgt=None
            for i,centre in enumerate(pts):
                j=max(0,i-1);k=min(len(pts)-1,i+1)
                delta=pts[k]-pts[j]
                axis=norm(delta)
                slope=(radii[k]-radii[j])/max(.00001,np.linalg.norm(delta))
                if rgt is None:rgt=norm(cross(axis,Y if abs(axis[1])<.94 else Z))
                across=norm(cross(rgt,axis))
                rgt=norm(cross(axis,across))
                for l in range(n):
                    theta=tau*l/n
                    radial=cos(theta)*rgt+sin(theta)*across
                    p.append(centre+radii[i]*radial);ns.append(norm(radial-axis*slope))
                    uv.append((zone,i/(len(pts)-1)))
                    if i:
                        a=(i-1)*n+l;b=(i-1)*n+(l+1)%n
                        t.extend(((a,a+n,b),(b,a+n,b+n)))
            return mesh(p,t,c,mat,uv,ns)
        # A single asymmetrical back. The flank rounds forward at the
        # haunch, and the breast narrows behind the sleeping head.
        body=oval((.038,.138,.045),(.566,.267,.319),off,56,34,1,.914)
        local=(body.p-studio.T)@studio.M
        x=local[:,0];u=(x-.038)/.283
        dz=(local[:,2]-.045)
        local[:,2]=.045+dz*(.91+.14*u)-.078*u*u
        local[:,1]=.0034+(local[:,1]-.0034)*(1.+.057*np.sin(3.35*u+.14))
        local[:,1]=np.maximum(.0025,local[:,1])
        n=body.n@studio.M
        n[:,0]+=(.156*u-.14*dz)*n[:,2]/.283-.194*.14*np.cos(3.35*u+.14)*n[:,1]/.283
        body.n=unit(n)@studio.M.T;body.p=local@studio.M.T+studio.T
        # Tucked hind leg and back paw visible between the shoulder and tail.
        with at((.153,.108,-.081),y=-16,z=-23):
            oval(O,(.197,.169,.132),bone,30,18,1,.92)
            oval((-.046,-.065,-.014),(.166,.081,.12),bone,24,13,0,.84)
        # Relaxed forelegs. One pad turns outwards, the other rests on the mat.
        for j,x in enumerate((-.209,-.088)):
            side=(-1,1)[j]
            with at((x,.046,-.157-.008*j),y=-6+19*j,z=side*3):
                oval((0,.008,.038),(.118,.10,.174),bone,30,17,0,.809)
                with at((0,.001,-.047),x=23 if j else -7):
                    oval(O,(.118,.08,.103),'fff2d9',28,16,0,.897)
                    for k in (-1,0,1):
                        with at((k*.032,.002,-.043+.007*abs(k)),y=-14*k):
                            oval(O,(.043-.004*abs(k),.055,.056),iv,17,11,0,.91)
                            if j:oval((0,-.018,-.018),(.022,.014,.014),'dc9581',12,7)
                    if j:
                        oval((0,-.028,-.019),(.056,.021,.036),'d88b7d',18,9)
                        for k in (-1,1):oval((k*.016,-.029,-.007),(.033,.017,.022),'dc9880',13,8)
        with at((-.11,.127,-.057),x=12,z=-9):
            oval(O,(.281,.107,.239),'ae3421',28,15)
            with at((.122,-.022,-.091)):
                oval((0,.026,.006),(.017,.022,.014),brass,14,8)
                oval(O,(.043,.044,.043),'e7a249',22,12)
                oval((0,.002,0),(.046,.005,.046),'ffd071',22,6)
                oval((0,-.005,-.021),(.008,.007,.004),dark,10,6)
                line([(0,-.005,-.021),(0,-.012,-.019),(0,-.018,-.013)],.00145,dark)
        # A lightly tilted cheek rests into the crossed paws.
        with at((-.155,.173,-.107),8,5,-9):
            oval(O,(.317,.248,.263),bone,54,34,2,.939)
            for j in (-1,1):
                coat=dark if j>0 else ear
                # Rounded, thick ear cup with recessed salmon lining. The
                # inside and outside rings meet at the same folded rim.
                with at((j*.096,.075,.008),-j*17,-5,-j*17):
                    rim=[(-.063,.004),(-.057,.028),(-.043,.055),(-.029,.078),(-.015,.099),
                         (-.007,.107),(.002,.109),(.011,.105),(.028,.086),(.046,.061),
                         (.059,.031),(.065,.006),(.051,-.006),(.023,-.013),(-.024,-.014),(-.05,-.008)]
                    count=len(rim)
                    P=[];N=[];T=[];C=[]
                    for level,(size,z0,hue) in enumerate(((.035,.056,coat),(.79,.04,coat),
                        (1.,.003,coat),(.954,-.022,coat),(.805,-.034,tint(coat,.21,iv)),
                        (.698,-.032,'f1b9a2'),(.604,-.022,'de8f78'),(.226,-.018,'b8675a'),(0.,-.017,'b06a57'))):
                        for k,(xx,yy) in enumerate(rim):
                            x1=xx*size;y1=.036+(yy-.036)*size
                            z1=z0*(1.-.61*max(0,y1/.11))-.012+.055*y1
                            P.append((x1,y1,z1));C.append(rgb(hue))
                            out=norm(V(xx,(yy-.034)*.6,0))
                            N.append(norm((out if level<5 else -.54*out)*(.01 if size<.1 else 1)+
                                          Z*(1.4,.71,.08,-.41,-1.2,-1.,-.68,-.93,-1.)[level]))
                            if level:
                                a=(level-1)*count+k;b=(level-1)*count+(k+1)%count
                                T.extend(((a,b,a+count),(b,b+count,a+count)))
                    mesh(P,T,np.array(C),mat,[(3,0)]*len(P),N)
                    for k in range(5):
                        x0=(k-2)*.012
                        taper([(x0,.013,-.042),(x0*.94,.024,-.04),(x0*.88,.032+.005*sin(k*3.46),-.037)],
                              [.0028,.0017,.0001],iv,5,3)
                # Eyelid and lash taper, following the surface of the cheek.
                ts=np.linspace(0,1,19)
                taper([(j*(.026+.065*t),-.010-.009*sin(t*pi)-.001*t,
                        -.132+.0238*t**1.53) for t in ts],
                      [.00047+.00305*sin(pi*t)**.5 for t in ts],'472b24',8,4)
                oval((.076*j,-.037,-.111),(.035,.009,.006),'ecab91',16,8,4)
                oval((.018*j,-.043,-.122),(.049,.034,.027),'fff7e3',20,12,4)
                for k in range(3):
                    xx=.037+.007*(k%2);yy=-.034-.008*k
                    z=-.13+.002*k
                    oval((j*xx,yy,z),(.0039,.003,.003),'986755',9,6,4)
                    ts=np.linspace(0,1,12)
                    taper([(j*(xx+.002+(.144-.012*k)*t),yy+(.042-.028*k)*t-.021*t*t,
                            z-.025*t+.016*t*t) for t in ts],
                          [.00086*(1-t)**.57+.00017 for t in ts],'826351',5,4)
                taper([(j*.029*t,-.048-.008*sin(t*pi)+.0005*t,-.137+.005*t*t) for t in ts],
                      [.00153-.00091*t**4 for t in ts],'744235',6,4)
            line([(0,-.037,-.138),(0,-.049,-.137)],.00155,'733f37',6,4)
            nose=oval((0,-.034,-.137),(.025,.015,.013),'b55f51',22,12,4,.85)
            v=(nose.p-studio.T)@studio.M
            v[:,0]*=1.+(v[:,1]+.034)*54
            nose.p=v@studio.M.T+studio.T
            oval((-.003,-.031,-.143),(.009,.003,.002),'efaa95',12,6,4)
        # Rounded tail passes along the pad without intersecting the forefeet.
        ctrl=np.array([(.182,.126,.113),(.456,.084,.082),(.347,.047,-.253),(.087,.047,-.199)])
        def b(t):return (1-t)**3*ctrl[0]+3*t*(1-t)**2*ctrl[1]+3*t*t*(1-t)*ctrl[2]+t**3*ctrl[3]
        curve=[b(t) for t in np.linspace(0,1,45)]
        radii=[.042+.012*sin(pi*t)-.003*t for t in np.linspace(0,1,45)]
        direction=norm(curve[-1]-curve[-2])
        for theta in np.linspace(.15,pi*.5,8):
            curve.append(b(1)+direction*.039*sin(theta));radii.append(.039*cos(theta))
        taper(curve,radii,iv,20,5)
    cam('75 A warm counter',(-4.846,1.271,.543),(-5.614,1.142,-.481),48)
    cam('76 Mugi',(-5.164,1.313,.314),(-5.497,1.112,-.398),48)
    cam('77 A cat at dusk',(-5.323,1.163,.163),(-5.542,1.126,-.45),59,dusk=True)
