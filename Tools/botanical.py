"""Near-field hydrangeas and fern rosettes, grown from the same root as
the parent border. Coordinates below are local to a stem. Static leaves
and petals share the two-sided garden draw already in the scene."""
from studio import *

def hydrangea(size,idx,phase,count=58):
    rng=random.Random(round(phase*12195))
    from greenery import blade
    # Closed leaves: serrated tips, rolled shoulders and a lighter spine.
    for j in range(6 if count>=50 else 3 if count>18 else 0):
        with at((0,-.234*size,0),y=phase+j*137.51,z=8 if j%2 else -10):
            blade(O,V(.998,-.06,.094*sin(phase+j))*size,.339*size,Y+.33*Z*sin(j+phase),
                  ('628b42','7d9f46','4f8049')[j%3],phase+j,'tooth',11)
    # Individual four-petalled florets, wrapping down past the equator.
    for i in range(count):
        h=1.-1.537*(i+.5)/count
        angle=i*2.399963+phase
        d=sqrt(1-h*h)
        n=V(cos(angle)*d,h,sin(angle)*d)
        t=norm(cross(n,Z));u=cross(n,t)
        c=n*size*V(.397,.354,.397)*rng.uniform(.938,1.061)
        shade=rng.uniform(.155,.48)+max(0,h)*.319
        base=rgb('4c60bd' if not idx else 'aa569a')*(1-shade)+shade*rgb('c3d9fe' if not idx else 'ffc7cd')
        p=[];col=[];faces=[];normals=[];pattern=[]
        # Cupped sepals with a broad curved shoulder and narrower throat.
        # Keep the simpler outline on secondary rosettes below the canopy.
        outline=[(0.,.012,0.,.77),(.4,.139,.442,.95),(.813,.236,.472,1.06),
                 (1.026,.229,.072,1.11),(.916,.188,-.334,1.064),
                 (.693,.134,-.487,1.),(.32,.09,-.369,.91)] if count>=50 else [
                 (0.,.012,0.,.78),(.527,.173,.494,.97),(.973,.238,.276,1.08),
                 (.965,.221,-.308,1.095),(.435,.128,-.469,.959)]
        root=norm(n*.76+Y*.431)
        for j in range(4):
            a=angle+j*pi/2+.083*sin(phase+i*3.77+j*1.001)
            f=cos(a)*u+sin(a)*t
            b=cross(n,f)
            k=len(p)
            scale=size*rng.uniform(.109,.149)*sqrt(58/count)
            tilt=.091*sin(i*2.11+j*1.61)
            for x,y,z,m in outline:
                p.append(c+(f*x+n*(y+tilt*x+.094*abs(z))+b*z)*scale)
                col.append(np.minimum(base*m+V(5.,4.,0.)*x,252))
                normals.append(norm(root+f*(.356*x-.28-tilt)-b*(.58*z)))
                pattern.append((-4.-min(1.,x),z*2.01))
            # Sink a centre into each broad sepal for a cupped highlight.
            if count>=50:
                m=len(p)
                p.append(c+(f*.605+n*(.043+.58*tilt))*scale)
                col.append(base*.994);normals.append(norm(root-f*.073))
                pattern.append((-4.605,0.))
                faces.extend((m,k+l,k+(l+1)%len(outline)) for l in range(len(outline)))
            else:faces.extend((k,k+l,k+l+1) for l in range(1,len(outline)-1))
        k=len(p)
        for j in range(4):
            ray=t*cos(j*pi/2)+u*sin(j*pi/2)
            p.append(c+size*(.024*n+.0159*ray))
            col.append(rgb('fbdf86' if j%2 else 'fff4cd'))
            normals.append(norm(root+.307*ray))
            pattern.append((-5.,0.))
        p.append(c+size*.046*n)
        col.append(rgb('fff1ba'));normals.append(root);pattern.append((-5.,0.))
        faces.extend((k+4,k+j,k+(j+1)%4) for j in range(4))
        bloom=mesh(p,faces,np.array(col),'Foliage',n=normals)
        bloom.surface=np.asarray(pattern)

def fern(h):
    for j in range(7):
        with at(y=j*137.52,x=0):
            def stem(t):
                return h*V((.471+.027*j)*t,.83*t-.49*t*t+.056*(j%3)*t,.037*sin(t*6+j))
            mid=[stem(k/13) for k in range(14)]
            ridge=[];faces=[];colors=[]
            for k,x in enumerate(mid):
                width=.0073*h*(1-k/15)
                ridge.extend((x+Z*width,x-Z*width))
                colors.extend([rgb('adba53')]*2)
                if k:
                    i=2*k;faces.extend([(i-2,i-1,i),(i-1,i,i+1)])
            for k in range(11):
                t=.093+k*.084
                w0=h*(.189-.099*t)*sin(pi*t)**.54
                for s in (-1,1):
                    i=len(ridge)
                    base=stem(t+.018*s)
                    tip=base+V(.092*h,.042*h,w0*s)
                    mid=(base+tip)*.5+Y*.016*h
                    ridge.extend([base,mid-X*.027*h,tip,mid+X*.019*h,mid+Y*.009*h])
                    faces.extend([(i,i+1,i+4),(i+1,i+2,i+4),(i+2,i+3,i+4),(i+3,i,i+4)])
                    colors.extend([rgb('357044'),rgb('73a449'),rgb('c4d554'),rgb('699736'),rgb('99bf44')])
            mesh(ridge,faces,np.array(colors),'Foliage',n=norm(Y+.175*X))

