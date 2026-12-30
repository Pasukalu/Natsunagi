"""Two handleless celadon cups with a recessed foot and a carved reed band."""
from props import *

def garden_cups():
    for j,side in enumerate((-1,1)):
        with at((side*.299,.622,.543),y=37*side):
            lathe(O,[(0,0),(.06,0),(.091,.006),(.1,.014),(.099,.018),(.085,.013),(.059,.008),(0,.008)],
                  '8e3824' if not j else '532c28','Wood',36)
            torus((0,.017,0),.098,.0019,'d8ac6a','Glaze',n=36,h=4)
            solid((0,.004,0),(.141,.008,.141),'Tea coaster')
            name='Hold '+('Sencha','Genmai')[j]
            with batch(name),at((0,.009,0)):
                meta['pickups'].append(dict(n=name,p=w((0,.0565,0)).tolist(),d=[.113,.113,.113],y=yaw(),
                    label=['松叶煎茶 · Sencha','玄米茶 · Genmaicha'][j]))
                colour=['587a70','9a6850'][j]
                profile=[(0,.004),(.031,.004),(.033,0),(.037,0),(.037,.006),(.041,.009),
                    (.049,.013),(.055,.021),(.057,.026),(.056,.043),(.056,.082),(.057,.106),(.056,.111)]
                lathe(O,profile,colour,'Glaze',44)
                lathe(O,[(.056,.111),(.055,.113),(.051,.113),(.049,.111),(.049,.027),
                         (.047,.022),(.042,.017),(.022,.013),(0,.013)],'eee6c9','Glaze',44)
                for y,r0,col in [(.006,.037,'482c21'),(.027,.057,'e0d5b8'),(.031,.057,'d7c9aa'),(.085,.0566,'dbc792'),
                                 (.092,.0567,'dbcc9f'),(.112,.054,'c5984e')]:
                    torus((0,y,0),r0,.00128,col,'Glaze',n=40,h=4)
                for k in range(16):
                    with at(y=k*22.5):
                        for sign0 in [-1,1]:
                            p=V(0,.036,-.0566)
                            v=[p,p+V(.0027*sign0,.022,-.0003),p+V(.008*sign0,.044,0),p+V(-.001*sign0,.026,0)]
                            mesh(v,QUAD if sign0<0 else [(2,1,0),(3,2,0)],'d6cfaa','Glaze',n=-Z)
                lathe(O,[(.04925*i/12,.082) for i in range(12,-1,-1)],'7e9c36' if not j else 'b57c2c','Liquid',56)
                for i in (-1,1):face((i*.009,.15,.004),X*.061,Y*.136,'fffaf5','Vapour',UV)
                disk((0,.0036,0),.018,'335645','Glaze',22,flip=True)

