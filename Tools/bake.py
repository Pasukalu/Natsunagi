"""Static irradiance atlas for large flat faces, vertex lighting for curved detail.
Only the small RGB occlusion, sun visibility and lamp masks ship with the world."""
from studio import *
import os
from concurrent.futures import ThreadPoolExecutor
SUN=norm(V(.51,.437,.81))
quick='--draft' in sys.argv
def single(a):return np.ascontiguousarray(a,dtype=np.float32)
def pack(size,density):
    rect=[]
    for part,a,b,*extra in charts:
        # Spend the same 4k atlas on reachable surfaces and the counter.
        # Reduce texels on the high roof beams and outer seawall.
        x,y,z=part.p.mean(axis=0)
        quality=1.
        if y>3.46 or z< -31 or z>29 or abs(x)>18:quality=.68
        elif part.mat=='Linen' and abs(x+5.56)<.12 and abs(z+.44)<.085:quality=3.25
        elif part.mat=='Linen' or (.55<y<1.84 and max(a,b)<2.65):quality=1.19
        elif min(a,b)>.48 and y<-.45:quality=.83
        u,v=max(3,ceil(a*density*quality)),max(3,ceil(b*density*quality))
        rect.append((max(u,v),min(u,v),u<v,part,extra))
    rect.sort(key=lambda e:(-e[1],-e[0]))
    rows=[];alloc=[]
    for width,height,flip,part,extra in rect:
        w=width+4;h=height+4
        if w>size:return
        row=next((row for row in rows if row[0]+w<=size),None)
        if not row:
            y=rows[-1][1]+rows[-1][2] if rows else 0
            if y+h>size:return
            row=[0,y,h];rows.append(row)
        x,y=row[0]+2,row[1]+2
        row[0]+=w
        alloc.append((x,y,width,height,flip,part,extra))
    print('Atlas:',len(alloc),'charts,',density,'samples/m,',size,'x',rows[-1][1]+rows[-1][2],flush=True)
    return alloc
def scene():
    tris=[]
    for (g,m),objects in groups.items():
        if m in ('Komorebi','Camphor'):
            # Broken shadows are cast by a deterministic subset of the blades.
            for obj in objects:tris.append(obj.p[obj.t[::3]])
        if m in NOBAKE or g.startswith(('Hold','Craft ','Kori ','LED','Clock ','Railcar','Horizon','Optical screen','Handset','Lobby label','Room label','Tab ','Opened ','Mark ','Juice ','Float ','Fan rotor','Wiper ')):continue
        for obj in objects:
            tris.append(obj.p[obj.t])
    world=EmbreeScene()
    geo=TriangleMesh(world,single(np.vstack(tris)))
    world.run(single([O]),single([Y]))
    return world,geo
def fibonacci(n):
    i=np.arange(n)+.5
    z=1-i*2/n
    return np.stack([np.cos(i*2.399963)*np.sqrt(1-z*z),z,np.sin(i*2.399963)*np.sqrt(1-z*z)],axis=1)
def radiance(scene,P,N,detail,seed):
    org=single(P+N*(.003 if detail else .009))
    n=len(org)
    vis=np.zeros(n,dtype=np.float32);occ=np.zeros_like(vis);tot=occ.copy();light=occ.copy()
    samples=(8 if quick else 42) if detail else (6 if quick else 36)
    for b in fibonacci(samples):
        dot=(N*b).sum(axis=1)
        D=single(np.where(dot[:,None]<0,-b,b))
        weight=(.25+.75*np.abs(dot))*(.93+.32*D[:,1])
        dist=scene.run(org,D,query="DISTANCE")
        occ+=weight*(.72*np.exp(-dist*3.35)+.28*np.exp(-dist*.54))
        tot+=weight
    occ=1-occ/np.maximum(.001,tot)
    cover=(N*SUN).sum(axis=1)>-.09
    direct=org[cover]
    penumbra=2 if quick else (9 if detail else 19)
    if len(direct):
        V0=np.zeros(len(direct),np.float32)
        for b in fibonacci(penumbra):
            d=single(np.broadcast_to(SUN+b*.021,direct.shape))
            V0+=scene.run(direct,d,query="OCCLUDED")<0
        vis[cover]=V0/penumbra
    for lamp in meta['lamps']:
        to=single(lamp['p'])-org
        d2=(to*to).sum(axis=1)
        idx=np.where(d2<lamp['r']**2)[0]
        if len(idx)==0:continue
        vec=to[idx]
        dist=np.sqrt(d2[idx])
        dir=vec/np.maximum(dist[:,None],.001)
        f=np.maximum(.0,(N[idx]*dir).sum(axis=1)*.68+.32)
        fade=np.maximum(0.,1.-dist/lamp['r'])**2
        if not quick:
            wall=scene.run(single(org[idx]),single(dir),query="DISTANCE") < dist-.14
            f[wall]*=.26
        light[idx]+=lamp['s']*f*fade
    return np.clip(np.stack([occ,vis,light],axis=1),0,1)
def illuminate(s,p,n,detail):
    step=49000
    chunks=list(range(0,len(p),step))
    def calc(i):return radiance(s,p[i:i+step],n[i:i+step],detail,i)
    with ThreadPoolExecutor(max_workers=min(6,os.cpu_count() or 2)) as pool:
        return np.vstack(list(pool.map(calc,chunks)))
def bake():
    start=time.time()
    s,geometry=scene()
    size=2048 if quick else 4096
    density=24 if quick else 54
    alloc=pack(size,density)
    while not alloc:
        density-=2
        if density<8:raise RuntimeError('atlas capacity exceeded')
        alloc=pack(size,density)
    # Two texels of guard band around every island. Values are linear, not sRGB.
    atlas=np.empty((size,size,3),np.uint8);atlas[:]=(220,180,0)
    coords=[];normals=[]
    for x,y,m,n,flip,o,extra in alloc:
        a,b,c,d=extra[0][0] if extra else o.p
        if flip:b,d=d,b
        st=extra[0][1] if extra else np.array(UV)
        if flip:st=st[:,::-1]
        o.lm=(st*[m-1,n-1]+[x+.5,y+.5])/size
        u=np.linspace(.32/m,1-.32/m,m)[None,:,None]
        v=np.linspace(.32/n,1-.32/n,n)[:,None,None]
        coords.append(single((a+u*(d-a)+v*(b-a)).reshape(-1,3)))
        normals.append(single(np.broadcast_to(o.n,(n*m,3))))
    p=np.vstack(coords);nrm=np.vstack(normals);del coords,normals
    print('Tracing',len(p),'texels',flush=True)
    data=illuminate(s,p,nrm,False)
    k=0
    for x,y,m,n,flip,o,extra in alloc:
        block=data[k:k+m*n].reshape(n,m,3);k+=m*n
        bp=np.pad(block,((1,1),(1,1),(0,0)),mode='edge')
        smooth=bp[1:-1,1:-1]*.36+(bp[:-2,1:-1]+bp[2:,1:-1]+bp[1:-1,:-2]+bp[1:-1,2:])*.16
        smooth[:,:,1]=block[:,:,1]*.68+smooth[:,:,1]*.32
        atlas[y-2:y+n+2,x-2:x+m+2]=np.pad((smooth*255+.5).astype(np.uint8),((2,2),(2,2),(0,0)),mode='edge')
    del p,nrm,data
    parts=[];pp=[];nn=[]
    for (g,m),items in groups.items():
        if m in NOBAKE or g.startswith(('Hold','Craft ','Float ','Kori ','LED','Handset','Lobby label','Room label')):continue
        for o in items:
            if o.lm is not None:continue
            parts.append(o)
            # Nudge corners in along the surface to reduce light leaks on thin trim.
            # Pulling a sphere's vertices inward by a few percent can put
            # every ray inside a large object. Only inset planar polygon edges.
            pp.append(o.p if o.n.ndim==2 else o.p*.973+o.p.mean(axis=0)*.027)
            nn.append(np.broadcast_to(o.n,o.p.shape))
    p=single(np.vstack(pp));nrm=single(np.vstack(nn))
    print('Tracing',len(p),'vertices',flush=True)
    data=illuminate(s,p,nrm,True)
    k=0
    for o in parts:
        o.shade=data[k:k+len(o.p)];k+=len(o.p)
    # Vinyl receives only the continuous skylight in its own shader.
    print('Bake time',round(time.time()-start,1),'s',flush=True)
    return atlas
def write():
    mats=defaultdict(int)
    for (g,m),items in groups.items():
        mats[m]+=sum(len(o.t) for o in items)
    print('Source:',sum(mats.values()),'tris',len(groups),'batches',dict(mats),flush=True)
    atlas=bake()
    # Separate distant flower beds into independent bounds instead of one
    # 29 m bounding box. Nodes keep the same surface, light and wind data.
    for zone in ('05 Platform','19 Chime garden','21 Kazemachi','22 Shione garden'):
        key=(zone,'Foliage')
        patches=defaultdict(list)
        for obj in groups.pop(key):
            # Keep a whole plant in the same LOD, even on cell boundaries.
            x,y,z=obj.root if obj.root is not None else obj.p[0]
            cell=(int((x+12)//5),int((z+23)//5))
            patches[cell].append(obj)
        for cell,items in sorted(patches.items()):
            groups[zone+' blooms %d %d'%cell,'Foliage']=items
    # Major breaks in the walk. Keep neighbouring fittings together instead
    # of forcing the whole harbour to high detail from its opposite end.
    sectors={
        '05 Platform':lambda x,z: 3 if z>10 else 0 if x<-2 else 1 if x<4.95 else 2,
        '09 Promenade':lambda x,z: 0 if z<12.5 else 1 if z<17.63 else 2,
        '19 Chime garden':lambda x,z: 0 if x<-7.4 else 1 if z<12.5 else 2,
        '20 Fishing port':lambda x,z: (0 if z<-15 else 1) if x<-14 else 2 if x<-5 else 3 if z<-20 else 4,
        '21 Kazemachi':lambda x,z: 0 if z<-15.8 else 1 if x<-4 else 2 if x<1 else 3,
        '22 Shione garden':lambda x,z: 0 if z<-14.18 else 1,
        '24 South harbour':lambda x,z: 0 if x<-3 else 1 if z>-22 else 2,
        '31 Tide pools':lambda x,z: 0 if z>0 else 1,
    }
    for zone,sector in sectors.items():
        for material in ('Paint','Glaze'):
            key=(zone,material)
            if key not in groups or sum(len(o.t) for o in groups[key])<9000:continue
            segments=defaultdict(list)
            for o in groups.pop(key):
                x,_,z=o.p.mean(axis=0)
                segments[sector(x,z)].append(o)
            for j,items in sorted(segments.items()):
                groups[zone+(' sector %d'%j if j else ''),material]=items
    def ints(*a):f.write(struct.pack('<'+'i'*len(a),*a))
    def string(a):
        b=a.encode('utf8');ints(len(b));f.write(b)
    with (OUT/'island.nagi').open('wb') as f:
        ints(7,len(atlas));f.write(atlas.tobytes())
        string(json.dumps(meta,ensure_ascii=False))
        ints(len(groups))
        for (g,m),items in groups.items():
            string(g);string(m)
            count=sum(len(o.p) for o in items)
            nv=np.empty((count,16),np.float32);idx=[]
            k=0
            for o in items:
                a=nv[k:k+len(o.p)]
                a[:,:3]=o.p;a[:,3:6]=o.n
                a[:,6:8]=o.uv;a[:,8:11]=o.c
                a[:,11:13]=o.lm if o.lm is not None else (-1,-1)
                if o.surface is not None:a[:,11:13]=o.surface
                if m in ('Halo','Stars'):a[:,11:13]=(-1,np.linalg.norm(o.p[0]-o.p[1]))
                if m=='Halo':
                    # Billboards are expanded in world XY. Preserve their
                    # actual centre even when the fixture was built in a
                    # rotated local frame, including the north cab.
                    a[:,:3]=o.p.mean(0)
                    a[:,:2]+=(a[:,6:8]-.5)*a[:,12:13]
                    if g=='08 Railcar':a[:,11]=2. if o.p[:,2].mean()>0 else 3.
                a[:,13:16]=o.shade if o.shade is not None else (.95,.9,.03)
                idx.append(o.t+k);k+=len(o.p)
            # Color32 casts wrap above 255. Saturate highlights once per
            # batch so the weave and glazed rims keep their warm hue.
            np.clip(nv[:,8:11],0.,255.,out=nv[:,8:11])
            tri=np.vstack(idx).astype('<i4')
            P=nv[tri,:3]
            areas=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)
            tri=tri[areas>1.e-10]
            assert np.all(np.isfinite(nv)) and tri.min()>=0 and tri.max()<count
            assert np.all(np.linalg.norm(nv[:,3:6],axis=1)>.5), (g,m)
            ints(count,len(tri)*3);f.write(nv.tobytes());f.write(tri.tobytes())
    from water import rebuild
    rebuild()
    print('Export:',{k:len(v) for k,v in meta.items()},flush=True)
