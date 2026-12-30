from coast import *
from details import polish
from garden import scenery
from minato import minato
from roji import shione
from headlands import ridge,scenery_strip,coastal_panorama
from festival import matsuri
from bake import write
from walk import route
from landing import south
from bay import traffic
from shallows import pools
from machikado import machikado
from engawa import engawa
from lightstation import beacon, seawall
def horizon():
    with batch('10 Horizon'):
        # Curved optical horizon is painted in the water shader, actual water is a flat mesh.
        face((0,-1.177,0),X*1390,Z*1390,white,'Sea',UV)
        seawall()
        # Broken chain of hilly islands. Leave open water in the solar corridor.
        for a,w0,h,dist in [(84,74,11,213),(141,103,32,201),(183,128,45,225),(221,111,28,258),(264,83,16,226),(302,53,12,260),(340,44,7,243),(6,39,6,233)]:
            with at(y=a):ridge((0,-.8,dist),w0,h*.917,w0*.443,a)
        for a,w0,h,dist in [(76,24,8,104),(121,42,11,107),(161,39,18,111),(204,58,14,109),(253,48,15,112),(287,17,6,128),(-48,36,7,132)]:
            with at(y=a):ridge((0,-1.02,dist),w0,h,w0*.393,a)
        # Detailed shoreline paintings beyond the moving foreground, separated by headlands.
        for angle,dist,w0,hh,flip in [(89,72,55,17,False),(144,87,78,20,True),(192,105,64,18,False),(249,71,76,24,False),(302,101,53,14,True)]:
            with at(y=angle):
                coastal_panorama(angle,dist,w0,hh,flip)
        for a in [119,164,210,278]:
            with at(y=a):ridge((0,-.71,95),21,5.34,16.139,a)
        beacon()
        traffic()
        # Hand-placed low-key motes. Geometry is expanded stereo-correctly by the shader.
        for i in range(178):
            x,y,z=r(-8.68,7),r(.214,3.179),r(-5.56,15.79)
            if -6.8<x<-4 and z<-1.09:continue
            s=r(.024,.104)
            face((x,y,z),X*s,Y*s,'ffed9d','Stars',UV)
def views():
    meta['spawn']=dict(p=[4.929,.115,-5.424],y=-18.5)
    cam('01 Shoreline',(5.268,1.555,-5.731),(3.039,1.62,.892),66)
    cam('02 Post office',(5.511,1.482,6.009),(-1.027,1.698,2.331),60)
    cam('03 Low tide',(-.313,1.274,3.687),(4.451,1.476,10.291),68)
    cam('04 Tea',(.117,1.299,-1.863),(-3.191,1.24,.494),66)
    cam('05 Letters',(-4.481,1.347,.63),(-5.864,1.109,-.4),48)
    cam('06 Futon',(-4.398,1.423,-2.342),(-5.928,.796,-4.168),68)
    cam('07 Crossing',(4.231,1.503,6.203),(8,1.713,1.243),62)
    cam('08 Pier',(4.24,1.392,15.329),(5.091,1.842,21.232),65)
    cam('09 Starlight',(4.16,1.476,15.422),(5.841,2.041,21.232),66,True)
    cam('10 Bedtime',(-4.363,1.26,-2.435),(-5.964,.914,-4.236),68,True)
    cam('11 Interior',(1.623,1.516,1.612),(-1.973,1.227,-3.644),67)
    cam('12 Last post',(5.633,1.309,6.213),(-.041,1.554,2.902),57,True)
    cam('13 Jetty',(3.718,1.632,17.37),(-2.263,1.354,1.669),50)
    cam('14 Souvenirs',(-3.911,1.028,-.647),(-2.641,.706,.164),49)
    cam('15 Local settings',(-1.266,1.484,-4.322),(-1.477,1.391,-5.539),62)
    cam('16 Stamps',(-5.967,1.27,.764),(-5.597,1.216,-.51),55)
    cam('17 Hoshigahama',(2.217,1.462,19.264),(-2.365,2.599,37.29),67)
    cam('18 Lantern Walk',(4.269,1.331,6.461),(3.943,2.054,14.832),67,True)
    cam('19 Slow summer',(5.961,1.417,3.936),(1.124,1.721,2.111),66)
    cam('20 Midnight tea',(.095,1.24,-1.899),(-3.562,1.055,.516),69,True)
    cam('21 Storm glass',(-1.82,1.301,-.276),(-4.331,1.46,1.344),63)
    cam('22 First light',(4.552,1.439,-3.665),(2.796,1.596,1.523),73)
    cam('23 Postmark',(3.606,1.414,4.957),(1.952,1.545,3.327),67)
    cam('24 Daybreak',(2.571,1.548,5.774),(3.874,2.0,12.157),65)
    cam('25 Blue porcelain',(-2.964,.913,-.182),(-3.056,.744,.083),44)
    cam('26 Cloud tea',(-1.997,.914,-.152),(-2.198,.746,.081),47)
    cam('27 July notebook',(-2.569,1.071,-.541),(-2.615,.687,-.296),48)
    cam('28 Island library',(-2.295,1.44,-1.887),(-3.209,1.387,-1.745),50)
    cam('29 Seaside line',(5.715,2.161,-2.407),(3.116,2.449,-2.481),48)
    cam('30 Timetable',(4.105,1.546,-4.842),(2.866,1.414,-4.588),52)
    cam('31 Sundown',(4.24,1.392,15.329),(5.091,1.842,21.232),65,dusk=True)
    cam('32 Dusk tea',(-2.311,1.119,-.974),(-2.684,.723,.13),60,dusk=True)
    cam('33 Second letter',(-2.569,1.071,-.541),(-2.615,.687,-.296),48,spread=1)
    cam('34 Third letter',(-2.569,1.071,-.541),(-2.615,.687,-.296),48,spread=2)
    cam('35 Last letter',(-2.569,1.071,-.541),(-2.615,.687,-.296),48,spread=3)
    cam('36 All aboard',(5.752,1.473,.57),(8.927,1.414,1.802),66)
    cam('37 In the train',(9.093,1.529,1.75),(9.032,1.44,-3.729),68)
    cam('38 Window seat',(8.63,1.194,-2.637),(10.165,1.385,-1.157),69)
    cam('39 Driver view',(9.205,1.556,.612),(8.901,1.582,3.475),66)
    cam('40 Evening train',(9.011,1.318,-7.667),(9.07,1.413,.583),70,dusk=True)
    path('Board the train',(4.824,1.519),(7.242,1.549),(9.03,1.544),(9.045,2.514))
    path('Coach aisle',(9.037,1.549),(9.037,-7.974))
    path('Spawn to pier',(4.929,-5.424),(4.747,-2.374),(4.395,2.791),(3.964,6.376),(3.94,11.635),(3.94,18.671),(3.995,19.687))
    path('Post and tea',(4.747,-2.374),(.655,-2.425),(.811,.461),(.94,3.839),(1.11,4.632),(-4.966,4.622))
    path('Quiet room',(.655,-2.425),(-.74,-3.405),(-3.483,-3.514),(-4.449,-3.482),(-4.449,-2.147),(-5.527,-2.10))
    path('Mirror',(.655,-2.425),(.84,-4.252),(-1.54,-4.414))
    path('Tea aisle',(.811,.461),(-.677,.358),(-.771,-1.721),(-2.633,-1.681))
if __name__=='__main__':
    build_house()
    mainland()
    horizon()
    polish()
    views()
    scenery()
    minato()
    shione()
    scenery_strip()
    route()
    south()
    pools()
    machikado()
    engawa()
    matsuri()
    from lookout import lookout
    lookout()
    import shoreline,workshops
    shoreline.setup()
    workshops.finish()
    # Uniform model transforms affect the positions, not the unit normal length.
    for components in groups.values():
        for obj in components:
            if obj.n.ndim==2:
                obj.n=unit(obj.n)
            else:
                obj.n=norm(obj.n)
    cam('100 The lower jetty',(5.04,1.495,20.794),(11.636,-.451,20.517),66)
    cam('101 Afloat',(11.909,.019,21.441),(13.51,-.686,23.414),71)
    cam('102 Rock beach',(5.536,.726,-26.498),(1.475,-.73,-29.964),63)
    cam('103 Tidal light',(6.386,.048,-29.281),(.433,-1.012,-28.821),73,dusk=True)
    cam('104 Shoal',(13.584,-.332,19.488),(14.087,-1.429,18.318),63)
    cam('105 Harbour steps',(5.521,1.52,-20.921),(5.367,-.565,-27.419),68)
    meta["camera"].sort(key=lambda s:int(s["n"].split(' ',1)[0]))
    write()

