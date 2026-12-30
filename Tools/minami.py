"""Local workshops, coast fittings and cast pavement markers. All dimensions in metres."""
from props import *
import studio
from suzumi import moving,seeded,register
navy='25486a'; enamel='226063'; seafoam='71a9a0'; plum='a44932'; alloy='647988'
def boss(p,r=.012,col=brass):
    with at(p,x=-90):
        cyl(O,r,.008,col,'Glaze',n=8)
        box((0,.0047,0),(r,.0018,r*.16),ink)
def slide(p,q,r,c,m='Glaze',n=10):pipe(p,q,r,c,m,n,cap=True)
def arc(p,r,rad,tone,a0,a1,n=20,mat='Paint'):
    cord([p+V(r*cos(t),0,r*sin(t)) for t in np.linspace(a0,a1,n+1)],rad,tone,mat,7)
def cover(x,z):
    with seeded(107),at((x,.003,z)):
        # A low weathered iron casting: stepped bed, drainage recess, keyed outer rim.
        rim='525b59';dark='263237';iron0='495353'; bronze='bd9057';cream='e3cb91'
        lathe(O,[(.328,-.004),(.328,.003),(.326,.006),(.322,.008),(.307,.008),(.305,.006),(.304,.003),(.298,.003),(.297,.007),(.295,.009),(.25,.009),(.247,.007),(.246,.004),(.242,.004),(.241,.007),(.237,.008),(0,.008)],rim,'Glaze',96)
        for radius,y,col in [(.318,.008,'737970'),(.299,.006,dark),(.284,.009,'787764'),(.253,.009,bronze),(.231,.008,bronze),(.093,.008,dark),(.086,.009,bronze)]:
            torus((0,y,0),radius,.00165,col,'Glaze',84,5)
        # Raised anti-slip lozenges, made as bevelled castings in one batch.
        for k in range(36):
            with at(y=k*10):
                for j in range(2):
                    a=.261+j*.014
                    if k%9==0:continue
                    with at((a,.01,0),y=26 if j else -26):
                        arch(O,(.009,.003,.027),.003,'717975','Glaze',n=2)
                if k%9==0:
                    cyl((.271,.00975,0),.015,.002,dark,'Glaze',n=14)
                    cyl((.271,.011,0),.01,.003,bronze,'Glaze',n=6)
                    box((.271,.0126,0),(.011,.0008,.0023),dark)
        for i in range(2):
            with at(y=i*180):
                arch((0,.009,-.21),(.073,.003,.021),.008,dark,n=4)
                box((0,.011,-.209),(.049,.002,.004),'8b8c75')
        # Seigaiha arcs, a beacon, three gulls and a silhouette of the islands.
        cyl((0,.009,0),.081,.002,navy,'Glaze',64)
        for k,z1 in enumerate([-.028,-.001]):
            box((0,.0117,z1),(.097-.014*k,.0035,.012),cream,'Glaze')
        box((0,.0116,.026),(.013,.003,.041),cream,'Glaze')
        for row in range(3):
            for j in range(-3,4):
                a=.061*(j+.5*(row%2));b=.107+row*.033
                if np.hypot(a,b)>.204: continue
                for rad in [.012,.021,.029]:
                    arc(V(a,.0094,b),rad,.00145,('719696','7cb4b2','85a8a1')[row],.08,pi-.08,12,'Glaze')
        with at((-.082,.0095,-.149)):
            for i in range(7):
                size=.036-.002*i
                box((0,.0005,(i-3)*.009),(size,.0025,.0091),plum if i in (1,2,5) else cream,'Glaze')
            box((0,.0007,-.036),(.048,.003,.006),bronze)
            box((0,.001,-.047),(.025,.003,.013),cream)
            box((0,.001,-.058),(.038,.003,.006),bronze)
            for i in (-1,1):slide((i*.02,.001,-.048),(i*.066,.001,-.04),.0016,bronze)
        cyl((.092,.0105,-.133),.027,.003,plum,'Glaze',26)
        for a,b in [(.01,-.156),(.049,-.126),(.001,-.107)]:
            cord([(a+u,.010,b+v) for u,v in [(-.016,-.005),(-.009,-.005),(0,.002),(.009,-.005),(.016,-.005)]],.0018,cream,'Glaze',5)
        for side in (-1,1):
            for i in range(4):
                pts=[(side*(.11+.011*j),.0094,.053-.022*i-.015*sin(.68*j+side)) for j in range(10)]
                cord(pts,.0021,'83aaa6','Glaze',6)
            for i in range(8):
                with at(y=180*(side<0)+(i-3.5)*9):
                    cyl((.216,.0095,0),.0043,.003,bronze,'Glaze',n=9)

def pier_lamp(s):
    # Porcelain shade with rolled edge, threaded gallery and a wire safety cage.
    with at(mat=np.eye(3)*s):
        for height in (.136,.154):cyl((0,height,0),.07,.01,ink,n=20,cap=False)
        torus((0,.058,0),.085,.007,'c79454','Glaze',26,5)
        for i in range(5):
            with at(y=i*72):
                cord([(.127,-.111,0),(.117,-.176,0),(.083,-.214,0),(.047,-.232,0),(0,-.236,0)],.0041,'675748','Paint',6)
        torus((0,-.196,0),.101,.0045,'8c7652','Paint',30,5)
        cyl((0,-.235,0),.027,.013,brass,n=12)
def paper_lamp(s):
    with at(mat=np.eye(3)*s):
        for i in range(8):
            with at(y=45*i):
                box((.153,0,0),(.009,.218,.009),'785036',skip='ud')
                if i%2==0:slide((.186,.137,0),(.079,.208,0),.004,'8d633a','Paint',6)
        for k in [-2,-1,0,1,2]:
            cyl((0,k*.033,0),.1518,.003 if k else .005,'ba854e' if k else nut,n=28,cap=False)
        for h in [-.117,.115]:cyl((0,h,0),.16,.006,'d3a864',n=28,cap=False)
        cyl((0,.205,0),.087,.012,brass,n=24)
def blur_rings(o):
    # One lighting sample per tube vertex, with periodic smoothing across both
    # axes. Keep the contact under each grip local instead of baked wedges.
    from shallows import RING_SEGMENTS as panels, RING_SECTION as n
    m=len(o)*panels
    cells=np.stack([p.shade.reshape(panels+1,n+1,3)[:panels,:n] for p in o]).reshape(m,n,3)
    def smooth(v,ax,steps):
        for _ in range(steps):v=.25*(np.roll(v,1,ax)+np.roll(v,-1,ax)+2*v)
        return v
    a=smooth(smooth(cells,0,round(8*(m/120)**2)),1,round(3*(n/24)**2))
    a[:,:,0]=.37+.63*a[:,:,0]
    a[:,:,1]=np.maximum(a[:,:,1],.18)
    wrapped=np.pad(a,((0,1),(0,1),(0,0)),mode='wrap')
    for j,q in enumerate(o):q.shade=wrapped[panels*j:panels*(j+1)+1].reshape(-1,3)

