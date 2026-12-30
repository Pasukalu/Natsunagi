"""Small mesh studio. Coordinates are Unity metres, Y up, local signs face -Z."""
import numpy as np
from math import sin,cos,pi,sqrt,radians,atan2,degrees,ceil
import random, struct, json, sys, time
from contextlib import contextmanager
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
ROOT=Path(__file__).absolute().parent.parent
OUT=ROOT/'Work'
sys.path.insert(0,str(OUT/'bake'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
rnd=random.Random(707)
r=rnd.uniform
choice=rnd.choice
tau=2*pi
V=lambda *xyz: np.asarray(xyz,dtype=float)
X,Y,Z=np.eye(3)
O=V(0,0,0)
def norm(v):
    return v/max(np.linalg.norm(v),1e-10)
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def cross(a,b):
    return V(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def rot(y=0,x=0,z=0):
    a,b,c=map(radians,(y,x,z))
    cy,sy,cx,sx,cz,sz=cos(a),sin(a),cos(b),sin(b),cos(c),sin(c)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
@lru_cache(None)
def rgb(c):
    if isinstance(c,str): return np.frombuffer(bytes.fromhex(c.lstrip('#')),np.uint8).astype(float)[:3]
    return np.asarray(c,dtype=float)
def tint(c,k=1,b=None):
    a=rgb(c)
    return tuple(np.clip(a*k if b is None else a*(1-k)+rgb(b)*k,0,255).astype(int))
def normal(p):
    return norm(cross(p[1]-p[0],p[2]-p[0]))
M=np.eye(3)
T=O
group='Ground'
groups=defaultdict(list)
charts=[]
meta={k:[] for k in ('solid','seats','pickups','buttons','lamps','camera','paths')}
def w(p):
    return M@p+T
def yaw():
    return degrees(atan2(M[0,2],M[2,2]))
@contextmanager
def at(p=(0,0,0),y=0,x=0,z=0,mat=None):
    global M,T
    m0,t0=M,T
    T=w(p)
    M=M@(rot(y,x,z) if mat is None else mat)
    try: yield
    finally:M,T=m0,t0
@contextmanager
def batch(name):
    global group
    old=group
    group=name
    try: yield
    finally:group=old

def solid(p,d,name='Solid',pitch=0.):
    meta['solid'].append(dict(p=w(p).tolist(),d=list(d),y=yaw(),n=name,pitch=pitch))
def seat(p,label='Sit',offset=(0,0,0.84),width=.58):
    meta['seats'].append(dict(p=w(p).tolist(),y=yaw(),n=label,exit=w(offset).tolist(),width=width))
def lamp(p,rad,power):
    meta['lamps'].append(dict(p=w(p).tolist(),r=rad,s=power))
def cam(name,p,target,fov=64,night=False,dusk=False,spread=0):
    meta['camera'].append(dict(n=name,p=list(p),aim=list(target),angle=fov,dark=night,dusk=dusk,index=spread))
def path(name,*points):
    meta['paths'].append(dict(n=name,points=[list(p) for p in points]))

TRI=((0,1,2),)
QUAD=((0,1,2),(0,2,3))
UV=((0,0),(0,1),(1,1),(1,0))
NOBAKE={'Far','Rill','Glow','Halo','Glass','CarGlass','Sea','Mist','Stars','Leaf','Maple','Port','Surf','Neon','Sky','Cloud','Liquid','Vapour','Chit','Journal','Clock','Wing','Swell','Pool','Carp','Basin'}
NOBAKE.update(('TeaSash','WestSash','Crown','Komorebi','Camphor','Sprig','Hills','Viewer','Gulls','Sails','Wake','Hanabi','Signal','Beacon','Cliff','Kawara','Tide','Hotaru','Moonrise','LanternWindow','Seabed','Shoal','Wading'))
class Part:
    __slots__=('p','n','t','uv','lm','c','shade','mat','grp','surface','root')
wind_root=None
@contextmanager
def breeze(root=(0,0,0)):
    # A single phase and continuous displacement field for petal, stem and pollen.
    global wind_root
    old=wind_root
    wind_root=w(root)
    try:yield
    finally:wind_root=old
def mesh(points,faces,c,mat='Paint',uv=None,n=None,chart=False,k=1.):
    part=Part()
    part.surface=None
    part.root=wind_root
    P=part.p=np.asarray(points,dtype=float)@M.T+T
    part.t=np.asarray(faces,dtype=np.int32)
    part.n=normal(P) if n is None else np.asarray(n,dtype=float)@M.T
    part.uv=np.zeros((len(points),2)) if uv is None else np.array(uv)
    if wind_root is not None and mat in ('Foliage','Paint'):
        mat='Foliage'
        height=np.abs(P[:,1]-wind_root[1])  # also measure vines hanging below their beam
        reach=np.linalg.norm((P-wind_root)[:,[0,2]],axis=1)
        part.uv[:,0]=np.minimum(1.25,(height*1.74+reach*.45)**1.37)
        part.uv[:,1]=10.+(wind_root[0]*1.75+wind_root[2]*1.34)%tau
    part.c=np.array(c) if isinstance(c,np.ndarray) else rgb(c)*k
    part.mat,part.grp=mat,group
    part.lm=None
    part.shade=None
    if chart and mat not in NOBAKE and not group.startswith(('Hold','Handset','Lobby label','Room label')):
        a=np.linalg.norm(P[0]-P[3]); b=np.linalg.norm(P[0]-P[1])
        if min(a,b)>.048 and a*b>.048 and P[:,1].max()>-.05:
            charts.append((part,a,b))
    groups[group,mat].append(part)
    return part
def UVrect(u0,v0,u1,v1):
    return ((u0,v0),(u0,v1),(u1,v1),(u1,v0))
def face(p,u,v,c,mat='Paint',uv=None,bake=True):
    # cross(v,u) faces the viewer
    u=np.asarray(u)*.5;v=np.asarray(v)*.5
    if uv is None:
        a,b=np.linalg.norm(u)*2,np.linalg.norm(v)*2
        d0,d1=r(0,1),r(0,1)
        uv=UVrect(d0,d1,d0+a*.43,d1+b*1.35)
        if b>a: uv=[(d1+(y-d1)*.33,d0+(x-d0)*3.1) for x,y in uv]
    return mesh([p-u-v,p-u+v,p+u+v,p+u-v],QUAD,c,mat,uv,chart=bake)
def label_uv(key,margin=1):
    x,y,a,b=labels[key]
    size=2048 if key.startswith(('m_','s_')) else 4096
    return UVrect((x+margin)/size,1-(y+b-margin)/size,(x+a-margin)/size,1-(y+margin)/size)
def sign(p,a,b,key,mat='Ink',c='ffffff'):
    # Fit the physical panel to the print's true aspect. Never anisotropically scale type.
    if mat in ('Art','Lustre'):
        x0,y0=key%2*.5,.5-.5*(key//2)
        sx,sy=.241*min(1.,a/b),.241*min(1.,b/a)
        uv=UVrect(x0+.25-sx,y0+.25-sy,x0+.25+sx,y0+.25+sy)
    else:
        if key.startswith('m_'):mat='Minato'
        if key.startswith('s_'):mat='SeaGlass'
        uv=label_uv(key)
        _,_,xx,yy=labels[key]
        ratio=(xx-2)/(yy-2)
        a,b=min(a,b*ratio),min(b,a/ratio)
        if not 'printChecks' in meta:meta['printChecks']=[]
        meta['printChecks'].append(dict(tag=key,physical=[a,b],pixels=[xx-2,yy-2]))
    return face(p,X*a,Y*b,c,mat,uv,bake=False)
def box(p,d,c,mat='Paint',block=False,skip='',bake=True,bevel=0.):
    a,b,e=d
    if block: solid(p,d,block if isinstance(block,str) else 'Solid')
    if bevel and not skip:
        return eased_box(p,d,c,mat,bake,bevel)
    if 'f' not in skip: face(p-Z*e/2, X*a,Y*b,c,mat,bake=bake)
    if 'b' not in skip: face(p+Z*e/2,-X*a,Y*b,c,mat,bake=bake)
    if 'u' not in skip: face(p+Y*b/2, X*a,Z*e,c,mat,bake=bake)
    if 'd' not in skip: face(p-Y*b/2,-X*a,Z*e,c,mat,bake=bake)
    if 'l' not in skip: face(p-X*a/2,-Z*e,Y*b,c,mat,bake=bake)
    if 'r' not in skip: face(p+X*a/2, Z*e,Y*b,c,mat,bake=bake)
def board(p,d,c,**kw):box(p,d,c,'Wood',**kw)

def eased_box(p,d,c,mat,bake,bevel):
    """Six flat, charted faces and a tangent bevel inside the original bounds."""
    half=np.asarray(d)*.5
    radius=min(bevel,.46*min(half))
    inset=half-radius
    centre=np.asarray(p)
    for i,u,v in ((2,X,Y),(1,-X,Z),(0,-Z,Y)):
        for side in (-1,1):
            a=side*np.eye(3)[i]
            face(centre+a*half[i],-side*u*2*inset,v*2*inset,c,mat,bake=bake)
    points=[]; normals=[]; triangles=[]
    def append(vertices,dirs):
        start=len(points)
        if np.dot(normal(np.array(vertices)),np.sum(dirs,axis=0))<0:
            vertices.reverse();dirs.reverse()
        points.extend(vertices);normals.extend(dirs)
        for j in range(2,len(dirs)):triangles.append((start,start+j-1,start+j))
    for i in range(3):
        j=(i+1)%3;k=(i+2)%3
        run=np.eye(3)[i]*inset[i]
        for sj in (-1,1):
            for sk in (-1,1):
                a=np.eye(3)[j]*sj;b=np.eye(3)[k]*sk
                base=centre+a*inset[j]+b*inset[k]
                left=base+a*radius;right=base+b*radius
                append([left-run,left+run,right+run,right-run],[a,a,b,b])
    for signs in np.ndindex(2,2,2):
        dirs=list(np.diag(2*np.asarray(signs)-1))
        corner=centre+np.sum(dirs,axis=0)*inset
        append([corner+q*radius for q in dirs],dirs)
    xyz=np.array(points)
    uv=np.stack((xyz[:,0]*.43+xyz[:,2]*.91,xyz[:,1]*1.35+xyz[:,2]*.43),axis=1)
    mesh(points,triangles,c,mat,uv,normals)

# Match both caps and the wall of nearby turned parts. Keep deliberately
# polygonal nuts, distant sets and indexed / shader-driven meshes intact.
_close_sets=('01 ','02 ','03 ','04 ','05 ','06 ','08 ','09 ','19 ','20 ','21 ','22 ','24 ','31 ','40 ','41 ','42 ','43 ',
             'Hanko ','Hold ','Craft ','Clock ','Float ','Fan ','Switch ','Handset','Bedside ')
def turned_steps(radius,sides,mat):
    if sides<9 or sides>=36 or mat not in ('Paint','Glaze','Glow','Wood','Linen','Glass') or not group.startswith(_close_sets):
        return sides
    if radius<.018:return sides
    # About one millimetre sagitta at a hand's length. Do not refine
    # existing high-count circles or change the angle of cardinal vertices.
    return max(sides, 36 if radius>=.24 else 32 if radius>=.13 else 24 if radius>=.068 else 20 if radius>=.035 else 12)

def lathe(p,profile,c,mat='Paint',sides=20,phase=0,ell=1):
    # profile is ordered bottom to top (radius, y)
    if len(profile)>2:
        sides=turned_steps(max(a for a,b in profile)*max(1,ell),sides,mat)
    pts=[];ns=[];uv=[];tr=[]
    for j,(rad,h) in enumerate(profile):
        lo=profile[max(j-1,0)];hi=profile[min(len(profile)-1,j+1)]
        dr,dh=hi[0]-lo[0],hi[1]-lo[1]
        if rad==0 and dr!=0:dh=0. # A pole has one normal, even at the UV seam.
        for i in range(sides+1):
            a=tau*i/sides+phase
            ct,st=cos(a),sin(a)
            pts.append((p[0]+ct*rad,p[1]+h,p[2]+st*rad*ell))
            ns.append((ct*dh,-dr,st*dh/ell))
            uv.append((i/sides,h))
            if i<sides and j:
                b=len(pts)-1;d=b-sides-1
                if profile[j-1][0]>0:tr.append((d,b,d+1))
                if rad>0:tr.append((d+1,b,b+1))
    return mesh(pts,tr,c,mat,uv,unit(np.array(ns)))
def disk(p,rad,c,mat='Paint',sides=20,flip=False,ell=1,bake=False):
    sides=turned_steps(rad*max(1,ell),sides,mat)
    ring=[(p[0]+rad*cos(tau*i/sides),p[1],p[2]+rad*ell*sin(tau*i/sides)) for i in range(sides)]
    uv=[(.5+.5*cos(tau*i/sides),.5+.5*sin(tau*i/sides)) for i in range(sides)]
    o=mesh(ring,[(0,i,i+1) if flip else (0,i+1,i) for i in range(1,sides-1)],c,mat,uv, -Y if flip else Y)
    if bake:
        z=Z*rad*ell;x=X*rad
        charts.append((o,2*rad,2*rad*ell,(np.array([p-x-z,p-x+z,p+x+z,p+x-z])@M.T+T,np.array(uv))))
def cyl(p,rad,h,c,mat='Paint',n=16,cap=True,rt=None,ell=1):
    if rt is None:rt=rad
    n=turned_steps(max(rad,rt)*max(1,ell),n,mat)
    lathe(p,[(rad,-h/2),(rt,h/2)],c,mat,n,ell=ell)
    if cap:
        if rt:disk(p+Y*h/2,rt,c,mat,n,ell=ell)
        if rad:disk(p-Y*h/2,rad,c,mat,n,True,ell=ell)
def orb(p,d,c,mat='Paint',n=12,m=7,exp=1):
    def power(t):return np.sign(t)*np.abs(t)**exp
    if exp<.64 and mat in ('Linen','Paint','Glaze') and group.startswith(_close_sets) and max(d)>.11:
        n=max(20,(n+3)//4*4)
        m=max(10,(m+1)//2*2)
    v,u=np.meshgrid(np.linspace(-pi/2,pi/2,m+1), np.linspace(0,tau,n+1),indexing='ij')
    U=np.stack([np.cos(u)*np.cos(v),np.sin(v),np.sin(u)*np.cos(v)],axis=-1).reshape(-1,3)
    # A non-integral power magnifies floating point residue into visible
    # openings at the seam and poles of cushions and rounded cases.
    U[np.abs(U)<1.e-13]=0
    P=power(U)*d*.5+p
    tr=[]
    for j in range(m):
        for i in range(n):
            a=j*(n+1)+i;b=a+n+1
            if j:tr.append((a,b,a+1))
            if j<m-1:tr.append((a+1,b,b+1))
    return mesh(P,tr,c,mat,np.array([u.ravel()/tau,v.ravel()/pi+.5]).T,unit(np.sign(U)*np.abs(U)**(2-exp)/d))
def aligned(a,b):
    u=norm(np.asarray(b)-a)
    v=norm(cross(u,Z if abs(u[2])<.95 else X))
    return np.stack([v,u,cross(v,u)],axis=1)
def beam(a,b,d,c,mat='Wood',e=None):
    a,b=map(np.asarray,(a,b))
    with at((a+b)*.5,mat=aligned(a,b)):
        box(O,(d,np.linalg.norm(b-a),e or d),c,mat)
def pipe(a,b,rad,c,mat='Paint',n=8,rt=None,cap=False):
    a,b=map(np.asarray,(a,b))
    with at((a+b)*.5,mat=aligned(a,b)):
        cyl(O,rad,np.linalg.norm(b-a),c,mat,n,cap,rt)
def cord(pts,rad,c,mat='Paint',n=7):
    pts=np.array(pts)
    loop=len(pts)>3 and np.linalg.norm(pts[0]-pts[-1])<1.e-7
    pos=[];ns=[];uv=[];tr=[];right=None
    for j,q in enumerate(pts):
        t=norm(pts[1]-pts[-2]) if loop and j in (0,len(pts)-1) else norm(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)])
        if right is None:right=norm(cross(t,Y if abs(t[1])<.93 else Z))
        side=norm(cross(right,t));right=cross(t,side)
        for i in range(n):
            v=cos(i*tau/n)*right+sin(i*tau/n)*side
            pos.append(q+v*rad);ns.append(v);uv.append((j*.13,i/n))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                tr.extend([(a,a+n,b),(b,a+n,b+n)])
    if loop:
        pos[-n:]=pos[:n];ns[-n:]=ns[:n]
    mesh(pos,tr,c,mat,uv,ns)
def laid_line(pts,rad,c,mat='Paint',n=14):
    # Parallel transport keeps the lay continuous through a bend. Duplicate
    # the UV seam, so the three strands meet exactly once per revolution.
    pts=np.asarray(pts)
    pos=[];ns=[];uv=[];tr=[];right=None;length=0.
    for j,q in enumerate(pts):
        tangent=norm(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)])
        if right is None:right=norm(cross(tangent,Y if abs(tangent[1])<.93 else Z))
        side=norm(cross(right,tangent));right=cross(tangent,side)
        if j:length+=np.linalg.norm(q-pts[j-1])
        for i in range(n+1):
            a=tau*(i%n)/n
            v=cos(a)*right+sin(a)*side
            pos.append(q+v*rad);ns.append(v);uv.append((length/(rad*5.29),i/n))
            if j and i<n:
                a=(j-1)*(n+1)+i;b=a+1
                tr.extend([(a,a+n+1,b),(b,a+n+1,b+n+1)])
    rope=mesh(pos,tr,c,mat,uv,ns)
    rope.surface=np.tile((-7.,0.),(len(pos),1))
def torus(p,R,rad,c,mat='Paint',n=20,h=6):
    n=turned_steps(R,n,mat)
    if rad>=.009 and h<8 and group.startswith(_close_sets):h=8
    cord([p+V(R*cos(i*tau/n),0,R*sin(i*tau/n)) for i in range(n+1)],rad,c,mat,h)
def arch(p,d,rad,c,mat='Paint',axis='y',n=4):
    # Rounded rectangle with a continuous chamfered rim
    if axis=='z':
        with at(p,x=-90): arch(O,(d[0],d[2],d[1]),rad,c,mat,n=n)
        return
    a,b,e=np.array(d)*.5
    rad=min(rad,a-.0001,e-.0001)
    corners=[]
    for j,(x,z) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):
            ang=(j+i/n)*pi*.5
            corners.append((x*(a-rad)+rad*cos(ang),z*(e-rad)+rad*sin(ang)))
    cnt=len(corners)
    for y in [-b,b]:
        pts=[p+V(x,y,z) for x,z in corners]
        tr=[(0,i,i+1) if y<0 else (0,i+1,i) for i in range(1,cnt-1)]
        obj=mesh(pts,tr,c,mat,[(x*.8,z*1.6) for x,z in corners],Y*np.sign(y))
        if y>0 and a*e>.036 and M[1,1]>.95 and mat not in NOBAKE and not group.startswith('Hold'):
            u=X*a;v=Z*e;base=p+Y*y
            charts.append((obj,2*a,2*e,(np.array([base-u-v,base-u+v,base+u+v,base+u-v])@M.T+T,np.array([(.5+x/(2*a),.5+z/(2*e)) for x,z in corners]))))
    for i,(x,z) in enumerate(corners):
        x2,z2=corners[(i+1)%cnt]
        panel=face(p+V((x+x2)/2,0,(z+z2)/2),V(x2-x,0,z2-z),Y*d[1],c,mat)
        if i%(n+1)<n:
            # Analytical arc normals meet the straight sides tangentially.
            start=(i//(n+1)+i%(n+1)/n)*pi/2
            end=start+pi/(2*n)
            na=M@V(cos(start),0,sin(start));nb=M@V(cos(end),0,sin(end))
            panel.n=unit(np.array([na,na,nb,nb]))
def soft(p,d,c,mat='Linen',n=16,m=8,exp=.41):
    orb(p,d,c,mat,n,m,exp)
def sag(a,b,drop,t):return np.array(a)*(1-t)+np.array(b)*t-Y*drop*4*t*(1-t)
def cable(a,b,drop,rad=.012,c='303345',n=16):
    cord([sag(a,b,drop,i/n) for i in range(n+1)],rad,c,n=5)
labels={}
if (ROOT/'Tools/labels.json').exists():
    labels=json.loads((ROOT/'Tools/labels.json').read_text(encoding='utf-8-sig'))
