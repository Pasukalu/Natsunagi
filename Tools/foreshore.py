"""Water-worn shingle and larger fissured granite shoulders."""
from studio import *

def rock(p,d,c,seed,small=False):
    rng=random.Random(seed);u=rng.uniform
    n=15 if small else 25
    # The toe sits below the sand. Upper sections get smoothly narrower
    # with a different axis and a weathered lip on the exposed side.
    profile=[(-.24,.67),(-.022,.97),(.14,1.),(.30,.84),(.417,.58),(.48,.28)] if small else [(-.25,.74),(-.03,.978),(.089,1.),(.146,.928),(.22,.916),(.308,.826),(.414,.622),(.499,.392),(.521,.19)]
    phase=u(-pi,pi);dx=u(-.29,.31);dz=u(-.19,.18);tilt=u(-.18,.18)
    mult=.44 if small else 1.
    tone=np.asarray(rgb(c) if isinstance(c,str) else c,dtype=float)
    pts=[];colors=[];tex=[];tri=[]
    for j,(y,radius) in enumerate(profile):
        for k in range(n):
            a=tau*k/n
            scallop=.096*sin(3*a+phase)+.062*cos(5*a-1.23*phase+y)+.041*sin(8*a+2*phase)
            sc=radius*(1+mult*(scallop+.047*sin(7*y+4*a)+u(-.024,.024)))
            x=sc*cos(a)*.5+dx*y
            z=sc*sin(a)*.5+dz*y
            height=y+mult*(tilt*x+.077*z+.04*sin(2.8*x+5.*z+phase)+.018*sin(10.*x+phase+6.*z))
            pts.append(V(x,height,z)*d)
            tex.append((-2. if small else -3.,height))
            dry=.90+.32*max(height,0)+.035*sin(3*a+phase)+.026*cos(7*a-3*y)
            if not small and j==3:dry*=.84
            if small:dry*=.78+.31*min(1,max(0,height)*4)
            colors.append(np.minimum(255,tone*dry))
            if j:
                q=(j-1)*n+k;b=(j-1)*n+(k+1)%n
                tri.extend([(q,q+n,b),(b,q+n,b+n)])
    grid=np.asarray(pts).reshape(-1,n,3)
    around=np.roll(grid,-1,axis=1)-np.roll(grid,1,axis=1)
    normals=unit(np.cross(np.gradient(grid,axis=0),around)).reshape(-1,3)
    top=grid[-1].mean(axis=0)+Y*d[1]*.016
    count=len(pts)
    pts.append(top);tex.append((tex[-1][0],.54));colors.append(colors[-1])
    for k in range(n):tri.append((count,count-n+(k+1)%n,count-n+k))
    mesh(pts,tri,np.array(colors),'Cliff',tex,np.vstack((normals,unit(normals[-n:].sum(axis=0)))))
    
def skerry(p,d,c,n):
    # Consume only the original rotation/tint choices in the shared island stream.
    a,b,t=r(-48,51),r(-11,17),r(-19,11)
    colour=tint(c,r(.893,1.107))
    seed=int((a+49)*6743)
    with at(p,a,b*.35,t*.35):
        rock(O,d,colour,seed)
    if d[0]>.94:
        rng=random.Random(seed+57)
        for j in range(2):
            angle=a+103+j*142
            q=V(.39*d[0]*cos(radians(angle)),-.034,.37*d[2]*sin(radians(angle)))
            with at(p+q,angle):
                rock(O,np.asarray(d)*V(.61,.51 if j else .65,.57),colour*(np.array([.89,.97,.95]) if j else np.array([1.02,.99,.96])),seed+17+j)

def shingle(p,size,colour,index):
    seed=int(abs(w(p)[0]*5783)+index*3171)
    rng=random.Random(seed)
    with at(p,rng.uniform(-180,180)):
        rock(O,(size,.50*size,rng.uniform(.62,.91)*size),colour,seed,True)
        if size>.117 and index%3!=1:
            for j in range(2):
                scale=size*rng.uniform(.21,.41)
                with at((size*rng.uniform(.44,.73),-.0007,size*(j-.5)*.53),rng.uniform(24,140)):
                    rock(O,(scale,scale*.55,scale*.83),np.array(colour)*(.93+j*.14),seed+j+9,True)
