"""Flatten a visibility subset of the art into two low-cost reflection meshes.
Input and output use the same island.nagi format. No collider, dynamic camera,
screen capture, player data or off-screen target is needed in the player.
"""
from clearance import read, OUT, EmbreeScene, TriangleMesh, struct, np
from pathlib import Path
import os

# (west, south, east, north), in metres. The platform, alley and quay
# are at the same datum. Leave gravel beds, floors and drains exposed.
PATCHES=[(2.38,-7.99,6.78,4.16),(-8.74,4.16,6.78,6.62),
         (-8.7,-7.55,2.38,-5.74),(-8.73,-5.74,-7.75,4.16),
         (-9.36,-15.06,2.876,-11.18),(2.876,-19.231,7.181,-7.99),
         (1.38,-19.231,2.876,-15.06),(-16.58,-22.56,7.181,-19.231)]
LEVEL=.0038
TIDE=-1.177
ZONE='Water reflections'
IGNORED={'Rill','Halo','Stars','Leaf','Hotaru','Maple','Carp','Gulls','CarGlass','Glass',
         'Sails','Wake','Sea','Seabed','Vapour','Shoal','Journal','Liquid','Pool','Basin','Chit',
         'Beacon','Hanabi','Viewer','Calico','Case','Quilt','TeaSash','WestSash','Gravel','Port','Far','FloatVinyl'}
def receiver():
    v=np.zeros((4*len(PATCHES),16),'f');v[:,4]=1;v[:,1]=LEVEL;v[:,8:11]=255
    for j,(a,b,c,d) in enumerate(PATCHES):
        v[4*j:4*j+4,::2][:,:2]=[(a,b),(a,d),(c,d),(c,b)]
    return v, (np.arange(len(PATCHES))[:,None]*4+[0,1,2,0,2,3]).astype('i').reshape(-1,3)

def trim(v,t):
    idx,mapping=np.unique(t.reshape(-1),return_inverse=True)
    return v[idx],mapping.reshape(-1,3).astype('<i4')
def gather(g):
    allv=[];allt=[];base=0
    for (name,m),(v,t) in g.items():
        if not name[:1].isdigit() or m in IGNORED or name[:2] in ('03','04','17','25','33','34'):continue
        if m in ('Camphor','Komorebi'):
            # Folded clusters, still tied to their own trees. Keep their actual
            # world positions and colours but combine neighbouring leaves.
            pitch=9 if m=='Camphor' else 27
            ids=[1,3,5,7] if pitch==9 else [1,6,14,22]
            q=v.reshape(-1,pitch,16)[::3,ids].copy()
            q[:,:,:3]=q[:,:,:3]*1.42-q[:,:,:3].mean(1,keepdims=True)*.42
            v=q.reshape(-1,16)
            t=(np.arange(len(q))[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3)
        p=v[t,:3]
        area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        # Do not include individual grains of sand, bolts, or fibres.
        threshold=.0038 if m in ('Camphor','Komorebi') else .007 if m in ('Wood','Trawler') else .013
        okay=(p[:,:,1].max(1)>(TIDE+.015)) & (area>threshold) & (np.abs(p[:,:,0]).min(1)<52)&(np.abs(p[:,:,2]).min(1)<99)
        if name.startswith('32 '): # The beacon has its own warm, broken reflection.
            okay&=(p[:,:,1].max(1)<5.)&(p[:,:,1].max(1)>TIDE+.1)
        if not okay.any():continue
        v,t=trim(v,t[okay])
        # Encode material class instead of keeping multiple draw calls.
        v[:,6]=6 if m=='Trawler' else 1 if m in ('Camphor','Komorebi','Bark','Sprig','Foliage') else 2 if m in ('Glow','LanternWindow') else 0
        v[:,7]=0.
        if m in ('Ink','Art','Minato','SeaGlass','Bindery','Walk'):v[:,8:11]=[137,122,101]
        if m in ('Kawara','Bark','Quay','Concrete','Cliff','Ballast'):v[:,8:11]*=.83
        if m=='Window':v[:,8:11]=[73,106,124]
        if m=='Wood':v[:,8:11]*=.89
        if m in ('Komorebi','Camphor'):v[:,13:16]=[.78,.56,0.]
        # Negative u marks vertex-lit geometry. Sky and lamp visibility for
        # larger architectural faces remain in their native lightmap atlas.
        if m in ('Komorebi','Camphor','Hills','Kawara','Cliff','Swell','Sprig','LanternWindow'):
            v[:,11:13]=-1
        allv.append(v);allt.append(t+base);base+=len(v)
    return np.vstack(allv),np.vstack(allt)

def visible(v,t,sea):
    h=TIDE if sea else LEVEL
    pos=v[t,:3]
    above=pos[:,:,1].max(1)>h+.023
    if not sea:
        above&=(np.abs(pos[:,:,0]).min(1)<23)&(np.abs(pos[:,:,2]).min(1)<31)
    if not sea:
        # In the two station-front reed blinds the gaps between successive
        # laths are only 7 mm. Integrate their frontage for wet stone; the
        # shop itself retains all its slats, bindings and rolled hem.
        centres=pos.mean(1)
        extra=[]
        for x,y,z,width,height in [(3.122,2.215,-9.722,1.208,.794),(1.682,2.300,-17.852,1.478,1.257)]:
            mask=(np.abs(centres[:,0]-x)<.011)&(centres[:,1]>y-height)&(centres[:,1]<y)&(np.ptp(pos[:,:,2],axis=1)>width-.0005)&(np.ptp(pos[:,:,2],axis=1)<width+.0005)
            if not np.any(mask):raise ValueError('Missing reflection blind')
            above&=~mask
            q=np.zeros((4,16),dtype='f')
            q[:,:3]=[(x+.0095,y-height,z-width/2),(x+.0095,y,z-width/2),
                     (x+.0095,y,z+width/2),(x+.0095,y-height,z+width/2)]
            q[:,3]=1;q[:,11:13]=-1;q[:,8:11]=[173,134,89]
            q[:,13:16]=[(.55,.23,.09),(.76,.44,.04),(.79,.45,.05),(.62,.27,.08)]
            extra.append(q)
        base=len(v)
        v=np.vstack([v,*extra])
        t=np.vstack([t[above],np.array([[0,1,2],[0,2,3],[4,5,6],[4,6,7]])+base])
        pos=v[t,:3]
    else:
        t=t[above];pos=pos[above]
    env=EmbreeScene()
    geometry=TriangleMesh(env,np.ascontiguousarray(pos,dtype='f'))
    rng=np.random.default_rng(723 if sea else 182)
    hits=np.zeros(len(t),bool)
    # Sample the actual receiving surfaces rather than all 360 degrees
    # from one point. This only discards faces hidden in the island interior.
    zones=[(-29,-38,24,-22.96),(-25,-22.96,-17,8),(-17,7,22,31),(10.9,-22.96,26,7),
           (-14,-28,11,-22.96),(0,7,10,24),(10.85,-33,16,7)] if sea else PATCHES
    for a,b,c,d in zones:
        n=135000 if sea else 205000
        for k in range(2):
            o=rng.uniform([a,h+.013,b],[c,h+.034,d],size=(n,3)).astype('f')
            angle=rng.uniform(-np.pi,np.pi,n)
            el=rng.random(n)**(2.1 if sea else 1.2)
            r=np.sqrt(1.-el*el)
            ray=np.array([r*np.cos(angle),el,r*np.sin(angle)]).T.copy().astype('f')
            j=env.run(o,ray)
            hits[j[j>=0]]=True
    # Preserve both sides of a trim quad. Very small triangle islands
    # in the reflection produce more crawl than readable information.
    ids=np.zeros(len(v),bool);ids[t[hits]]=True
    hits|=ids[t].sum(1)>=2
    verts,faces=trim(v,t[hits])
    # Collapse tiny profiles only. Keep a representative from the actual
    # surface, never quantise the corners of a house or the waterline.
    if not sea:
        # Near the station the poster, wooden surround and flower box are
        # millimetres apart. Snapping their corners to a 59 mm cell creates
        # intersecting sheets. Retain the authored positions and discard
        # duplicate triangles including reversed copies (Cull Off).
        _,ids=np.unique(verts[:,:3],axis=0,return_inverse=True)
        keys=np.sort(ids.reshape(-1)[faces],axis=1)
        _,keep=np.unique(keys,axis=0,return_index=True)
        verts,faces=trim(verts,faces[np.sort(keep)])
        print('Paving: original depths,',len(faces),'unique faces',flush=True)
        return verts,faces
    pitch=.086
    cells=np.column_stack([np.rint(verts[:,:3]/pitch),verts[:,6]]).astype('i')
    _,first,indices=np.unique(cells,axis=0,return_index=True,return_inverse=True)
    rep=first[indices.reshape(-1)]
    live=np.all(np.diff(np.sort(rep[faces],axis=1),axis=1)>0,axis=1)
    verts[:,:3]=verts[rep,:3]
    verts,faces=trim(verts,faces[live])
    print('Wet surface',h,'m:',len(faces),'of',len(t),'triangles retained',flush=True)
    return verts,faces

def sail_echo(u,i):
    """Coarsen the 24 columns of each sail to six, keeping all eleven rows.
    A face-area threshold leaves gaps between stripes at the narrow head.
    Keep the same tack, clew, rig animation and paint as bay.cloth.
    """
    p=u[i,:3]
    area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
    rig=u[i,15].max(axis=1)
    fabric=(rig>0)&(rig<.8)
    starts=np.flatnonzero(fabric&~np.r_[False,fabric[:-1]])
    ends=np.flatnonzero(fabric&~np.r_[fabric[1:],False])+1
    # Each cloth block has ten quad rows, one triangular row and four
    # seam tapes. The tapes are only fourteen millimetres wide.
    span=24*(10*2+1+4*2)
    if len(starts)!=6 or not np.all(ends-starts==span*2):
        raise ValueError("Review bay.cloth topology before rebuilding sail reflections")
    large=(area>.057)|((p[:,:,1].max(axis=1)<1.1)&(area>.014))
    # Ropes subtend subpixel widths at the waterline and create
    # disconnected triangles in the simplified silhouette. Preserve the
    # cabin, the mast and the entire lower hull, including its curved bow.
    longest=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).max(axis=1)
    narrow=area/np.maximum(longest,1.e-8)
    hull=i[large&~fabric&(p[:,:,1].max(axis=1)>.01)&((narrow>.020)|(p[:,:,1].max(axis=1)<1.1))]
    cloth=[]
    for begin in starts:
        for off in (begin,begin+span):
            origin=int(i[off,0])
            for row in range(11):
                for col in range(0,24,4):
                    a=origin+(row*24+col)*4
                    b=a+12
                    cloth.append((a,a+1,b+3))
                    if row<10:
                        cloth[-1]=(a,a+1,b+2)
                        cloth.append((a,b+2,b+3))
    cloth=np.array(cloth,dtype='i')
    assert len(cloth)==1512
    # Validate welded edges by their positions, including the sail tips.
    # Each sail has 6 lower + 2*11 side edges. All other edges occur twice.
    for panel in np.split(cloth,12):
        _,indices=np.unique(u[panel,:3].round(5).reshape(-1,3),axis=0,return_inverse=True)
        tri=indices.reshape(-1,3)
        edges=np.sort(np.vstack([tri[:,[a,b]] for a,b in ((0,1),(1,2),(2,0))]),axis=1)
        _,counts=np.unique(edges,axis=0,return_counts=True)
        assert counts.max()==2 and sum(counts==1)==28,"Open or intersecting sail panels"
    print("Twelve continuous sail reflections / 1512 faces / no internal gaps",flush=True)
    return trim(u,np.vstack([hull,cloth]))

def rebuild():
    path=OUT/'island.nagi'
    _,g=read()
    for k in list(g):
        if k[0]==ZONE:del g[k]
    v,t=gather(g)
    g[ZONE,'RainFilm']=receiver()
    g[ZONE,'PavingEcho']=visible(v,t,False)
    v,t=visible(v,t,True)
    # The real sail profile, bow and deckhouse share the movement of the boats.
    u,i=g['10 Horizon','Sails']
    u,i=sail_echo(u,i)
    assert np.all(np.abs(u[:,14])>1.) and np.all(np.abs(v[:,14])<=1.)
    g[ZONE,'SeaEcho']=(np.vstack([v,u]),np.vstack([t,i+len(v)]))
    print('Including',len(i),'moving sail and hull faces',flush=True)
    # Re-use the receiver vertices and diagonals to put the *true* water
    # depth back after both reflection passes, at every covered MSAA sample.
    # The extra surfaces have just 2 + 16 triangles and write no colour.
    g[ZONE,'CleanWater']=g['10 Horizon','Sea']
    g[ZONE,'CleanRain']=g[ZONE,'RainFilm']
    with path.open('rb') as f:
        _,res=struct.unpack('<ii',f.read(8));f.seek(res**2*3,1)
        f.seek(struct.unpack('<i',f.read(4))[0],1);offset=f.tell()
        f.seek(0);header=f.read(offset)
    temp=path.with_suffix('.writing')
    with temp.open('wb') as f:
        f.write(header);f.write(struct.pack('<i',len(g)))
        for key,(v,t) in g.items():
            for field in key:
                b=field.encode('utf8');f.write(struct.pack('<i',len(b)));f.write(b)
            f.write(struct.pack('<ii',len(v),t.size))
            f.write(v.astype('<f4',copy=False).tobytes());f.write(t.astype('<i4',copy=False).tobytes())
    os.replace(temp,path)
if __name__=='__main__':rebuild()