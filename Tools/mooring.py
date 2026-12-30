"""Two captive mooring lines. The lead passes over a roller at the sea wall.
The steel deck fittings and the first section of rope move with the hull.
"""
from props import *
origin=V(-6.72,-1.156,-25.139)
deck=rot(-5)
steel='455568'; metal='71868a'; line='aa8255'
RAD=.0205
# keep the wire on the shore side of the boat's rails.
lines=[('stern',(-3.903,.848,1.012),-.143,-9.671,.045),
       ('bow',(4.269,1.494,.156),-.174,-3.467,.037)]
def layout(spec):
    name,attachment,base,bollard,drop=spec
    centre=origin+deck@attachment
    post=V(bollard,.146,-22.055)
    # Common outer tangent to the boat stud and the waist of the big bitt.
    offset=post-centre;offset[1]=0
    length=np.linalg.norm(offset)
    yaw0=atan2(offset[0],offset[2])-np.arcsin((.123-.055)/length)
    side=rot(degrees(yaw0))@X
    forward=rot(degrees(yaw0))@Z
    a=centre+side*.055
    b=post+side*.123
    guide=a+forward*((-22.739-a[2])/forward[2])
    guide[1]=.251
    start=guide-forward*.05
    start[1]-=.004
    end=guide+forward*.05
    end[1]-=.0015
    span=[sag(a,start,drop,t) for t in np.linspace(0.,1.,34)]
    tail=[sag(end,b,.009,t) for t in np.linspace(0.,1.,20)]
    # Tangent approach to a rounded steel roller. No exposed pipe caps or free ends.
    r=guide-Y*.077
    bridge=[r+forward*u+Y*(.077-.004*(u/.05)**2 if u<0 else .077-.0015*(u/.05)**2) for u in np.linspace(-.05,.05,9)]
    # An eye around each pin, turned back and parcelled against the standing part.
    def loop(c,rad,sign):
        return [c+side*(rad*cos(t))+forward*(rad*sign*sin(t)) for t in np.linspace(0,pi,24)]
    first=loop(centre,.055,-1)
    last=loop(post,.123,1)
    def back(c,rad,points,run):
        out=[]
        for t in np.linspace(0,1,13)[1:]:
            at=t*run*(len(points)-1)
            j=int(at)
            q=points[j]+(points[j+1]-points[j])*(at-j)
            out.append(q-side*(.041+(2*rad-.041)*(1-t*t*(3-2*t))))
        return out
    l=back(centre,.055,span,.174)
    k=back(post,.123,tail[::-1],.533)
    points=l[::-1]+first[::-1]+span[1:-1]+bridge+tail[1:-1]+last+k
    return centre,post,guide,degrees(yaw0),points,span,tail,l,k
def build_lines():
    for spec in lines:
        name,attach,bottom,_,_=spec
        centre,post,guide,heading,points,span,tail,l,k=layout(spec)
        with at(centre,y=heading):
            arch((0,bottom+.003,0),(.202,.025,.159),.026,steel,'Trawler',n=4)
            cyl((0,(bottom+.051)*.5,0),.034,.051-bottom,metal,'Trawler',n=22)
            lathe(O,[(.034,.026),(.056,.037),(.064,.045),(.064,.057),(.058,.065),(0,.067)],steel,'Trawler',24)
            torus((0,.046,0),.062,.0033,brass,'Trawler',24,6)
            for sx in (-.069,.069):
                for sz in (-.051,.051):cyl((sx,bottom+.018,sz),.009,.009,metal,'Trawler',n=6)
        # Bolted cheek plates and an arced roller on the capping stone.
        with at(guide,heading):
            arch((0,-.215,.043),(.260,.032,.184),.021,steel,n=5)
            for x in (-.079,.079):
                arch((x,-.100,.021),(.032,.224,.115),.012,metal,n=4)
                # The bearing protrudes 11 mm beyond the plate, on both sides.
                # A stepped spindle has no coincident end disks.
                with at((x,-.077,0),z=-90 if x>0 else 90):
                    lathe(O,[(.049,.011),(.055,.018),(.055,.022),(.051,.027),(.035,.027),(.032,.03),(.026,.03),(.026,.032),(0,.032)],metal,sides=36)
                    cyl((0,.036,0),.022,.012,brass,'Glaze',n=6)
                    torus((0,.028,0),.043,.0019,'34444a',n=34,h=5)
                    cyl((0,.043,0),.012,.004,'c69359','Glaze',n=18)
                for z in (-.023,.112):cyl((x*1.36,-.194,z),.012,.013,metal,n=6)
            with at((0,-.077,0),z=90):
                lathe(O,[(.062,-.068),(.062,-.044),(.058,-.031),(.055,-.019),(.055,.019),(.058,.031),(.062,.044),(.062,.068)],'a37443','Glaze',28)
            for side in (-1,1):
                pipe((side*.079,-.055,0),(side*.079,.042,.002),.013,steel,n=10,cap=True)
            pipe((-.091,.042,.002),(.091,.042,.002),.012,steel,n=12,cap=True)
        laid_line(points,RAD,line,'Trawler',n=14)
        # Splice whipping. The helix terminates under its own small collars.
        for end,sign in [(l,1),(k,-1)]:
            with at(end[-1]+(rot(heading)@X)*.0205,y=heading):
                incline=degrees(atan2(end[-1][1]-end[-3][1],np.linalg.norm((end[-1]-end[-3])[[0,2]])))
                with at(x=-incline*sign):
                    for z in np.linspace(-.045,.001,7):
                        cord([(.0418*cos(t),.0218*sin(t),z*sign) for t in np.linspace(0,tau,21)],.0043,'e3c490','Trawler',6)

def fender(x):
    # Anchors and lashings sit entirely on the sea face below the stone coping.
    for sign in (-1,1):
        x0=x+.222*sign
        arch((x0,-.159,-22.854),(.119,.138,.035),.016,steel,axis='z',n=4)
        for y in (-.204,-.114):
            pipe((x0,y,-22.865),(x0,y,-22.883),.011,brass,n=6,cap=True)
        with at((x0,-.159,-22.887),z=90):
            torus(O,.046,.012,metal,n=24,h=8)
        loop=[(.222,-.146,-22.90),(.222,-.128,-22.932),(.207,-.14,-22.965),(.18,-.192,-23.076),(.14,-.26,-23.14),(.115,-.323,-23.141),(.104,-.396,-23.103),(.102,-.431,-23.038),(.112,-.422,-22.966),(.135,-.397,-22.917),(.161,-.297,-22.89),(.196,-.207,-22.889),(.222,-.146,-22.90)]
        cord([(x+sign*a,y,z) for a,y,z in loop],.016,'b08a62',n=10)

if __name__=='__main__':
    for spec in lines:
        centre,post,g,heading,points,span,tail,l,k=layout(spec)
        print(spec[0],centre,post,g,heading)
    build_lines()
