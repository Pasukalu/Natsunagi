"""Nishikigoi and waterlilies for the garden pool, in metres."""
from props import *

def lily(rad,k):
    n=48
    # A cordate notch. The rim flutes and lifts subtly; veins follow the same surface.
    def point(a,f):
        t=abs(a-pi)
        notch=.21*np.exp(-t*t/.084)
        d=rad*f*(.959+.023*cos(9*a+k)+.011*cos(17*a)-notch)
        h=.003+.006*f**2+.006*f**3*sin(a*6+k)+.0024*f*sin(a*14)
        return V(d*cos(a),h,d*.933*sin(a))
    pts=[point(0,0)];cols=[rgb('a1bf5b')];tri=[]
    base=rgb(['649745','528844','74a949','4b8146'][k%4])
    for j,f in enumerate([.203,.592,.882,.964,1.]):
        for i,a in enumerate(np.linspace(-pi+.119,pi-.119,n+1)):
            p=point(a,f)
            pts.append(p)
            cols.append(base*(1.04-.253*f+.29*(j==4)+.056*cos(7*a))+.16*rgb('b5c042')*(j==4))
            b=len(pts)-1
            if i:
                if not j:tri.append((0,b,b-1))
                else:tri.extend([(b-n-2,b-n-1,b),(b-n-2,b,b-1)])
    mesh(pts,tri,np.array(cols),'Foliage',n=unit(np.array(pts)*V(-1.2,0,-1.2)+Y))
    for a in np.linspace(-pi+.246,pi-.246,15):
        row=[]
        for f in [.019,.203,.59,.843]:
            p=point(a,f)+Y*.00085
            s=V(-sin(a),0,cos(a))*.00154*(1.-f)
            row.extend([p-s,p+s])
        mesh(row,[(i,i+1,i+2) for i in range(6)],'99b958','Foliage',n=Y)
    for a in [1.762,2.081,-.395]:
        orb(point(a,.581)+Y*.002,(.009,.005,.009),'bee2ce','Glass',9,4)
    if k not in (3,9):return
    for j in range(3):
        count=12-j*2
        for m in range(count):
            with at((0,.009+j*.009,0),360*m/count+29*j,z=18+22*j):
                pts=[];cols=[];tri=[]
                for a in range(7):
                    f=a/6
                    for b in range(5):
                        t=b*.5-1
                        pts.append((.008+(.096-.021*j)*f,.011*t*t*sin(f*pi)+.006*f*f,.023*sin(pi*f)**.67*t))
                        cols.append(rgb('ffffdf')*(1-f)+rgb(['f3b0b6','f07891','e15e77'][j])*f)
                        if a and b:
                            u=len(pts)-1
                            tri.extend([(u-6,u-5,u),(u-6,u,u-1)])
                g=np.array(pts).reshape(-1,5,3)
                mesh(pts,tri,np.array(cols),'Foliage',n=unit(crossgrid(g)+Y*.000115).reshape(-1,3))
    orb((0,.067,0),(.033,.036,.033),'ffbd40','Glaze',16,8)
    for a in np.linspace(0,tau,15,endpoint=False):
        orb((.012*cos(a),.081,.012*sin(a)),(.004,.016,.004),'ffce50',n=6,m=4)

def crossgrid(g):
    return np.cross(np.gradient(g,axis=1),np.gradient(g,axis=0))

def carp(fish,scale):
    # Track and spine weight live in UV0. The fragment shader samples the skin
    # in continuous, undeformed body coordinates, across the dorsal seam.
    def part(p,t,col,n):
        v=np.asarray(p)*scale
        uv=np.column_stack([np.full(len(v),fish),np.clip((.081-v[:,0])/.42,0,1)])
        mesh(v,t,col,'Carp',uv,n)
    def eye(p,d,col):
        o=orb(p*scale,d*scale,col,'Carp',12,7)
        o.uv[:]=[fish,0]
    # Cubic B-spline sampled at 34 stations from the peduncle to the lips.
    spine=np.array([[-.26,.009,.006],[-.229,.012,.008],[-.198,.015,.01],
        [-.143,.024,.019],[-.083,.034,.034],[.007,.042,.045],[.081,.042,.047],
        [.142,.035,.042],[.181,.026,.033],[.211,.012,.016],[.216,.007,.01],[.217,.001,.001]])
    rings=[]
    for j in range(1,len(spine)-2):
        for f in (0,.3333,.6667):
            rings.append(V((1-f)**3,4-6*f*f+3*f**3,1+3*f+3*f*f-3*f**3,f**3)@spine[j-1:j+3]/6)
    pts=[];tri=[];shadow=[];st=[]
    n=22
    for k,(x,h,d) in enumerate(rings):
        for j in range(n):
            a=j*tau/n
            pts.append((x,h*cos(a),d*sin(a)))
            if k:
                b=k*n+j;r0=k*n+(j+1)%n
                tri.extend([(b-n,r0,b),(b-n,r0-n,r0)])
        shadow.extend([(x,-.051,-d*1.12),(x,-.051,d*1.12)])
        if k:st.extend([(2*k-2,2*k-1,2*k),(2*k-1,2*k+1,2*k)])
    grid=np.array(pts).reshape(-1,n,3)
    norms=unit(np.cross(np.roll(grid,-1,axis=1)-np.roll(grid,1,axis=1),np.gradient(grid,axis=0)))
    part(pts,tri,'000000',norms.reshape(-1,3))
    part(shadow,st,'24443d',Y)
    def fin(a,b,c,d,colour,normal):
        pts=[];tri=[];cols=[]
        for j in range(10):
            t=j/9
            foot=a*(1-t)+b*t
            tip=c*(1-t)+d*t-X*.026*sin(t*pi)
            for k in range(5):
                u=k*.25
                pts.append(foot*(1-u)+tip*u+normal*(.005*sin(u*pi)+.0017*(j%2)*u))
                cols.append(rgb(colour)*(.844+.15*u+.067*(j%2)))
                if j and k:
                    i=len(pts)-1;tri.extend([(i-6,i-1,i),(i-6,i,i-5)])
        part(pts,tri,np.minimum(255,np.array(cols)),normal)
    for s in (-1,1):
        fin(V(-.191,0,.002*s),V(-.213,0,.004*s),V(-.299,.005,0),V(-.34,.007,.062*s),'f5d7a3',Y)
        fin(V(.091,0,.035*s),V(.029,0,.031*s),V(.061,-.003,.078*s),V(-.016,.009,.084*s),'fff4cd',Y)
        fin(V(-.081,0,.021*s),V(-.103,0,.016*s),V(-.115,-.011,.049*s),V(-.147,-.004,.041*s),'efe6c9',Y)
        eye(V(.166,.012,.031*s),V(.022,.019,.016),'d1a047')
        eye(V(.168,.014,.034*s),V(.015,.015,.013),'192936')
        eye(V(.171,.019,.037*s),V(.005,.005,.005),'ffffff')
        part([(.205,-.004,.011*s),(.207,-.007,.01*s),(.212,-.01,.032*s),(.202,-.013,.04*s)],
             QUAD,'deb489',Y)
    fin(V(-.137,.019,0),V(.056,.037,0),V(-.153,.032,0),V(.019,.053,0),'f4e2bb',Z)
    eye(V(.212,-.003,0),V(.012,.013,.026),'e6987a')

def feeder():
    saved=rnd.getstate()
    rnd.seed(452)
    with batch('38 Fish food'),at((-12.196,.0,-16.227),90):
        cyl((0,.083,0),.16,.173,'857c67','Stone',12)
        board((0,.436,0),(.114,.762,.118),nut)
        arch((0,.8,0),(.413,.047,.352),.035,oak,'Wood')
        arch((0,.827,0),(.378,.012,.317),.031,bark)
        lathe(O,[(.083,.834),(.106,.854),(.121,.921),(.12,.926),(.109,.921),(.094,.862),(0,.858)],'c65331','Glaze',36)
        torus((0,.922,0),.116,.004,'fac581',n=36,h=6)
        orb((0,.884,0),(.213,.065,.21),'af6431',n=22,m=10)
        for i in range(67):
            a=i*2.39996;d=.099*sqrt(i/67)
            orb((d*cos(a),.916-.021*(d/.099)**2,d*sin(a)),(.021,.015,.018),choice(['e9b45b','db8633','f4ce77']),n=8,m=4)
        for s in (-1,1):
            pipe((0,.663,0),(.169*s,.786,0),.029,nut,'Wood',7)
        # A swimming carp inlay on the front of the box.
        arch((0,.699,-.129),(.281,.132,.018),.017,'f1dab0',axis='z')
        pipe((0,.771,-.129),(0,.795,-.129),.015,brass,n=7)
        orb((-.006,.697,-.14),(.139,.058,.009),'d64a23',n=18,m=7)
        mesh([(.044,.697,-.14),(.101,.733,-.14),(.09,.697,-.14),(.101,.66,-.14)],QUAD,red,'Foliage',n=-Z)
        orb((-.048,.704,-.144),(.012,.012,.005),ink,n=9,m=4)
        solid((0,.415,0),(.363,.83,.297),'Koi feeding stand')
        meta['comfort'].append(dict(n='Feed koi',index=3,p=w((0,.9,0)).tolist(),d=[.363,.169,.299],y=yaw(),label='撒鱼食 · Feed koi'))
    with batch('22 Shione garden'):
        for j in range(14):
            o=orb((-14.293,.112,-16.417),(.022,.018,.024),'ffc77b','Carp',8,5)
            o.uv[:]=[10+j,0]
    rnd.setstate(saved)

