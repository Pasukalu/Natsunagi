"""Hand-set stone path, iris bank and hollow bamboo fittings at Shione."""
from props import *

def path_stones(centres):
    # Intersect an uneven oval with the perpendicular bisectors of adjacent
    # stones. Each neighbouring pair shares a real open gravel joint.
    rng=random.Random(7653)
    u=rng.uniform
    centres=np.array(centres)
    for j,(x,z) in enumerate(centres):
        n=32;ph=u(-pi,pi);h=u(.041,.063);slope=u(-.017,.017)
        col=rgb(rng.choice(['aea690','a19783','999485','868b83','b2aa97','a9a392']))
        ring=[]
        for k in range(n):
            a=k*tau/n
            d=np.array([cos(a),sin(a)])
            rad=.503+.045*sin(3*a+ph)+.023*cos(5*a-ph)+u(-.022,.022)
            for b in centres-centres[j]:
                dist=np.linalg.norm(b)
                if d@b>0:rad=min(rad,(.5*dist-u(.022,.036))*dist/(d@b))
            ring.append(d*rad)
        ring=np.array(ring)
        # Multiple bevels, tucked-in foot and slightly crowned walking face.
        profiles=[(.92,-.034,.87,0.),(.99,.006,.74,.38),(1.,h-.024,.48,.54),
                  (.989,h-.012,.29,.72),(.956,h-.003,.16,.97),(.898,h,.06,.98),
                  (.69,h+.002,.027,1.),(.37,h+.004,.015,.975)]
        vs=[];uv=[];colors=[];idx=[]
        nick=[u(-.006,.002) for k in range(n)]
        for i,(scale,y,moss,gain) in enumerate(profiles):
            for k,ab in enumerate(ring):
                dx,dz=ab*scale
                top=y+slope*dx+.005*dz+.003*sin(7*dx+ph)*cos(5*dz)+nick[k]*(1-abs(3-i)*.23)
                vs.append((x+dx,top,z+dz))
                uv.append((moss*(.67+.28*cos(k*.65+ph)),.13+.48*max(0,1.-i*.23)))
                colors.append(col*(gain*.72+.28)*u(.965,1.032))
                if i:
                    a=(i-1)*n+k;b=(i-1)*n+(k+1)%n
                    idx.extend([(a,a+n,b),(b,a+n,b+n)])
        grid=np.array(vs).reshape(-1,n,3)
        normals=unit(np.cross(np.gradient(grid,axis=0),np.roll(grid,-1,axis=1)-np.roll(grid,1,axis=1))).reshape(-1,3)
        center=len(vs);vs.append((x,h+.005,z));colors.append(col);uv.append((.017,.153))
        for k in range(n):idx.append((center,center-n+(k+1)%n,center-n+k))
        mesh(vs,idx,np.array(colors),'Roji',uv,np.vstack((normals,Y)))
        # Cast-off leaves lie on the flat centre, clear of the walking bevel.
        if j%3==1:
            with at((x+.023,h+.008,z+.051),j*131):
                for a in (-76,-39,0,39,76):
                    with at(y=a):
                        l=.076-.00049*abs(a)
                        from greenery import pinna
                        pinna(O,V(0,.003,l),.012,Y,rng.choice(['c46c34','ad6023','bd9035']))
                pipe(O,-Z*.033,.0012,'79432a',n=5)
    # Actual tumbled shingle, concentrated in the seams and at the verge.
    for k in range(840):
        x,z=centres[k%len(centres)]
        a=u(0,tau);r0=u(.369,.824);x+=r0*cos(a);z+=r0*sin(a)
        if z< -19.19 or x> -9.48 or z> -11.19:continue
        if np.min(np.linalg.norm(centres-[x,z],axis=1))<.355:continue
        shingle((x,-.002,z),u(.024,.094),rng)
    for j in range(110):
        x=u(-15.9,-9.47);z=u(-19.16,-11.22)
        if np.min(np.linalg.norm(centres-[x,z],axis=1))<.58 or (x+14.293)**2+1.33*(z+16.417)**2<4.5:continue
        shingle((x,-.009,z),u(.077,.244),rng)

def shingle(p,size,rng):
    with at(p,rng.uniform(0,360)):
        c=rng.choice(['bbb398','a8a494','888377','686962','969586','777569'])
        q=orb(O,(size,size*rng.uniform(.41,.71),size*rng.uniform(.42,.93)),c,'Roji',9,5,.859)
        q.uv[:]=(.12,.41)
        q.c=rgb(c)*np.clip(.68+.41*q.n[:,1:2],.34,1.02)

from iris3d import iris

def bamboo_tube(a,b,radius):
    a,b=np.array(a),np.array(b)
    length=np.linalg.norm(b-a);n=36
    with at(a,mat=aligned(a,b)):
        # Rings on a continuous tapered green culm and a real hollow cut end.
        prof=[(.99,-.002)]
        for t in (.055,.343,.677,.959):
            for offset,w0 in [(-.176,.973),(-.062,1.059),(.011,1.087),(.061,1.076),(.112,.967)]:
                prof.append((w0,t*length+offset*radius))
        prof.extend([(.962,length-.004),(.957,length),(.772,length),(.747,length-.003),(.745,length-radius*1.49),(0,length-radius*1.51)])
        q=lathe(O,[(rad*radius,y) for rad,y in prof],'819442','Bamboo',n)
        col=[]
        for j,(rad,y) in enumerate(prof):
            if j>=len(prof)-2:tone='2e361b'
            elif j>=len(prof)-4:tone='d6bd78'
            elif rad>1.08:tone='c0b462'
            elif rad>1.01:tone='67652f'
            else:tone='81954b'
            for k in range(n+1):
                t=k*tau/n
                col.append(rgb(tone)*(.893+.057*cos(t*7.0)+.063*sin(t*3.0)+.071*sin(11*t+.31*y)+.063*y/length))
        q.c=np.array(col)
        q.uv[:,1]/=max(.043,radius)*tau

def lash(p,rad):
    with at(p):
        ts=np.linspace(0,4.72*tau,100)
        laid_line([(rad*cos(a),.00268*a,rad*sin(a)) for a in ts],.0082,'91643b','Wood',9)
        for i in (-1,1):
            cord([(i*.02,.082,-rad),(i*.007,.041,-rad-.012),(-i*.013,.006,-rad),
                  (-i*.021,-.018,-rad-.024),(-i*.009,-.055,-rad-.032)],.006,'61452d','Wood',7)
        orb((0,.04,-rad-.011),(.04,.032,.031),'7d522d','Wood',10,6)
