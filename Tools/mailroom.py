"""The old sorting cabinet, fitted at counter height. Local faces look down -Z."""
from props import *


@contextmanager
def _details(seed):
    # Extra stationery must not change the garden, train or sky sequence.
    state=rnd.getstate()
    try:
        rnd.seed(19863+seed)
        yield
    finally:
        rnd.setstate(state)


def _slot(row,col):
    return -7.325+(col+.5)*.378,1.013+row*.258


def _parcel(width,height,depth,ties,index):
    # One continuous wrap around the sides and the top. Feed the ribbon
    # through a pair of small loops where the two bands meet on the lid.
    x,y,z=width/2,height,-depth/2
    tape=.007 if index%2 else .011
    side=.022 if index%3==1 else -.036
    front=-.023
    face((side,y*.5,z-.00065),X*tape,Y*y,ties,uv=UV)
    face((side,y+.00065,0),X*tape,Z*depth,ties,uv=UV)
    face((0,y+.0011,front),X*width,Z*tape,ties,uv=UV)
    for s in (-1,1):
        face((s*(x+.00065),y*.5,front),Z*s*tape,Y*y,ties,uv=UV)
        # Folded corners, leading from either end to the copper seal.
        a=V(s*x,y*.99,z-.00033)
        b=V(s*(x-.036),y*.66,z-.00033)
        face((a+b)/2,(b-a)*s,-Y*.0022,'926440',uv=UV)
    with at((side,y+.002,front),y=index*39):
        for s in (-1,1):
            cord([O,(s*.014,.01,-.009),(s*.023,.011,.002),(s*.015,.007,.009),
                  (s*.001,.002,0),(s*.009,.001,-.023)],.00175,ties,n=4)
    # Hand-cut tag. Short red postal mark and coloured stamp.
    with at((.055 if side<0 else -.063,.48*y,z-.001),z=3*index%9-4):
        face(O,X*.082,Y*.043,'fff0cf',uv=UV)
        face((.028,.009,-.00045),X*.012,Y*.015,indigo if index%2 else brick,uv=UV)
        for yy in (.008,.003):
            face((-.027,yy,-.00045),X*.014,Y*.002,red,uv=UV)
        face((-.027,-.003,-.00045),X*.0025,Y*.011,red,uv=UV)
        for xx in range(4):
            face((-.005+.007*xx,-.01,-.00045),X*.0045,Y*.005,'ce986d',uv=UV)


def _bundle(width,height,depth,index):
    # Deckled letter edges and a vertical paper band, not another parcel
    # placed through the first one. The corners never overhang the shelf.
    z=-depth*.5
    for j in range(1,6):
        y=height*j/6
        face((0,y,z-.0004),X*(width-.008),Y*.0017,'b79876',uv=UV)
        for s in (-1,1):
            face(((width*.5+.0004)*s,y,0),Z*s*(depth-.006),Y*.00165,'be9c80',uv=UV)
    tape=('933e28','daa458','364774')[index%3]
    box((.031,height*.5+.00075,0),(.028,height+.0015,depth+.003),tape,skip='d')
    with at((0,height+.003,0),y=5-index%11,x=90):
        sign(O,width*.9,depth*.88,'airmail')
    if index%2:
        with at((0,height*.57,z-.002)):
            sign(O,min(.198,width-.01),height*.76,'ticket')


def _packets(index):
    # Start every object at the upper surface of its own shelf.
    stacked=index%5==0
    bundle=index%3==1
    width=.228+.009*(index%6)
    depth=.175+.009*(index%4)
    height=(.067 if bundle else .079)+.011*(index%5)
    colour=(rice if bundle else ('cf9854','e6b375','c89466','e3c495')[index%4])
    box((0,height*.5,0),(width,height,depth),shade(colour,.09))
    with _details(index):
        if stacked:
            for j in range(2):
                face((0,height*(.29+j*.42),-.5*depth-.00065),X*width,Y*.0043,'b88759',uv=UV)
            with at((.005,height,0),y=-4):
                box((0,.036,0),(width-.039,.072,depth-.023),iv,skip='d')
                _parcel(width-.039,.072,depth-.023,brick,index)
        elif bundle:
            _bundle(width,height,depth,index)
        else:
            _parcel(width,height,depth,(brick,indigo,'923722','8e5e30')[index%4],index)


def _postcard(index):
    # The card leans against the rear panel and lands on the shelf even
    # when turned slightly. Its small stack underneath has a folded flap.
    pitch=15+index%12
    turn=r(-6,6)
    width,height,depth=.232,.154,.014
    extent=np.abs(rot(180+turn,pitch))@(V(width,height,depth)*.5)
    with at((0,extent[1],.110-extent[2]),turn,pitch):
        box(O,(width,height,depth),iv)
        sign((0,0,-.5*depth-.0007),width-.006,height-.003,'airmail')
    if index%2==0:
        with _details(index),at((-.039,0,-.064),y=-6):
            box((0,.011,0),(.181,.022,.079),sand,skip='d')
            with at((0,.0226,0),x=90):
                sign(O,.168,.05,'ticket')


def _files(index):
    # A few tied folders and a sliver of their corner tabs.
    with _details(index):
        left=-.134
        for j in range(3+index%3):
            width=.034+.009*((index+j)%3)
            h=.169+.013*((index+3*j)%5)
            col=('9d4e38','404d6a','d0a271','c1ab83','735131')[(j+index)%5]
            with at((left+width*.5,0,.005+j%2*.009)):
                box((0,h*.5,0),(width,h,.18),col,skip='d')
                box((0,h*.59,-.091),(.023,.063,.0021),iv,skip='b')
                box((0,h*.85,-.091),(.021,.009,.003),gold,skip='b')
                face((0,h+.0004,0),X*(width-.007),Z*.166,'f1dcb8',uv=UV)
            left+=width+.003


def sorting_case():
    board((-6.018,1.638,-.963),(2.751,1.374,.126),bark)
    for j in range(8):
        board((-7.325+j*.378,1.634,-.817),(.031,1.366,.263),plank)
    for j in range(6):
        y=1.013+j*.258
        board((-6.001,y,-.829),(2.737,.029,.309),ash)
        if j==5:continue
        for k in range(7):
            x,_=_slot(j,k)
            index=7*j+k+1
            box((x,y,-.669),(.086,.025,.015),gold)
            with at((x,y+.0145,-.79),180):
                if r(0,1)<.57:
                    _packets(index)
                elif k%3==0:
                    _postcard(index)
                elif (index*3+j)%4!=0:
                    _files(index)
    with _details(0):
        board((-6.001,.976,-.788),(2.665,.048,.199),nut)
        board((-6.001,2.331,-.777),(2.669,.029,.231),oak)
        for x in (-7.325,-4.679):
            board((x,1.634,-.682),(.035,1.366,.012),nut)
        _rests()


def _coaster(p,h,c):
    # The glasses have a 3 mm foot below their visual origin. Turn a
    # shallow recess into each tray so the foot rests inside its raised rim.
    with at(p):
        lathe(O,[(0,0),(.066,0),(.079,h-.004),(.079,h+.002),(.076,h+.005),
                 (.062,h+.005),(.057,h-.00035),(0,h-.00035)],c,'Glaze',28)
        cyl((0,h+.001,0),.0794,.0025,gold,'Glaze',28,False)
        disk((0,h,0),.0557,'d8ad7c','Wood',26)


def _rests():
    # The two pickups, fan switches and the cat all keep their original
    # transforms. Add the supports beneath them, leaving the approach clear.
    _coaster((-4.973,.951,-.341),.021,'78351e')
    _coaster((-2.99,.825,-5.321),.016,indigo)
    with at((-7.005,.951,-.393),146):
        for x in (-.117,.117):
            for z in (-.091,.091):
                cyl((x,.0035,z),.022,.007,'4a362d',n=10,cap=False)
    with at((-4.543,.951,-.393),164):
        arch((0,.013,-.056),(.441,.026,.142),.018,nut,'Wood',n=3)
        for x in (-.139,.139):
            beam((x,.013,.011),(x,.19,.006),.023,oak)
        box((0,.02,-.128),(.387,.003,.002),gold,skip='b')
    with at((-6.172,.951,-.419),5):
        arch((0,.004,0),(.286,.008,.213),.023,indigo,'Linen',n=3)
        for side in (-1,1):
            face((side*.132,.0086,0),X*.0038,Z*.176,'e2bc86',uv=UV)
        arch((0,.0454,0),(.193,.0032,.121),.004,rice,n=2)
    with at((-5.558,.951,-.439)):
        arch((0,.00525,0),(.825,.0105,.488),.046,'a84931','Linen')
        for sign0 in (-1,1):
            face((0,.01175,.228*sign0),X*.76,Z*.0031,'edc79c','Linen',UV,False)
            face((.397*sign0,.01175,0),X*.0031,Z*.412,'edc79c','Linen',UV,False)
            for k in range(32):
                face(((k-15.5)*.0234,.0118,.219*sign0),X*.012,Z*.0023,
                     'dfaa71','Linen',UV,False)
        # Embroidered cat's paw in one corner of the mat.
        with at((-.355,.01155,.157),18):
            disk(O,.014,'f7deb2','Linen',11,ell=.69)
            for j in (-1,0,1):
                disk((.011*j,0,.015-.006*abs(j)),.0043,'f7deb2','Linen',8,ell=1.27)
    for x,z,y,h,rim in [(-6.561,-.481,.951,.009,.089),(-3.444,-5.371,.825,.007,.143),
                        (-3.353,-2.072,2.0485,.0155,.076)]:
        with at((x,y,z)):
            lathe(O,[(0,0),(rim*.78,0),(rim,h+.001),(rim,h+.005),(rim-.005,h+.006),
                     (rim*.82,h),(0,h)],'e4b675','Glaze',24)
    for x in [-6.852,-6.238,-5.192]:
        # The trailing ivy grows over the edge from the actual flowerpot.
        cyl((x,2.4025,-.687),.058,.003,nut,n=14,cap=False)
        cord([(x,2.535,-.687),(x-.018,2.58,-.612),(x,2.554,-.53),
              (x,2.493,-.489)],.0046,'586937',n=5)
    cam('136 Sorting office',(-5.864,1.51,.237),(-6.193,1.39,-.754),42)
    cam('137 Letter tray',(-6.235,1.278,.061),(-6.46,1.133,-.474),51)


# Single-stroke numerals stamped on the tiny brass card holders. Each glyph
# is a filled ribbon with joined sections. No extra texture or material.
_DIGIT=(
    ((0,1),(.48,.86),(.62,.43),(.62,-.42),(.44,-.86),(0,-1),(-.44,-.86),(-.62,-.42),(-.62,.43),(-.48,.86),(0,1)),
    ((-.44,.58),(.13,1),(.13,-1)),
    ((-.57,.49),(-.43,.85),(-.04,1),(.44,.88),(.56,.46),(.45,.15),(-.59,-.97),(.62,-.97)),
    ((-.57,.77),(0,1),(.44,.85),(.53,.44),(.41,.16),(0,0),(.45,-.11),(.57,-.5),(.43,-.84),(0,-1),(-.58,-.8)),
    ((.32,-1),(.32,1),(-.62,-.39),(.66,-.39)),
    ((.58,.96),(-.49,.96),(-.55,.09),(.03,.24),(.46,.07),(.56,-.43),(.34,-.87),(-.11,-1),(-.55,-.77)),
    ((.5,.92),(-.04,.97),(-.43,.59),(-.6,.02),(-.51,-.72),(-.14,-1),(.33,-.92),(.56,-.52),(.5,-.12),(.1,.13),(-.54,-.09)),
    ((-.61,.96),(.58,.96),(-.27,-1)),
    ((0,0),(-.47,.25),(-.53,.65),(-.33,.94),(.13,1),(.49,.81),(.54,.43),(.31,.14),(-.41,-.14),(-.58,-.51),(-.46,-.83),(0,-1),(.42,-.84),(.57,-.53),(.45,-.23),(0,0)),
    ((-.48,-.92),(.06,-.98),(.45,-.64),(.59,-.03),(.51,.66),(.13,.99),(-.32,.91),(-.56,.56),(-.51,.13),(-.08,-.13),(.56,.08))
)


def _number(index):
    for j,digit in enumerate(f'{index:02d}'):
        p=np.asarray(_DIGIT[int(digit)])
        t=unit(np.diff(p,axis=0))
        m=unit(np.vstack((t[:1],t))+np.vstack((t,t[-1:])))
        if digit in '08':
            m[0]=m[-1]=norm(t[0]+t[-1])
        s=np.column_stack((-m[:,1],m[:,0]))*.128
        xy=np.stack((p-s,p+s),1).reshape(-1,2)*.00635
        pts=np.column_stack((xy[:,0]+(j-.5)*.0117,xy[:,1],np.zeros(len(xy))))
        faces=[]
        for a in range(0,len(pts)-2,2):
            faces.extend(((a,a+1,a+2),(a+2,a+1,a+3)))
        mesh(pts,faces,'503526',n=-Z)


def cell_numbers():
    for j in range(5):
        for i in range(7):
            x,y=_slot(j,i)
            angle=r(-3,3)
            with at((x,y,-.6615),180,0,angle*.53):
                if (i+j)%3:
                    box((0,0,-.0007),(.057,.019,.0015),'f4ddb5')
                    if (i+2*j)%4!=1 and (i+j)%2==0:
                        for s in (-1,1):
                            box((s*.028,0,-.0012),(.004,.021,.002),brass)
                else:
                    face((0,0,-.00085),X*.057,Y*.019,'dcb276',uv=UV)
                for s in (-1,1):
                    with at((s*.035,0,-.0006),x=-90):
                        disk(O,.0028,nut,sides=7)
                with at((0,0,-.0019)):
                    _number(7*j+i+1)
