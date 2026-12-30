"""A walk-through local train. Local -Z is outside in each carriage wall."""
from props import *

def handstrap(p,i):
    with at(p,x=0,z=0):
        band='c1ada0' if i%3 else '997966'
        box((0,-.095,0),(.032,.182,.012),band)
        pipe((-.025,0,0),(.025,0,0),.028,band,n=14,cap=True)
        for s in (-1,1):
            pipe((s*.019,0,0),(s*.023,0,0),.029,iron,n=14)
            pipe((s*.012,-.032,.006),(s*.012,-.138,.006),.0012,sand,n=5)
        with at((0,-.253,0),x=90):
            torus(O,.072,.012,iv,'Glaze',n=28,h=8)
        box((0,-.171,0),(.037,.054,.029),band,bevel=.004)
        for s in (-1,1):orb((0,-.162,.015*s),(.014,.014,.007),brass,n=10,m=4)

def glass_pane(p,width,h):
    with at(p):
        face(O,X*width,Y*h,white,'CarGlass',UV)


def wall(platform):
    # Main structure. Deliberate 1.23 metre gap for boarding on the platform side.
    opening=-4.384
    sections=[(-6.317,opening-.617),(opening+.617,6.317)] if platform else [(-6.317,6.317)]
    for lo,hi in sections:
        x=(lo+hi)*.5;a=hi-lo
        box((x,.556,0),(a,1.1,.092),rail)
        box((x,.557,.052),(a-.016,1.102,.012),rice)
        for h,c,t in [(.13,brick,.057),(.938,iv,.058),(1.03,iv,.064),(1.113,rail,.072)]:
            box((x,h,-.054),(a-.012,t,.013),c)
        for h,c in [(.165,ink),(.29,nut),(.937,ash),(1.109,nut)]:
            box((x,h,.079),(a-.021,.056,.038),c)
        solid((x,1.323,0),(a,2.655,.11),'Carriage side')
    box((0,2.472,0),(12.634,.476,.091),iv)
    box((0,2.342,-.051),(12.654,.038,.065),iron)
    box((0,2.593,-.051),(12.643,.044,.028),rail)
    box((0,2.665,-.051),(12.633,.063,.033),iron)
    for j in range(11):
        x=(j-5)*1.096
        if j in (1,9):
            if platform and j==1:
                # Recessed twin sliding doors are already open, with visible seals.
                box((x,2.265,0),(1.316,.086,.184),iron)
                for d in [-1,1]:
                    box((x+d*.632,1.198,0),(.048,2.194,.181),ink)
                    box((x+d*.687,1.198,0),(.036,2.194,.182),gold)
                    pipe((x+d*.668,.934,.185),(x+d*.668,2.115,.185),.022,iron,n=10,cap=True)
                    for y in [.949,2.073]:
                        pipe((x+d*.668,y,.081),(x+d*.668,y,.19),.021,iron,n=8)
                    for k in [0,1]:
                        box((x+d*.744,1.238+k*.33,-.095),(.056,.208,.026),gold)
                for dz in (-.08,-.027,.036,.086):
                    box((x,.108,dz),(1.235,.014,.022),gold if dz<-.04 else iron)
                for dx in [-.39,.39]:box((x+dx,2.369,-.065),(.299,.049,.034),'ffcf7c','Glow')
                sign((x,2.462,-.064),1.035,.226,'local')
                solid((x,2.47,0),(1.245,.463,.135),'Door top')
            else:
                box((x,1.193,0),(1.153,2.207,.119),pine)
                for d in [-1,1]:
                    xx=x+d*.278
                    box((xx,1.214,-.063),(.519,2.19,.054),rice)
                    box((xx,.567,-.097),(.512,.93,.027),rail)
                    for side in [-1,1]:
                        arch((xx,1.665,side*.116),(.386,.967,.049),.051,ink,axis='z')
                        arch((xx,1.665,side*.143),(.343,.907,.013),.042,'607298','Window',axis='z')
                        box((xx+d*.151,1.017,side*.116),(.038,.232,.045),iron)
            continue
        b=.456
        if j==0 and platform:x-=.068
        if j==2 and platform:x+=.065
        if platform and j in [0,2]:b=.372
        for side in [-1,1]:
            xx=x+(b+.055)*side
            if not ((j==0 and side==-1) or (j==10 and side==1)):
                box((xx,1.666,0),(.108,1.145,.093+.002*(j%2)),iv)
            box((x+side*b,1.672,0),(.035,1.141,.111),pine)
        for h0,h1 in [(1.105,.135),(1.994,.039),(2.22,.064)]:
            box((x,h0,0),(b*2+.067,h1,.126),ink)
        # Inset the jamb by half a mullion so adjacent windows never share a face.
        for sy in [-1,1]:
            for sx in [-1,1]:
                with at((x+sx*(b-.021),1.686+sy*.5,0),z=-sx*sy*45):
                    box(O,(.038,.088,.122),ink)
        box((x,1.138,-.062),(b*2+.096,.062,.081),iron)
        box((x,1.132,.079),(b*2+.058,.045,.079),oak,'Wood')
        pipe((x-b-.025,1.151,.117),(x+b+.025,1.151,.117),.0055,brass,n=10)
        glass_pane((x,1.683,0),2*b,1.041)
        for side in [-1,1]:
            box((x+side*(b-.045),1.996,.058),(.026,.058,.041),iron)
            for h0 in [.283,.834]:
                orb((x+side*b,h0,-.05),(.018,.018,.008),'cca5a2',n=6,m=3)
        # Rolled linen shades are mounted inside at different heights.
        pipe((x-b,2.222,.078),(x+b,2.222,.078),.034,rice,'Linen',22)
        if (j in (3,7,10) and platform) or (j in (2,8) and not platform):
            ln=.184+(j%3)*.096
            box((x,2.2-ln*.5,.07),(1.96*b,ln,.011),iv,'Linen')
            box((x,2.2-ln,.068),(1.966*b,.022,.026),nut)
        if j in [2,4,6,8,10]:
            with at((x,2.453,.076),180):
                trim(O,.753,.196,.031,'train' if j in (2,8) else 'local',nut,gap=.011)
    for side in [-1,1]:
        # Replace two overlapping posts with a single continuous enamel panel.
        lower=5.919 if (platform and side<0) else 5.935
        box((side*(6.329+lower)*.5,1.683,0),(6.329-lower,1.181,.097),iv)
        with at((side*6.261,1.667,.044)):
            arch(O,(.023,1.127,.013),.006,'d5c8af',n=5)
            for y in (-.457,.457):
                with at((0,y,.007),x=90):
                    cyl(O,.006,.003,brass,'Glaze',14)
                    box((0,.0016,0),(.008,.0006,.001),ink,bake=False)
        for h0 in [.177,1.061,2.303]:
            box((side*6.181,h0,-.051),(.121,.031,.027),brass)
    for x in [-2.632,2.632]:
        trim((x,.697,-.065),1.274,.312,.046,'train',rail,gap=.014)

def long_seat(platform):
    # Side-facing moquette bench, six passenger places in two facing rows.
    with at((0,0,.12)):
        box((0,.257,.203),(6.67,.288,.527),nut,'Wood',skip='bd')
        for h in (.116,.344):
            box((0,h,.463),(6.654,.026,.027),iron)
        for j in range(9):
            x=(j-4)*.737
            with at((x,0,0)):
                fabric='596995' if platform else '904554'
                soft((0,.43,.237),(.737,.167,.567),tint(fabric,1-.02*(j%3)),n=24,m=12,exp=.37)
                piping=tint(fabric,1.29)
                cord([(.368*float(np.sign(cos(a)))*abs(cos(a))**.37,.432,.237+.284*sin(a)**.37)
                      for a in np.linspace(0,pi,21)],.0038,piping,'Linen',5)
                with at((0,.772,.011),x=-7):
                    soft(O,(.737,.674,.185),fabric,n=24,m=12,exp=.32)
                    # The narrow woven stripe follows the upholstery rather than floating at its ends.
                    for y0,y1,tone in ((.164,.19,sand),(.197,.201,piping)):
                        strip=[]
                        for k in range(25):
                            x=.342*sin((k-12)*pi/24)
                            for y in (y0,y1):
                                z=.0925*max(0,1-abs(x/.3685)**6.25-abs(y/.337)**6.25)**.16
                                strip.append((x,y,z+.0018))
                        mesh(strip,[(2*i,2*i+2,2*i+3) for i in range(24)]+[(2*i,2*i+3,2*i+1) for i in range(24)],tone,'Linen',n=Z)
                if j%3==1:
                    seat((0,.51,.268),'海景座 · Sit',(0,.117,.929),.687)
                for k in [-.23,0,.23]:box((k,.253,.478),(.13,.033,.012),iron)
        solid((0,.286,.211),(6.684,.426,.555),'Carriage bench')
        for j in [-1,1]:
            x=3.347*j
            board((x,.627,.204),(.063,.997,.607),ash,bevel=.009)
            pipe((x,.252,.496),(x,2.429,.496),.023,iron,'Glaze',10)
            for y in (.314,1.09,2.052,2.384):
                cyl((x,y,.496),.036,.028,iron,'Glaze',n=18)
                cyl((x,y+.01,.496),.037,.006,sand,n=18,cap=False)
            solid((x,.767,.241),(.082,1.43,.569),'Seat partition')
        # Overhead rack, tubular grab rail and individual suspended rings.
        for z in [.224,.302,.38,.458,.536]:
            pipe((-3.355,2.047,z),(3.355,2.047,z),.013,iron,'Glaze',7)
        for x in [-3.355,-1.498,0.,1.498,3.355]:
            beam((x,2.063,0),(x,2.062,.546),.036,iron,'Paint')
            beam((x,2.327,0),(x,2.062,.513),.028,iron,'Paint')
            pipe((x,2.125,.69),(x,2.533,.69),.018,iron,n=8)
        pipe((-3.425,2.119,.69),(3.425,2.119,.69),.021,iron,'Glaze',10,cap=True)
        for i in range(10):handstrap(((i-4.5)*.711,2.119,.69),i)
        if platform:
            # A leather weekender stowed on the luggage rack.
            arch((.78,2.182,.302),(.65,.242,.382),.07,nut,'Linen',axis='z')
            for x in [.59,.97]:
                box((x,2.184,.303),(.051,.255,.392),rust)
                box((x,2.19,.503),(.061,.062,.014),brass)
            cord([(.777+.095*cos(t),2.296+.082*sin(t)**.59,.352) for t in np.linspace(0,pi,21)],.015,bark,n=10)
            for x in (.59,.97):
                for y in (2.164,2.219):
                    orb((x,y,.51),(.012,.012,.007),sand,n=9,m=5)
                box((x,2.17,.513),(.039,.021,.007),bark,bevel=.002)

def endwall():
    # Local door centre faces -Z, with a transparent windscreen.
    box((0,.566,0),(2.424,1.128,.126),rail)
    box((0,.62,.075),(2.428,.939,.038),rice)
    box((0,2.455,0),(2.452,.463,.146),iv)
    for x in [-1.188,-.395,.395,1.188]:
        box((x,1.683,0),(.125,1.243,.135),iv)
    for x in [-.79,0,.79]:
        for j in [-1,1]:
            box((x+j*.317,1.686,-.027),(.05,1.145,.131),ink)
        for y in [1.134,2.016,2.236]:
            box((x,y,-.038),(.676,.067,.126),ink)
        glass_pane((x,1.689,0),.629,1.116)
        if x:
            with at((x,.795,-.082),x=-90):
                cyl(O,.151,.115,iron,n=28)
                cyl((0,.063,0),.133,.019,brass,n=26)
                orb((0,.072,0),(.214,.079,.214),'ff6749','Glow',18,7)
            halo((x,.792,-.15),.741,'ffb871')
    trim((0,2.503,-.079),.963,.233,.042,'local',ink,gap=.011)
    with at((0,2.792,-.118),x=-90):
        lathe(O,[(.171,-.123),(.19,-.079),(.194,-.071),(.194,.081),(.19,.096),(.183,.107),(.163,.111),(.149,.109),(.141,.096)],nav,'Paint',52)
        for y,r0,tone in ((-.044,.195,iron),(.077,.194,iron),(.106,.168,brass)):
            torus((0,y,0),r0,.006,tone,'Glaze',52,7)
        lathe(O,[(.148,.091),(.145,.111),(.138,.121),(.113,.13),(.073,.136),(.035,.139),(0,.14)],'ffedc2','Glow',52)
        for i in range(8):
            with at(y=45*i):cyl((.181,.107,0),.006,.011,sand,'Glaze',8)
    halo((0,2.792,-.27),1.23)
    for x in [-.383,.383]:
        box((x,1.231,-.077),(.052,2.246,.056),pine)
    box((0,.137,-.064),(2.303,.089,.19),ink)
    box((0,.445,-.074),(.557,.167,.063),iv)
    sign((0,.445,-.11),.531,.142,'post')
    for sx in [-1,1]:
        # One continuous curved corner instead of six overlapping boxes.
        # All paint bands share the exact same end rings. The old rounded
        # corners overlapped by 11 mm at the waist and 31.5 mm at the roof.
        for low,high,col in [(-.0095,1.0625,rail),(1.0625,2.604,iv),(2.604,2.678,ink)]:
            for side,radius in [(-1,.098),(1,.198)]:
                pts=[];ns=[];tri=[]
                for k in range(25):
                    a=pi*k/48
                    vec=V(sx*cos(a),0,-sin(a))
                    for y in (low,high):
                        pts.append(V(sx*1.163,y,.149)+vec*radius)
                        ns.append(vec*side)
                    if k:
                        t=2*k
                        tri.extend([(t-2,t-1,t),(t,t-1,t+1)])
                if sx*side>0:tri=[(i,k,j) for i,j,k in tri]
                mesh(pts,tri,col,n=ns)
    solid((0,1.332,.003),(2.634,2.679,.152),'Cab end')

def coach():
    box((0,.03,0),(2.607,.144,12.741),iron)
    solid((0,.018,0),(2.654,.163,12.789),'Carriage floor')
    box((0,2.586,0),(2.587,.172,12.739),rice)
    solid((0,2.554,0),(2.576,.142,12.687),'Coach ceiling')
    for j in range(13):
        board((0,.101,((j-6)*.981)),(2.487,.012,.978),tint('ac8b6b',1.-j%3*.021),skip='dlr')
    for i in range(2):
        with at(y=180*i):
            with at((0,0,6.406),180):endwall()
            with at((-1.312,0,0),90):
                wall(i==0)
                long_seat(i==0)
            for x in [-.486,.486]:
                for j in [1.037,3.11,5.153]:
                    arch((x,2.462,j),(.179,.058,1.39),.078,iron,n=3)
                    arch((x,2.43,j),(.117,.019,1.291),.05,'fffbdc','Glow',n=3)
            for z in [1.048,3.115,5.11]:
                lamp((0,2.317,z),2.97,1.18)
                for k in range(6):box((0,2.493,z-.218+k*.086),(.427,.025,.037),iron)
    # Driver's wooden parcel desk at the ocean end, open to visitors.
    board((0,.633,6.064),(2.39,.668,.477),nut)
    board((0,.982,6.022),(2.466,.062,.583),ash)
    solid((0,.53,6.06),(2.381,.968,.592),'Cab counter')
    from cab import console
    console()
    for sx in [-1,1]:
        box((1.041*sx,1.527,-5.515),(.127,1.88,.071),nut,'Wood')
        with at((sx*.7,1.384,-5.512),180):
            trim(O,.562,.732,.062,3 if sx<0 else 2,ash,'Art')
            trim((0,-.54,0),.56,.176,.057,'pillow' if sx<0 else 'local',nut,gap=.018)
    box((0,1.294,-5.572),(2.522,2.341,.075),rice)
    solid((0,1.295,-5.583),(2.552,2.435,.111),'Rear partition')
    with at((0,1.302,-5.523),180):
        box(O,(.821,2.336,.068),nut,'Wood')
        arch((0,.313,-.052),(.576,.772,.042),.058,ink,axis='z')
        arch((0,.313,-.081),(.528,.714,.022),.047,'536687','Window',axis='z')
        sign((0,-.316,-.037),.577,.154,'post')
        box((.312,-.237,-.071),(.026,.208,.045),brass)
