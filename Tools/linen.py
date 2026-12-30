"""Tailored summer bedding, all sizes in metres. Keep the two pickup pivots."""
from props import *
def patch(p,uv,c,mat='Quilt',reverse=False):
    a,b=p.shape[:2]
    j=np.arange(a*b).reshape(a,b)[:-1,:-1].ravel()[:,None]
    faces=np.vstack((j+[0,b,b+1],j+[0,b+1,1]))
    n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    if reverse:n=-n;faces=faces[:,::-1]
    return mesh(p.reshape(-1,3),faces,c,mat,uv.reshape(-1,2),n.reshape(-1,3))
def rim(p):
    return np.vstack([p[0],p[1:,-1],p[-1,-2::-1],p[-2::-1,0]])
def close_side(top,low,c):
    a=rim(top);b=rim(low)
    outward=unit(np.cross(np.roll(a,-1,axis=0)-np.roll(a,1,axis=0),b-a))
    m=(a+b)*.5+.009*outward
    side=np.stack([a,m,b])
    patch(side,side[:,:,[0,1]],c,'Linen',True)
def pillow(i):
    # Two tailored panels, pinched into a narrow welt. Pressure radiates
    # out from each corner, with a shallow head hollow across the centre.
    u,v=np.meshgrid(np.sin(np.linspace(-1.55,1.55,63)),np.sin(np.linspace(-1.55,1.55,41)))
    a,b=np.abs(u),np.abs(v)
    q=2.16*i
    loft=np.maximum(0,(1-a**4.3)*(1-b**3.6))**.44
    x=.433*u*(1-.021*b**5+.014*np.cos(6*v+q)*a**6)
    z=.237*v*(1-.022*a**6+.032*np.sin(5*u+q)*b**5)
    tuck=.006*np.sin(17*u+5*v+q)*b**4+.004*np.sin(13*v+2*u)*a**5
    pleat=.006*np.cos(50*u+5*v+q)*b**6+.005*np.sin(30*v+6*u)*a**5
    for j in (-1,1):
        for k in (-1,1):
            t=1-j*u;s=1-k*v
            pleat-=.026*np.exp(-((s-1.32*t-.06)**2/.005)-(s+t)*2.7)
    base=.003*np.sin(4*u+q)*v+tuck+.023*(a*b)**5-.009*b**2
    up=base+loft*(.124-.039*np.exp(-4.8*(u*u+.68*v*v))+pleat)
    down=base-loft*(.104+.016*(u*u+v*v))
    down=np.maximum(down,-.105+.002*np.sin(22*v))
    case='fff8e7' if not i else 'ffefdf'
    uv=np.stack((u+4*i,v),axis=-1)
    for y,flip in [(up,False),(down,True)]:
        patch(np.stack([x,y,z],axis=-1),uv,case,'Case',flip)
    edge=rim(np.stack([x,base,z],axis=-1))
    cord(edge,.0045,['41667b','ac6059'][i],'Linen',7)
    line=edge.copy();line[:,1]+=.0038
    cord(line,.0019,'ffebc1','Linen',5)
def bedding(x,z,i):
    c=['406982','bc6760'][i]
    u,v=np.meshgrid(np.linspace(-1,1,89),np.linspace(-1,1,113))
    a,b=np.abs(u),np.abs(v)
    ph=1.91*i
    # Cross-stitch depressions on the bias, with slack fabric gathered
    # near the edges. Seams and print follow the displaced coordinates.
    s=u+.011*np.sin(6.1*v+ph)+.006*np.sin(13*v+u*3)
    t=v+.012*np.sin(5.3*u+ph)+.005*np.cos(11*u-2*v)
    A=np.sin(np.pi*2*(s+1))**2
    B=np.sin(np.pi*2.5*(t+1))**2
    loft=.036*((.022+A)*(.022+B))**.34-.008*(np.exp(-A/.051)+np.exp(-B/.055))
    falls=.161*(a**14+b**17-.86*a**14*b**17)
    sag=.012*np.cos(6*s+2*t+ph)+.008*np.sin(11*t-4*s+ph)
    folds=.007*np.cos(22*t+6*s+ph)*(a**3+.29)+.004*np.sin(36*s+4*np.cos(5*t)+ph)*(.36+b**3)
    for k in (-1,1):
        for j in range(6):
            d=1-k*u
            curve=v+.843-j*.337+.18*d*np.sin(j*7+ph+k)+.035*np.cos(d*6+j)
            folds+=.021*np.cos(52*curve)*np.exp(-(curve**2/.005+d*3.9))
    y=.373+loft+folds+sag-falls
    xx=x+.654*u*(1-.053*b**14)+.007*np.sin(8*t+ph)+a**7*.005*np.sin(t*33)
    zz=z+.41+.959*v*(1-.046*a**14)+.014*np.sin(6*s+ph)+.005*np.cos(14*u)
    p=np.stack([xx,y,zz],axis=-1)
    patch(p,np.stack([s*.65,t*.96],axis=-1),c)
    cord(rim(p),.0056,tint(c,.49,'ead7a8'),'Linen',6)
    low=p.copy()
    low[:,:,0]=x+(xx-x)*.947;low[:,:,1]=np.minimum(.181,y-.025)
    low[:,:,2]=z+.41+(zz-z-.41)*.951
    close_side(p,low,tint(c,.76))
    soft((x,.239,z+.41),(1.198,.142,1.772),tint(c,.72),n=26,m=10,exp=.36)
    # Rolled ivory turnover: two radiused edges and a wavy stitched hem.
    u,v=np.meshgrid(np.linspace(-1,1,87),np.sin(np.linspace(-1.54,1.54,23)))
    a=np.abs(u)
    X0=x+.653*u*(1-.023*v**10)+.008*np.sin(4*v+ph)
    Z0=z-.412+.169*v+.014*np.sin(u*5+ph)+.018*u*(1-2*i)+.006*np.cos(11*u+v)
    Y0=.444-.131*a**14+.008*np.sin(13*u+ph)+.006*np.cos(22*u-3*v)+.009*np.sin(4*u+v)
    Y0+=.021*np.exp(-((v-.72)/.23)**2)-.015*np.exp(-((v-.31)/.21)**2)
    thick=.049*np.maximum(0.,1-v*v)**.42
    p=np.stack([X0,Y0+thick-.026,Z0],axis=-1)
    low=np.stack([X0,Y0-thick-.041,Z0],axis=-1)
    patch(p,np.stack([u*.65,v*.169-3.-i],axis=-1),'fff6dc')
    patch(low,low[:,:,[0,2]],rice,'Linen',True)
    close_side(p,low,iv)
    cord(p[-1],.0038,tint(c,.24,sand),'Linen',6)
    name='Hold Pillow '+('Tide','Plum')[i]
    with batch(name),at((x,.398,z-.963),r(-3.8,3.8)):
        meta['pickups'].append(dict(n=name,p=w(O).tolist(),d=[.833,.205,.451],y=yaw(),label='拿起枕头 · Pillow'))
        pillow(i)


