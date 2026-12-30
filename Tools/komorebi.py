"""Branch-bound, double sided, folded blades. Each terminal spray is a 3D
fork with opposing pairs. The meshes are collected per tree for culling."""
from studio import *

# Local midrib follows X. The first point is the interior rosette, the other
# points travel once around the blade. No camera-facing geometry.
acer=np.array([[.34,0,0],[0,.02,0],[-.11,-.06,.30],[.13,.01,.207],
 [.11,-.02,.356],[.28,.048,.294],[.371,-.071,.581],[.44,-.014,.342],
 [.617,-.013,.399],[.502,.011,.171],[.859,-.016,.342],[.651,-.054,.128],
 [.74,-.049,.118],[.681,-.042,.054],[1.044,-.20,0],[.681,-.042,-.054],
 [.74,-.049,-.118],[.651,-.054,-.128],[.859,-.016,-.342],[.502,.011,-.171],
 [.617,-.013,-.399],[.44,-.014,-.342],[.371,-.071,-.581],[.28,.048,-.294],
 [.11,-.02,-.356],[.13,.01,-.207],[-.11,-.06,-.30]])
laurel=np.array([[.44,.125,0],[0,0,0],[.217,.025,.173],[.46,.04,.223],
 [.744,-.046,.162],[1.04,-.21,0],[.744,-.046,-.162],[.46,.04,-.223],[.217,.025,-.173]])
def fan(n):
    return np.array([(0,j,1 if j==n-1 else j+1) for j in range(1,n)])
def spray3d(base,scale,seed,is_maple=True):
    rng=random.Random(seed)
    U=rng.uniform
    shape=acer if is_maple else laurel
    count=11 if is_maple else 16
    # Stems and new growth have the same phase function in the shader.
    p=[];tones=[];normals=[];tex=[];idx=[]
    tr=fan(len(shape))
    for j in range(count):
        a=j*2.39996+U(-.23,.23)
        radial=V(cos(a),0,sin(a))
        high=(j%4)*.15 if is_maple else (j%5)*.146-.13
        reach=U(.25,.599)*(1.10-.54*high) if is_maple else U(.27,.601)*(1.12-.31*high)
        end=base+(radial*reach+Y*(high+U(-.117,.179)))*scale
        middle=(base+end)*.5+scale*V(.03,.08,-.018)
        stem='7b5930' if high>.18 else '58442b'
        pipe(base,middle,.007*scale,stem,'Sprig',4,.0045*scale)
        pipe(middle,end,.0047*scale,stem,'Sprig',4,.0017*scale)
        for k in range(9):
            side=1 if k%2 else -1
            f=.082+.2295*(k//2)
            origin=middle*(1-f)+end*f
            tilt=U(-.94,.82)
            theta=a+(side*U(.67,1.59) if k<8 else U(-.31,.31))
            axis=norm(V(cos(theta),U(-.63,.27)+high*.6,sin(theta)))
            up=norm(cross(cross(axis,Y),axis))
            tangent=cross(axis,up)
            b=up*cos(tilt)+tangent*sin(tilt)
            v=cross(axis,b)
            dim=U(.112,.171)*scale if is_maple else U(.171,.254)*scale
            blade=shape.copy()
            blade[:,1]+=U(-.22,.09)*shape[:,0]**2+U(-.23,.23)*shape[:,2]*shape[:,0]
            blade[:,2]*=U(.77,1.18)
            xyz=origin+dim*(blade@np.stack([axis,b,v]))
            ns=unit(b+shape[:,2,None]*v*.69+shape[:,0,None]*axis*.36)
            light=np.clip(.33+high*1.12+U(-.18,.14)+.047*k-.167,.0,1.)
            dark,bright=(('164c41','97bd55') if is_maple else ('174c44','93b950'))
            col=rgb(dark)+(rgb(bright)-rgb(dark))*light
            variation=shape[:,0,None]*.19+.87+.11*shape[:,2,None]
            grad=np.minimum(249,variation*col)
            grad[0]=np.minimum(249,grad[0]+V(26,18,2))
            idx.append(tr+len(p)*len(shape))
            p.append(xyz);tones.append(grad);normals.append(ns)
            tex.append(np.stack([shape[:,0],shape[:,2]],axis=1))
    mesh(np.vstack(p),np.vstack(idx),np.vstack(tones),'Komorebi' if is_maple else 'Camphor',np.vstack(tex),np.vstack(normals))

def thicket(p,s,seed):
    spray3d(p,1.32*s,seed+1,False)

def prune(name,origin):
    # Constrain the entire fork, including stalks and individual leaves, to
    # the street side of the fascia. Compression is C1 at the bend.
    x,_,z=origin
    def edge(values,maxval,run=1.01):
        f=np.maximum(0.,values-maxval+run)
        return np.minimum(values,maxval-run)+run*np.tanh(f/run)
    for (g,m),parts in groups.items():
        if g!=name:continue
        for part in parts:
            p=part.p
            # Only the point where a petiole meets a twig is displaced.
            # Preserve each folded blade in its own tangent frame.
            leaves=m in ('Komorebi','Camphor')
            if leaves:
                blades=p.reshape(-1,27 if m=='Komorebi' else 9,3)
                p=blades[:,1,:].copy()
                relative=blades-p[:,None,:]
            if x<-15:
                # Grow out along the seaward side of the eaves.
                diff=np.maximum(0.,p[:,2]+12.29)
                p[:,0]-=.87*diff
                p[:,2]=edge(p[:,2],-11.855,.53)
            elif z<-15:
                p[:,0]=edge(p[:,0],-9.18,.47)
                p[:,2]=edge(p[:,2],-15.64)
            elif z<-8:
                # Open a fan along the gap instead of piling tips against
                # its walls. Branches may spread out above the roof.
                offset=p[:,0]+9.735
                top=np.clip((p[:,1]-3.44)/.72,0,1)
                top=top*top*(3-2*top)
                p[:,2]+=.31*offset
                p[:,0]=-9.735+(.414+1.03*top)*np.tanh(offset/1.22)
            elif z>4:
                if x<4:p[:,2]=-edge(-p[:,2],-3.59)
                else:
                    u=np.clip((p[:,1]-1.2)/1.78,0,1)
                    p[:,0]-=.39*u
                    p[:,2]+=.35*u
                    p[:,2]=-edge(-p[:,2],-5.48,.81)
                    p[:,0]=edge(p[:,0],7.15,.74)
            elif x>0:
                # This young tree leans *over* the alley from the narrow
                # gap between two eaves. Clearance increases above the sign.
                u=np.clip((p[:,1]-.71)/2.67,0,1)
                u=u*u*(3-2*u)
                p[:,0]+=1.32*u
                border=np.clip((p[:,0]-3.64)/.455,0,1)
                # Send the tips over the sign from its street side. The
                # restored blades can extend 40 cm past the stalk centre.
                clear=np.clip((p[:,1]-3.88)/.46,0.,1.)
                low=-7.36+.529*clear-2.89*border*np.clip((p[:,1]-3.14)/.78,0,1)
                high=-7.067+.618*clear+3.4*border
                p[:,2]=-edge(-edge(p[:,2],high,.377),-low,.369)
            else:
                # Keep the inner branches clear of the pottery shop fascia.
                border=np.clip((-p[:,0]-8.17)/.47,0,1)
                p[:,2]=-edge(-edge(p[:,2],-6.95,.47),7.37+border*2.95,.327)
            if leaves:
                blades[:]=p[:,None,:]+relative

