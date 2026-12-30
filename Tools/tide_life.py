"""Tide pools. Packed animation channels share one stereo draw for both coves."""
from studio import *
BED=-1.677
MAT='Shoal'
def begin():
    return len(groups['31 Tide pools',MAT])
def tag(i,p,phase,kind,data=(-1.,-1.)):
    for m in groups['31 Tide pools',MAT][i:]:
        m.shade=w(p)
        m.uv=np.array([phase,kind])
        m.surface=np.array(data)

def fish(p,size,phase,kind,school):
    # +X is the nose. Smooth body rings with separate operculum, iris and fins.
    idx=begin()
    palette=[('164968','32bbcc','ffe077'),('304b78','87c4dc','b4e0ea'),
             ('bc363a','fa7946','f5b448'),('1c3d58','ffbd3b','223855'),
             ('3a397f','6493f7','5bd6ed'),('467f73','86ca9c','d8ed99')]
    back,side,fin=palette[kind]
    h0=[1,.66,1.11,1.39,1.17,.82][kind]
    with at(p,-yaw()):
        pts=[];ns=[];cs=[];tri=[]
        ribs=[(-.108,.005,.004),(-.095,.009,.006),(-.081,.012,.008),(-.063,.019,.013),
              (-.036,.028,.019),(-.006,.037,.025),(.021,.04,.028),(.044,.038,.027),(.062,.033,.025),
              (.078,.026,.020),(.092,.017,.013),(.104,.009,.007),(.111,.002,.002)]
        for i,(x,h,d) in enumerate(ribs):
            for j in range(16):
                a=j*tau/16
                b=cos(a);z=sin(a)
                pts.append(size*V(x,b*h*h0+.003*sin((x+.043)*22),z*d))
                ns.append(norm(V((x-.018)*6.4,b,z*1.16)))
                c=rgb(side)*(1.-max(0,b))+rgb(back)*max(0,b)
                white=min(1,max(0,(-b-.12)*1.51))
                cs.append((c*(1-white)+rgb('fff4d1')*white)*(.84+.16*sin(pi*i/12)))
                if i:
                    k=i*16+j;l=i*16+(j+1)%16
                    tri.extend(((k-16,l-16,k),(k,l-16,l)))
        for j in range(1,15):tri.extend(((0,j+1,j),(192,192+j,193+j)))
        mesh(pts,tri,np.array(cs),MAT,n=ns)
        def fan(base,tips,normal,tint):
            pts=[size*V(*base)];tri=[];col=[rgb(tint)*.65];ns=[normal]
            for j,t in enumerate(tips):
                mid=(V(*base)*.45+V(*t)*.55)+normal*(.0024 if j%2 else .0007)
                pts.extend((size*mid,size*V(*t)))
                ns.extend((normal,normal))
                col.extend((rgb(tint)*(.84+.28*(j%2)),rgb(tint)*.59+rgb('fff4cd')*.41))
                if j:
                    k=j*2+1;tri.extend(((0,k-2,k),(k-2,k-1,k),(k,k-1,k+1)))
            mesh(pts,tri,np.array(col),MAT,n=ns)
        fan((-.093,.001,0),[(-.159+.032*(1-abs(t))**.63,.047*t,.004*t*t) for t in np.linspace(-1,1,13)],Z,fin)
        fan((.026,.024*h0,0),[(.046-.125*t,(.035+.022*sin(pi*t)-.021*t)*h0,0) for t in np.linspace(0,1,12)],Z,back)
        fan((.008,-.023*h0,0),[(-.018,-.036*h0,0),(-.058,-.039*h0,0),(-.066,-.019*h0,0)],Z,fin)
        for k in (-1,1):
            fan((.039,.001,k*.023),[(.014-.036*t,-.024+.026*t,k*(.046+.011*sin(pi*t))) for t in np.linspace(0,1,7)],k*Z,fin)
            for dx,dy,dep,r0,col in [(0,0,.019,.0175,'f1c770'),(.001,0,.0213,.0136,'122337'),(.003,.003,.024,.0045,'ffffff')]:
                orb(size*V(.077+dx,.009*h0+dy,dep*k),size*V(r0,r0,r0*.51),col,MAT,10,5)
            for q in range(5):
                t=(q-2)*.47
                a=V(.044-.006*cos(t),.026*h0*sin(t),k*.029*cos(t))
                b=V(.044-.006*cos(t+.47),.026*h0*sin(t+.47),k*.029*cos(t+.47))
                pipe(size*a,size*b,size*.00125,'fff1cf',MAT,4)
        orb(size*V(.106,-.003,0),size*V(.012,.007,.017),'edb178',MAT,7,4)
    tag(idx,p,phase,kind,(size,school))
    # Projected ellipse follows the same analytic path as its owner.
    idx=begin()
    with at(p,-yaw()):
        mesh([size*V(x,0,z) for x,z in ((-.17,-.073),(-.17,.073),(.145,.073),(.145,-.073))],
             QUAD,'23464d',MAT,n=Y)
    tag(idx,p,phase,kind+10,(size,school))

def schools(name):
    east=name=='Jetty'
    # Rest centres in cove-local space, outside the ramp and station envelopes.
    lanes=([(2.12,7.18,0,7),(-.39,5.92,1,6),(4.39,8.67,4,5),(-.56,8.89,2,4),(4.32,5.85,5,4)]
           if east else [(2.21,7.57,2,7),(.93,5.99,3,5),(5.21,8.6,4,6),(.56,8.91,0,5),(3.01,5.58,1,4)])
    for index,(x,z,k,count) in enumerate(lanes):
        for j in range(count):
            angle=tau*j/count+.091*sin(7.8*j)+index*1.74
            y=-1.414+.048*cos(angle*2.5+index)
            fish(V(x,y,z),(.84 if k==1 else 1.06)+.162*cos(3.71*j+index),angle,k,index)

def grass(p,scale,phase):
    idx=begin()
    with at(p):
        for i in range(11):
            a=i*2.4+phase
            d=V(cos(a),0,sin(a));right=cross(Y,d)
            height=scale*(.61+.33*cos(i*2.68+phase))
            spread=scale*(.32+.22*sin(i*.76+phase))
            verts=[];faces=[];tones=[];normals=[]
            for j in range(7):
                t=j/6
                width=scale*.051*(.59+.38*sin(3.83*t))*(1-t**5)+.00025
                bend=d*spread*(.087+t**1.6)+right*height*.064*sin(5.4*t)
                base=bend+Y*(height*t-.012)
                n=norm(d*-1+Y*.69*t)
                for k in range(4):
                    verts.append(base+[right*width,n*width*.47,-right*width,-n*width*.34][k])
                    normals.append([right,n,-right,-n][k])
                    tones.append((rgb('174943')*(1-t)+rgb('b2d95c' if i%3==1 else '57bf83')*t)*(.79+.21*(k==1)))
                    if j:
                        u=j*4+k;v=j*4+(k+1)%4
                        faces.extend(((u-4,v-4,v),(u-4,v,u)))
            mesh(verts,faces,np.array(tones),MAT,n=normals)
    tag(idx,p,phase,-2)

def anemone(p,r0,ph,tone):
    idx=begin()
    with at(p):
        orb(O,(r0*1.41,r0*.78,r0*1.41),'873f47',MAT,12,6)
        for j in range(23):
            a=j*2.4;d=V(cos(a),0,sin(a));b=.2+.49*j/22
            q=r0*(b*d+Y*.11);mid=q+r0*(.13*d+.43*Y)
            tip=mid+r0*(d*(.21+.09*cos(j))+.12*cross(d,Y)+Y*(.31+.21*sin(j*4)))
            pipe(q,mid,r0*.102,tone,MAT,5,rt=r0*.079)
            pipe(mid,tip,r0*.079,tone,MAT,5,rt=r0*.046)
            orb(tip,(r0*.173,)*3,'ffe698' if j%3 else 'ffdfce',MAT,6,4)
    tag(idx,p,ph,-3)

def crab(p,ph):
    idx=begin()
    with at(p,ph*36):
        orb((0,.028,0),(.112,.057,.082),'c04d24',MAT,14,7,.82)
        for k in (-1,1):
            for i in range(4):
                a=V(k*.037,.03,i*.016-.035);b=a+V(k*.037,.012,.014*(i-2));c=b+V(k*.027,-.048,.012*(i-1.4))
                pipe(a,b,.008,'d86d34',MAT,6);pipe(b,c,.007,'faad4c',MAT,5,rt=.002)
            pipe((k*.037,.024,.024),(k*.069,.042,.062),.011,'d15124',MAT,7)
            orb((k*.066,.047,.068),(.037,.031,.042),'ef6d34',MAT,9,5)
            for u in (-1,1):pipe((k*.064+.009*u,.047,.078),(k*.064+.007*u,.058,.099),.006,'ffe2ab',MAT,6,rt=.002)
            orb((k*.027,.05,.024),(.012,.016,.013),'172537',MAT,8,5)
            orb((k*.019,.049,-.008),(.013,.008,.012),'ffbe74',MAT,6,4)
    tag(idx,p,ph,-4)

def nursery(name):
    # Pocket reefs flank the two swim lanes. The central sand path stays open.
    east=name=='Jetty'
    beds=([(-3.27,5.05,.64),(-1.83,9.67,.74),(.86,9.8,.56),(3.58,9.67,.71),
           (5.31,7.18,.72),(3.18,4.95,.51),(-1.43,7.14,.45),(1.19,6.07,.39),(2.85,8.17,.41)]
          if east else [(-.44,5.87,.52),(-.21,7.73,.61),(1.79,9.78,.75),(3.86,9.77,.68),
           (6.58,8.56,.64),(6.66,6.93,.42),(2.01,5.04,.59),(3.61,7.07,.53),(1.31,7.63,.39)])
    rng=random.Random(617 if east else 986)
    for i,(x,z,s) in enumerate(beds):
        with at((x,BED,z),i*127):
            idx=begin()
            for j in range(18):
                a=j*2.4;u=s*sqrt((j+.1)/18)
                q=V(u*cos(a),-.012,u*.73*sin(a))
                r0=s*(.41 if j<4 else rng.uniform(.08,.28))
                h=r0*rng.uniform(.48,.87)
                rock=orb(q,(r0*1.72,h*1.43,r0*1.31),rng.choice(['546863','668073','877563','ae9d7d','576e71']),MAT,12,7,.76)
                rock.p+=.087*r0*np.sin(rock.p@np.array([[11,7,8],[13,15,12],[5,23,4]])+j)
                rock.c=rgb('544f47')*.23+rock.c*(.58+.32*rock.n[:,1:2])
                if j<5:
                    for k in range(4):
                        b=k*1.57
                        orb(q+V(.34*r0*cos(b),h*.564,.289*r0*sin(b)),(r0*.548,h*.38,r0*.45),rng.choice(['537635','859947','597f55','40735b']),MAT,8,4)
            for j in range(9):
                a=j*.47+i;d=V(cos(a),0,sin(a))
                q=d*s*(.71+.19*sin(j*3.1))
                with at(q,j*33,z=21):
                    orb((0,.018,0),(.053,.046,.097),'334458',MAT,8,5)
                    orb((0,.029,0),(.042,.033,.084),'84969b',MAT,8,5)
            tag(idx,O,i,-1)
            # Small attached scallops and fingerlike branching sea fans between boulders.
            for j in range(2 if east else 3):
                a=i+j*2.402
                with at((s*.788*cos(a),-.009,s*.68*sin(a)),a*51):
                    fan(.124+.082*(i<6),i+j,east)
            for j in range(9 if east else 6):
                a=j*2.4+.3
                grass(V(s*.86*cos(a),0,s*.67*sin(a)),rng.uniform(.182,.346) if i<6 else .165,a)
            for j in range(2 if east else 4):
                a=j*2.4+i
                anemone(V(s*.531*cos(a),.005,s*.552*sin(a)),rng.uniform(.066,.108),a,['ed785c','ecad4d','bb7ec3','ed6561'][(i+j)%4])
            if i%2==0:crab(V(-s*.71,.006,-s*.91),i+1)
    # Scattered, low-growing fans and shingle drift along the margins, with space for feet.
    for side in (-1,1):
        edge=(-3.854 if east else -.974) if side<0 else (6.034 if east else 7.342)
        for j in range(12):
            x=edge-side*(.23+.18*sin(j*1.368)+.123*rng.random())
            z=4.61+.475*j
            if east and side<0 and 6.<z<8.7:continue
            if not east and side>0 and z<6.41:continue
            with at((x,BED,z),j*58):
                for k in range(3 if east else 2):
                    grass(V(.19*cos(k*2.4),0,.17*sin(k*2.4)),rng.uniform(.164,.369),k*2+j)
                idx=begin()
                for k in range(5):
                    b=k*2.39
                    orb((.29*cos(b),.004,.2*sin(b)),(.136,.069,.092),rng.choice(['657971','8d9265','969a77']),MAT,8,4)
                tag(idx,O,j,-1)
    # Discrete pockets of sea sparkle live just below the water, strongest at night.
    for j in range(184):
        p=V(rng.uniform(-3.47 if east else -.55,5.72 if east else 6.89),
            rng.uniform(-1.52,-1.218),rng.uniform(4.56,10.14))
        idx=begin()
        orb(p,(.015,.013,.015),'83faff',MAT,6,4)
        tag(idx,p,j*.343,-5)
        
def fan(h,seed,east):
    idx=begin()
    rng=random.Random(510+seed)
    colour=['c68a35','db713e','c56250','e5974f'][(seed+int(east))%4]
    def sprout(q,theta,r,g):
        tip=q+h*V(sin(theta)*r,cos(theta)*r,r*rng.uniform(-.34,.34))
        pipe(q,tip,h*.018*(g+1),colour,MAT,6,rt=h*.018*(g+.43))
        if g:
            for direction in (-1,1):
                sprout(tip,theta*.71+direction*rng.uniform(.29,.71),r*rng.uniform(.61,.81),g-1)
        else:orb(tip,(h*.061,)*3,'ffdf93' if east else 'ffc1ad',MAT,6,3)
    sprout(O,rng.uniform(-.245,.245),.394,3)
    tag(idx,O,seed,-3)
