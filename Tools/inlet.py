"""Hand-placed details around Shiomi and the two visible fishing harbours."""
from studio import *
from greenery import distant_spray

def decorate(width,h,upper):
    x,y,z=w(O)
    rng=random.Random(round(x*191+z*47))
    f=-1.8685
    def plank(p,d,c):box(p,d,c,'Far',bake=False)
    ind=rng.randrange(6)
    trim=['80543a','526666','755039','495559','796247','4a4640'][ind]
    cloth=['477b91','a7593c','907147','487e75','575676','a34743'][ind]
    # Shadows along lintels and the ends of the tiled ridge.
    for side in (-1,1):
        plank((side*.5*width,h+.29,0),(.126,.59,.125),trim)
        for s in (-1,1):
            pipe((side*(width*.5+.346),h+1.027,0),(side*(width*.5+.346),h-.097,s*2.175),.083,trim,'Far',8,cap=True)
        plank((0,h-.207,side*2.178),(width+.724,.072,.104),'36484a')
    for floor in range(2 if h>4.406 else 1):
        yy=h-1.281-2.23*floor
        plank((0,yy+.573,f-.019),(width-.242,.26,.028),rgb(trim)*.73)
        for s in (-1,1):
            cx=s*width*.23
            for j in (-1,1):
                plank((cx+j*width*.187,yy,f-.175),(.073,1.404,.073),trim)
            plank((cx,yy-.59,f-.169),(width*.381,.088,.064),trim)
            if rng.random()<.42:
                drop=rng.uniform(.35,.81)
                plank((cx,yy+.638-drop*.5,f-.235),(width*.354,drop,.049),'b89963')
                for n in range(2,round(drop/.072)):
                    plank((cx,yy+.638-n*.072,f-.266),(width*.356,.014,.019),'8e6b46')
                plank((cx,yy+.638-drop,f-.242),(width*.368,.061,.069),'63402a')
            if floor==0 and (upper or h<4.406) and rng.random()<.81:
                plank((cx,yy-.597,f-.308),(width*.321,.184,.222),'95533d')
                for k in range(5):
                    pos=V(cx+(k-2)*width*.053,yy-.464,f-.321)
                    orb(pos,(.302,.257,.233),'507244','Far',8,4)
                    orb(pos+V(.042,.097,-.083),(.121,.104,.119),rng.choice(['f5dec9','ec8d88','d95f49']),'Far',6,4)
        if not floor and not upper and h>4.406:
            # Balconies with striped retractable fabric shades and brackets.
            if ind%3!=2:
                with at((0,yy+.764,f-.524),x=-14):
                    for k in range(13):
                        xx=(k-6)*(width-.14)/13
                        c=cloth if k%2==0 else 'e7dfc5'
                        plank((xx,0,0),((width-.14)/13,.047,.998),c)
                        plank((xx,-.067,-.481),((width-.14)/13,.129,.043),c)
            for s in (-1,1):
                beam((s*width*.42,yy-.821,f-.701),(s*width*.42,yy-1.246,f-.077),.074,trim,'Far')
    if not upper:
        x=width*.264
        plank((x,.472,f-.148),(.754,.894,.156),trim)
        for k in range(6):plank((x+(k-2.5)*.107,.463,f-.236),(.047,.831,.032),'b69266')
        plank((x,.928,f-.277),(.934,.094,.43),'374b4f')
        for k in range(3):plank((x+(k-1)*.256,.72,f-.432),(.244,.32,.021),cloth)

def quay(side,j,a,b):
    if j not in (1,3,5,8):return
    p=(a+b)*.5
    with at(p):
        # Fenders, mooring posts and their iron cleats, below the rail.
        for x in (-.335,.335):
            pipe((x,.041,-.086),(0,-.724,-.178),.021,'a48554','Far',6)
        with at((0,-.712,-.187),x=90):
            torus(O,.245,.066,'323841','Far',18,7)
        box((0,.159,.57),(.372,.097,.273),'42555a','Far')
        cyl((0,.31,.57),.103,.264,'415054','Far',10)
        cyl((0,.46,.57),.147,.084,'c17b41','Far',12)

def port(angle,dist,width):
    rng=random.Random(7743+angle)
    # Slender projecting waterfronts break up the painted shoreline in stereo.
    for bank in (-1,1):
        if bank==1 and angle==249:continue
        with at((width*bank*.298,-1.177,dist+(8 if angle==249 else 0)-.75),bank*11):
            length=width*.224
            def plank(p,d,c):box(p,d,c,'Far',bake=False)
            # A curved stone landing in front of the hamlet, with broken waterline.
            for j in range(19):
                u=(j-9)/9
                x=u*length*.49
                z=1.47*u*u+.33*sin(j*.78)
                y=.39+.039*cos(j*.55)
                plank((x,y-.525,z+2.93),(length*.059,1.05,6.3),'4c6063')
                plank((x,y,z+.015),(length*.061,.083,.493),'a5a28c')
                for k in range(2):
                    r0=rng.uniform(.45,.94)
                    orb((x+k*.344,.04,z-.43-rng.random()*.24),(r0*1.37,r0*.88,r0),'66746c','Far',9,5)
                if j%4==1:
                    cyl((x,y+.13,z-.118),.081,.34,'483d33','Far',8)
                    cyl((x,y+.294,z-.118),.095,.058,'ddd8c6','Far',8)
            for j in range(5):
                u=j-2
                x=u*length*.173
                ww=length*rng.uniform(.11,.145)
                h=[1.08,1.91,1.38,2.04,1.47][j if bank<0 else 4-j]
                z=1.29+.48*u*u+rng.uniform(.06,.42)
                y=.45+.087*u*u
                col=rng.choice(['ccbda1','a6b9ba','d8b999','9d775b','99a8a9'])
                tile=rng.choice(['445364','6e4739','384853','476576'])
                with at((x,y,z),u*11+rng.uniform(-5,5)):
                    plank((0,-.256,0),(ww+.094,.556,1.88),'67706b')
                    plank((0,h*.5,0),(ww,h,1.63),col)
                    for side in (-1,1):
                        with at((0,h+.16,side*.456),x=side*23):
                            plank(O,(ww+.361,.106,1.102),tile)
                            face((0,.059,0),X*(ww+.353),Z*(-side*1.084),'a2b4bd' if j!=1 else 'd89d74','Kawara',UVrect(0,0,1.2,.56),bake=False)
                        plank((ww*.226*side,h*.676,-.846),(ww*.382,h*.305,.077),'384348')
                        if rng.random()<.58:face((ww*.226*side,h*.676,-.892),X*ww*.311,Y*h*.241,'f7d198','LanternWindow',UV)
                        plank((ww*.226*side,h*.678,-.901),(.039,h*.31,.035),'564938')
                        plank((ww*.47*side,h*.48,-.843),(.083,h,.093),'564134')
                    plank((0,h+.355,0),(ww+.423,.08,.134),tile)
                    plank((0,h*.415,-.948),(ww+.182,.079,.409),tile)
                    plank((0,h*.198,-.869),(ww*.75,h*.421,.129),'514842')
                    for k in range(6):plank(((k-2.5)*ww*.122,h*.198,-.946),(.047,h*.394,.048),'91735b')
                    if h>1.6:
                        plank((0,h*.361,-1.186),(ww*.82,.166,.052),['49596b','9f5143','446b6e'][j%3])
                        pipe((ww*.29,h+.33,0),(ww*.29,h+1.07,0),.018,'494f50','Far',6)
                # Connect the shore to the inland canopy in several depth planes.
                for k in range(4):
                    p=V(x+rng.uniform(-1.,1.),rng.uniform(1.96,3.59),z+1.26+.622*k)
                    pipe(V(p[0],.08,p[2]),p,.099,'69523c','Far',7)
                    distant_spray(p,rng.uniform(2.7,4.38),rng.uniform(2.25,3.15),2.05,'8ca476')
                p=V(x+ww*.59,1.12+rng.random()*.64,z-.97)
                pipe(V(p[0],.11,p[2]),p,.064,'69523c','Far',7)
                distant_spray(p,1.687,1.687,1.1,'759359')
            for side in (-1,1):
                for j in range(5):
                    p=V(side*(length*.419+j*.353),.13,1.6+.41*j)
                    orb(p,(3.02,1.01+.226*j,2.51),'697869','Far',10,6)
                    distant_spray(p+Y*(.72+j*.183),2.91,2.028,2.28,'739657')
            for j in (-1,1):
                cyl((j*.544,.14,-1.724),.072,1.075,'584532','Far',8)
            plank((0,.391,-.999),(1.264,.123,2.288),'8a7455')
            with at((1.62,.008,-2.61),-9*bank):
                lathe(O,[(.78,-.18),(1.27,.139),(1.34,.278),(1.27,.361),(0,.365)],'334c61','Far',18,ell=.314)
                lathe(O,[(1.341,.271),(1.352,.357),(1.233,.413),(0,.413)],'e2dac3','Far',18,ell=.317)
                plank((.18,.581,0),(.91,.347,.562),'e2dbc7')
                plank((.18,.698,-.283),(.858,.177,.041),'314657')
                plank((.18,.82,0),(1.086,.079,.712),'45757c')
                pipe((.316,.807,0),(.316,1.68,0),.027,'4e5554','Far',7)
                plank((.453,1.561,0),(.291,.163,.037),'cc4635')
