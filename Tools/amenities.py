"""Small working objects. Every moving part has a physical pivot in world space."""
from props import *

def pivot(name,p):
    meta.setdefault('rig',[]).append(dict(n=name,p=w(p).tolist(),y=yaw()))
    return batch(name)

def button(name,p,d,index,key,label):
    meta.setdefault(key,[]).append(dict(n=name,p=w(p).tolist(),d=list(d),y=yaw(),index=index,label=label))

def fizzy(p,syrup):
    with at(p):
        name='Melon' if syrup=='96c968' else 'Peach'
        lathe(O,[(0,.003),(.047,.003),(.052,.006),(.052,.009),(.047,.014),(.02,.019),
                 (.014,.025),(.01,.044),(.011,.061),(.014,.067),(.03,.079),(.044,.09),
                 (.056,.186),(.055,.194),(.052,.195),(.051,.185),(.04,.092),(.02,.081),(0,.079)],sky,'Glass',44)
        torus((0,.01,0),.05,.0019,rice,'Glaze',34,5)
        torus((0,.193,0),.054,.0018,white,'Glaze',44,5)
        for i in range(4):
            torus((0,.039+.004*i,0),.0105,.00086,iv,'Glaze',24,5)
        with pivot('Juice '+name,(0,.087,0)):
            lathe(O,[(0,.087),(.037,.087),(.041,.091),(.051,.173),(.0515,.18),(.050,.178),(0,.178)],syrup,'Glaze',44)
            for i in range(32):
                a=r(0,tau);y=r(.098,.174);rr=.041+.124*(y-.09)
                rad=r(.0011,.0047)
                orb((rr*cos(a),y,rr*sin(a)),(rad,rad*1.12,rad),iv,'Glaze',n=6,m=4)
            for j in range(6):
                a=j*tau/6
                with at((.026*cos(a),.175,.026*sin(a)),r(-15,80),r(-22,17),r(-25,18)):
                    soft(O,(.028,.026,.026),'f0fffa','Glass',n=9,m=5)
        with pivot('Float '+name,(-.008,.19,0)):
            orb((-.008,.192,0),(.083,.078,.084),iv,'Glaze',n=22,m=13)
            orb((-.024,.232,.003),(.029,.029,.029),ver,'Glaze',n=17,m=9)
            cord([(-.024-.026*t,.245+.028*t+.008*sin(t*pi),0) for t in np.linspace(0,1,9)],.0016,pine,n=6)
            for j in range(11):
                a=tau*j/11
                orb((-.008+.034*cos(a),.18,-.002+.034*sin(a)),(.019,.025,.021),bone,'Glaze',n=8,m=5)
        pipe((.006,.092,0),(.075,.299,0),.0046,iv,n=14,cap=True)
        for j in range(14):
            d=V(.069,.207,0)/14
            pipe(V(.006,.092,0)+j*d,V(.006,.092,0)+(j+.43)*d,.0048,red,n=14)
        with at((.075,.299,0),z=-18):
            disk((0,.0006,0),.0034,bark,sides=12)
            torus(O,.0042,.00055,white,n=12,h=4)

def fan(p):
    with at(p):
        arch((0,.019,0),(.341,.038,.286),.071,'c8bfab','Glaze',n=8)
        arch((0,.036,0),(.332,.027,.279),.067,iv,'Glaze',n=8)
        lathe((0,0,.053),[(.088,.045),(.08,.055),(.056,.066),(.036,.08),(.031,.09),(.031,.296),(.027,.327),(.024,.43)],'c4d9c6','Glaze',24)
        for y in (.095,.292,.303):cyl((0,y,.053),.032,.006,gold,'Glaze',22)
        # Piano keys with independent trigger volumes, within reach from the counter.
        for i in range(4):
            x=-.096+i*.064
            arch((x,.049,-.065),(.058,.005,.064),.011,pine)
            with pivot('Fan key '+str(i),(x,.062,-.065)):
                arch((x,.061,-.065),(.049,.021,.056),.009,[red,'d0d3d4','728ea9',jade][i],'Glaze')
                box((x,.0718,-.077),(.023,.0016,.0035),iv)
            button('Wind '+str(i),(x,.072,-.068),(.061,.058,.091),i,'fanKeys',['关扇 · Off','微风 · Low','和风 · Mid','强风 · High'][i])
        with at((0,.0501,-.113),x=90):sign(O,.256,.036,'s_fan')
        button('Oscillator',(0,.451,0),(.402,.397,.218),-1,'fanKeys','转动风扇 · Cycle')
        pivotPoint=(0,.459,.053)
        with pivot('Fan cage',pivotPoint),at((0,.459,-.014),x=-90):
            lathe(O,[(0,-.191),(.042,-.185),(.067,-.162),(.079,-.112),(.081,-.073),(.073,-.047),(0,-.047)],jade,'Glaze',28)
            for v in (-.149,-.129,-.109):torus((0,v,0),.079+min(0,(v+.12)*.2),.0024,ink,n=24,h=4)
            cyl((0,-.039,0),.024,.073,iron,n=16)
            for rp,y in [(.051,.083),(.11,.075),(.184,.055),(.232,.014),(.232,-.011),(.175,-.044),(.077,-.053)]:
                torus((0,y,0),rp,.0033 if rp<.23 else .0047,iv,'Glaze',n=48,h=5)
            for j in range(24):
                with at(y=j*15):
                    cord([(.046,.083,0),(.108,.075,0),(.184,.055,0),(.232,.014,0),(.232,-.011,0),(.175,-.044,0),(.074,-.054,0)],.0023,rice,n=4)
            cyl((0,.082,0),.056,.017,iv,'Glaze',n=32)
            cyl((0,.093,0),.043,.009,jade,'Glaze',n=32)
            torus((0,.098,0),.035,.0019,gold,n=28,h=5)
            for k in range(3):
                with at(y=120*k):orb((.014,.099,0),(.024,.003,.01),iv,'Glaze',10,4)
        with pivot('Fan rotor',(0,.459,-.014)),at((0,.459,-.014),x=-90):
            # Rolled edges and a curved pitched blade rather than a flat disc.
            for j in range(4):
                with at(y=j*90):
                    for k in range(10):
                        t=k/10;u=(k+1)/10
                        def point(v,side):
                            wid=.011+.046*sin(pi*v)**.61
                            return V(.023+.182*v,.005+side*.017*sin(v*pi),.064*v*v+side*wid)
                        for side in (-1,1):
                            pts=[point(t,-side),point(t,side),point(u,side),point(u,-side)]
                            mesh(pts,QUAD,'91abc4' if side==1 else '59667d','Glaze')
            cyl(O,.037,.081,teal,'Glaze',n=22)

CAN=['Ramune','Cherry','Lemon','Coffee']
FLAVOUR=['青空汽水','樱桃汽水','海岛柠檬','港口咖啡']
LIVERY=['164c90','a7334c','e29b1a','52372f']
def jacket(p,f,simple=False):
    colour=LIVERY[f]
    with at(p):
        n=18 if simple else 40
        lathe(O,[(.029,.003),(.034,.012),(.034,.129),(.029,.139)],colour,'Glaze',n)
        # Both sides of the cylinder are printed; the seam faces sideways.
        label=label_uv('s_can'+str(f),1)
        for j in range(2):
            pts=[];ts=[];uv=[]
            for k in range(n//2+1):
                t=k/(n//2)
                a=(j+t)*pi
                for h,y in ((.013,0),(.128,1)):
                    pts.append((.03425*cos(a),h,.03425*sin(a)))
                    uv.append((label[0][0]+t*(label[2][0]-label[0][0]),label[y][1]))
                ii=k*2
                if k:ts.extend([(ii-2,ii-1,ii),(ii,ii-1,ii+1)])
            mesh(pts,ts,white,'SeaGlass',uv,unit(np.array(pts)*[1,0,1]))
        for yy in [.003,.139]:
            cyl((0,yy,0),.0305,.005,'dae5e6','Glaze',n=n)
            if not simple:torus((0,yy+.002,0),.029,.0014,white,'Glaze',n=36,h=5)
        if simple:return
        disk((0,.1416,0),.0265,'a4b4b3','Glaze',36)
        torus((0,.1418,0),.0238,.00085,'cbdede','Glaze',30,5)
        cyl((0,.143,0),.0032,.002,iv,'Glaze',16)
        for j in range(9):
            a=r(0,tau)
            sz=r(.001,.003)
            orb((cos(a)*.0342,r(.015,.124),sin(a)*.0342),(sz,sz*1.29,sz),'c5eeff','Glass',7,4)
        with pivot('Tab '+CAN[f],(0,.1434,0)):
            cord([(.0067*cos(a),.1445,.0094+.009*cos(1.571-a)) for a in np.linspace(0,tau,22)],.0019,iv,'Glaze',n=6)
            arch((0,.144,-.003),(.0127,.0027,.011),.003,'d5dcd8','Glaze')
        with pivot('Opened '+CAN[f],(0,.142,-.013)):
            disk((0,.1422,-.013),.0104,nav,'Paint',24,ell=.769)
        for j in range(4):
            with pivot('Mark '+CAN[f]+' '+str(j),(0,.142,0)):
                a=.79+j*.47
                disk((.018*cos(a),.1424,.018*sin(a)),.00227,colour,'Glaze',10)

def machine(p,y):
    with at(p,y):
        arch((0,.963,0),(1.146,1.842,.797),.068,red,axis='z',n=7)
        box((0,.144,0),(1.084,.282,.646),iron)
        arch((0,1.315,-.408),(1.036,.952,.072),.042,bone,axis='z')
        box((0,1.346,-.449),(.948,.809,.031),'e1dace')
        with at((0,1.2,.415),180):
            trim(O,.849,.63,.044,2,iv,'Art',.022)
            trim((0,-.473,.008),.848,.242,.025,'post',brick,gap=.012)
            for j in range(7):box((0,-.771+j*.023,-.007),(.874,.014,.016),char)
        for j in range(3):
            h=1.017+j*.25
            box((0,h-.044,-.457),(.98,.098,.083),iv)
            box((0,h+.195,-.493),(.969,.012,.016),'fff8d6','Glow')
            for i in range(9):
                x=-.425+.106*i
                f=(i//2+j*3)%4
                jacket((x,h+.01,-.483),f,True)
                arch((x,h-.04,-.504),(.094,.048,.018),.019,nav,axis='z',n=3)
                arch((x,h-.04,-.518),(.078,.026,.013),.012,'8edff5' if j!=0 else 'ffb05e','Glow',axis='z',n=3)
                box((x,h-.041,-.527),(.043,.003,.002),iv)
                button('Select '+str(j*9+i+1).zfill(2),(x,h+.017,-.526),(.102,.211,.032),f,'selections','出罐 · '+FLAVOUR[f])
        trim((-.166,.609,-.416),.675,.333,.034,'soda',iv,gap=.012)
        box((.357,.615,-.426),(.256,.377,.067),char)
        box((.356,.703,-.474),(.213,.099,.052),'dfc8a9')
        arch((.357,.722,-.504),(.158,.016,.013),.006,ink,axis='z')
        for j in range(4):box((.302+.034*j,.679,-.504),(.022,.008,.004),'a2e88a','Glow')
        with at((.36,.597,-.476),x=-90):
            cyl(O,.041,.022,iron,'Glaze',22)
            cyl((0,.015,0),.033,.011,sand,'Glaze',22)
            box((0,.022,0),(.046,.009,.009),ink)
        box((.35,.497,-.492),(.185,.027,.077),iron)
        # Outward hood, dark return, shelf and brass drains. The approach ray
        # reaches the can before the structural collider.
        arch((-.084,.259,-.407),(.812,.314,.059),.026,ink,axis='z')
        arch((-.084,.269,-.441),(.744,.247,.014),.014,'162123',axis='z')
        arch((-.084,.126,-.514),(.814,.051,.246),.021,iron)
        box((-.084,.383,-.45),(.749,.011,.019),'ffefa5','Glow')
        for j in range(22):box((-.43+.0326*j,.152,-.536),(.012,.002,.131),nav)
        for i in [-1,1]:box((-.084+i*.398,.24,-.506),(.021,.229,.218),brick)
        solid((-.084,.125,-.515),(.811,.054,.228),'Can tray')
        solid((0,.929,0),(1.16,1.861,.914),'Ramune')
        lamp((0,1.191,-.613),1.638,1.12)
        with at((.582,1,0),-90):trim(O,.688,.692,.019,0,iv,'Art',.019)
        trim((0,1.826,-.436),.615,.119,.019,'s_vendor',iv,gap=.004)
        for j in range(4):
            x=-.338+j*.17
            name='Hold '+CAN[j]
            with batch(name),at((x,.154,-.55)):
                jacket(O,j)
                meta['pickups'].append(dict(n=name,p=w((0,.071,0)).tolist(),d=[.079,.142,.079],y=yaw(),index=j,label=FLAVOUR[j]+' · '+CAN[j]))

def telescope():
    with at((1.62,0,21.172),-18):
        lathe(O,[(.253,0),(.253,.034),(.239,.059),(.178,.066),(.151,.092),(.092,.118),(.081,.189),(.054,1.058),(.073,1.087),(.069,1.117),(0,1.118)],jade,'Glaze',32)
        for j in [.136,.923,1.059]:cyl((0,j,0),.091,.023,brass,'Glaze',n=26)
        for j in range(8):
            with at(y=45*j):
                cyl((.195,.067,0),.015,.014,iron,'Glaze',6)
                cyl((.195,.076,0),.0079,.006,iv,'Glaze',6)
        with at((0,.913,-.122),x=9):trim(O,.372,.086,.018,'s_lens',brass,gap=.005)
        with pivot('Brass optics',(0,1.34,0)):
            arch((0,1.142,0),(.407,.068,.092),.031,pine)
            for x in (-.176,.176):
                arch((x,1.232,0),(.04,.243,.093),.023,pine,'Glaze',axis='z')
                pipe((x*.911,1.34,0),(x*1.216,1.34,0),.066,brass,'Glaze',24,cap=True)
                pipe((x*1.216,1.34,0),(x*1.291,1.34,0),.046,jade,'Glaze',24,cap=True)
                pipe((x*1.291,1.34,0),(x*1.311,1.34,0),.026,gold,'Glaze',16,cap=True)
            with at((0,1.34,0)):
                arch(O,(.309,.167,.34),.056,'f0dfbf','Glaze',axis='z',n=7)
                for x in (-.075,.075):
                    with at((x,0,0),x=-90):
                        lathe(O,[(.071,-.25),(.074,-.216),(.065,-.168),(.061,.174),(.047,.208),(.043,.229),(.054,.264),(.053,.28),(.047,.286)],pine,'Glaze',28)
                        for h,rd in [(-.251,.071),(-.199,.072),(.169,.065),(.224,.045),(.271,.054)]:
                            torus((0,h,0),rd,.0034,gold,'Glaze',28,6)
                        for j in range(16):
                            with at(y=j*22.5):box((.046,.237,0),(.006,.027,.004),iron)
                        for s,rd,yy in [(-1,.071,-.248),(1,.047,.285)]:
                            cyl((0,yy,0),rd,.005,ink,n=28)
                            orb((0,yy,0),(rd*1.61,.018,rd*1.61),'387a9b','Window',22,6)
                            torus((0,yy,0),rd*.849,.0036,ink,n=28,h=5)
        with pivot('Optical screen',(0,1.906,-.091)),at((0,1.906,-.091)):
            arch(O,(1.039,.714,.036),.069,nav,'Glaze',axis='z',n=7)
            face((0,0,-.0205),X*.994,Y*.662,white,'Viewer',UV,bake=False)
            for h in [-.349,.349]:box((0,h,-.02),(.83,.004,.001),gold)
        button('Look into the bay',(0,1.308,0),(.475,.366,.635),0,'scopes','远眺 · 换景 / 关闭')
        solid((0,.685,0),(.408,1.377,.411),'Lookout')
