"""One trajectory defines the lip, moving film, droplets and wave source."""
from studio import *

def pour(start, end, radius, name):
    a,b=np.asarray(start),np.asarray(end)
    # Horizontal launch into gravity. A short inlet lies inside the bamboo bore.
    fall=a[1]-b[1]
    meta[name]=w(b).tolist()
    drift=(b-a)*V(1,0,1)
    rows=32
    sides=18
    pts=[];uv=[];tri=[];ns=[]
    for j in range(rows+1):
        t=-.101+1.111*j/rows
        p=a+drift*t-Y*fall*(.16*t+.84*t*t)
        forward=norm(drift-Y*fall*(.16+1.68*t))
        across=norm(cross(X,forward))
        width=radius*(.93/(1+5*max(0.,t))**.342+.12)
        for k in range(sides+1):
            theta=k*tau/sides
            n=cos(theta)*X+sin(theta)*across
            pts.append(p+n*width*(1+.062*cos(3*theta+t*5)+.032*sin(theta*7-t*11)))
            ns.append(n);uv.append((k/sides,t))
            if k*j:
                h=len(pts)-1;u=h-sides-1
                tri.extend(((u-1,h-1,u),(u,h-1,h)))
    mesh(pts,tri,'ffffff','Rill',uv,ns)
    # Small bubbles are drawn in this same pass. UV.y encodes release phase.
    with at(b):
        for k in range(14):
            o=orb(O,(.0032+.0047*(k%4)/3, .0038+.0054*(k%4)/3,.0032+.0047*(k%4)/3),'f1fffc','Rill',7,4)
            o.uv[:,0]=k*.61803399
            o.uv[:,1]=3.+k/14.

