"""Hand-sized fishing gear for the sorting bench and the co-op's south wall."""
from props import *

def tub(w0,d,h,body,rim,paper,number,ice=False):
    # Tapered moulding, rounded corner guards, recessed lifting slots.
    a=w0/2;b=d/2
    arch((0,h*.461,0),(w0-.034,h*.856,d-.032),.032,body,n=6)
    arch((0,.017,0),(w0-.009,.027,d-.008),.028,rim,n=6)
    arch((0,h-.031,0),(w0,.026,d),.033,rim,n=6)
    arch((0,h-.013,0),(w0-.012,.014,d-.012),.026,body,n=6)
    arch((0,h-.004,0),(w0-.059,.009,d-.052),.016,rim,n=5)
    arch((0,h+.001,0),(w0-.082,.005,d-.074),.014,body,n=4)
    for side in (-1,1):
        for sg in (-1,1):
            arch((side*(a-.046),h*.46,sg*(b-.02)),(.034,h-.05,.023),.009,rim,n=3)
            box((side*(a-.072),h*.45,sg*(b-.016)),(.008,h-.057,.014),rim,bake=False)
        with at((side*(a-.014),h*.61,0),-side*90):
            arch(O,(d*.508,.063,.018),.019,rim,axis='z')
            arch((0,-.003,-.0095),(d*.416,.041,.008),.016,'302c2b',axis='z')
            box((0,-.019,-.014),(d*.36,.005,.003),'746653',bake=False)
        for j in (-1,1):
            for i in range(3):
                x=side*(a-.098-.016*i)
                box((x,h*.46,j*(b-.016)),(.008,h*.56,.012),rim,bake=False)
    # A sunken handhold, with a slight curved lip, and printed batch ticket.
    if not ice:
        with at((-.079,h*.656,-b+.014)):
            arch(O,(.253,.065,.019),.023,rim,axis='z',n=5)
            arch((0,0,-.011),(.212,.042,.008),.018,'41372f',axis='z',n=5)
            arch((0,-.016,-.016),(.18,.006,.004),.002,'957344',axis='z',n=3)
            arch((0,.026,-.013),(.201,.012,.013),.005,'e6bd72',axis='z',n=3)
        with at((.139,.099,-b+.012),z=number*1.2-2):
            sign(O,.171,.063,paper)
        for j in range(4):
            for i in range(4):
                x=-.217+.074*i
                arch((x,.052+j*.016,-b+.016),(.056,.008,.0024),.0034,'715128',axis='z',n=2)
        for j in range(number+1):
            box((.08+.025*j,.161,-b+.015),(.016,.016,.007),'ad452c',bake=False)
    else:
        with at((0,h*.45,-b+.012),z=.74*(number-1)):
            sign(O,.201,.071,paper)
        for x in [-.157,.157]:
            for j in range(3):
                arch((x,.044+.016*j,-b+.016),(.056,.008,.003),.003,'294454',axis='z',n=2)

def stacked():
    for k in range(4):
        with at((-6.632+.007*sin(k*4),.006+.253*k,-19.762+.006*cos(2*k)),(-1.3,1.1,.4,-2.2)[k]):
            tub(.747,.546,.25,('c68439','d18d33','ca8935','e1a342')[k],('e7c18b','e7b972','ebcf95','f7d396')[k],('m_net','m_catch','m_ocean','m_net')[k],k)
            if k==3:
                for x in [-.256,.256]:
                    for sign0 in (-1,1):
                        box((x,.119,sign0*.274),(.017,.244,.004),'417875',bake=False)
                    box((x,.255,0),(.017,.003,.55),'498780',bake=False)
                    arch((x,.258,-.113),(.022,.005,.047),.003,'dfd6ae')
                with at((0,.255,-.066),x=90,z=-6):sign(O,.292,.102,'m_net')
    solid((-6.631,.518,-19.762),(.759,1.033,.569),'Stacked fish crates')

def coil(p,s=1):
    # Laid hemp, coiled as one continuous line with a tucked-in free end.
    with at(p):
        turns=5.54
        pts=[]
        for t in np.linspace(0.,turns,246):
            radius=(.188+.016*sin(2.813*t)+.012*cos(3.6*t)) if t<4.35 else .185-.078*(t-4.35)
            a=t*tau+1.12
            pts.append(V(cos(a)*radius,.017+.031*t+.003*cos(2*a+t),sin(a)*radius*.947)*s)
        a=pts[-1];b=a+(a-pts[-2])*5
        mid=V(.014,.14,.212)*s;handle=V(.013,.069,-.049)*s
        for a0,a1,a2,a3 in [(a,b,mid+handle,mid),
                (mid,mid-handle,V(.018,.018,.241)*s,V(.081,.018,.25)*s)]:
            for u in np.linspace(0.,1.,15)[1:]:
                pts.append(a0*(1-u)**3+3*a1*u*(1-u)**2+3*a2*(1-u)*u*u+a3*u**3)
        laid_line(pts,.016*s,'c19765',n=16)
        for end in (pts[0],pts[-1]):
            orb(end,V(.031,.031,.031)*s,'a17a51',n=12,m=6)
        for i in (-1,0,1):
            # Take the actual six cross-sections, then wind each binding
            # along their common outer tangents, including the last turn.
            radial=norm(V(-.47,0,-1.));across=cross(radial,Y)
            cut=np.dot(pts,across)-.0091*i*s
            rings=[]
            for j in np.flatnonzero(cut[1:]*cut[:-1]<=0):
                p0=pts[j]+(pts[j+1]-pts[j])*cut[j]/(cut[j]-cut[j+1])
                if p0@radial>.072*s:rings.append(p0)
            assert len(rings)==6
            loop=[]
            for angle in np.arange(48)*tau/48:
                direction=cos(angle)*radial+sin(angle)*Y
                loop.append(max(rings,key=lambda q:q@direction)+.0209*s*direction)
            cord(loop+[loop[0]],.0041*s,'375464',n=8)

def gear():
    for i in range(3):
        with at((.643+.006*i,.95+.156*i,-.063),y=(-1,1.6,-1.4)[i]):
            tub(.598,.446,.153,('8ca7aa','afc8bc','c1d4c6')[i],'526677',('m_catch','m_net','m_ocean')[i],i,True)
    coil((-.695,.949,-.017),.993)
    # Round net floats threaded onto a knotted cotton line.
    with at((-.114,1.035,-.109),y=-11):
        for j,(tone,band) in enumerate((('f4b23c','506877'),('cf492c','f5edcc'),('f8c85a','d2472d'))):
            with at(((j-1)*.181,0,0),z=90):
                orb(O,(.164,.169,.164),tone,'Glaze',n=32,m=18)
                lathe(O,[(.081,-.016),(.083,-.011),(.083,.011),(.081,.016)],band,'Paint',32)
                for side in (-1,1):cyl((0,.082*side,0),.017,.014,brass,n=16)
        cord([(-.368,-.079,.064),(-.349,-.075,.033),(-.337,-.057,.013),
              (-.326,-.031,.01),(-.311,-.012,.005),(-.299,-.004,.002),
              (-.282,0,0),(.273,0,0),(.285,-.009,.006),(.292,-.029,.018),
              (.294,-.057,.029),(.292,-.075,.05),(.283,-.079,.081),(.265,-.078,.1)],.0054,iv,n=10)
        for side in [-1,1]:
            with at((.273*side,0,0),z=87):torus(O,.01,.0047,sand,n=14,h=6)

