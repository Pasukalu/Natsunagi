"""Iris ensata, sculpted falls/standards and a folded fan of blades."""
from studio import *

def iris(p,h,seed):
    rng=random.Random(seed)
    u=rng.uniform
    # Tall stems interleave in a broad fan. All their parts use one wind origin.
    with at(p,u(-180,180)), breeze():
        for k in range(17):
            with at(y=k*137.508+u(-11,11)):
                length=h*u(.4,.92)
                tilt=h*u(.11,.52)
                width=h*u(.021,.043)
                bend=u(-.072,.072)*h
                pts=[];colors=[];st=[];idx=[]
                for j in range(8):
                    t=j/7
                    span=width*(.71+.36*sin(4*t))*(1-t**3)**.77+.00018
                    q=V(.013+tilt*t**1.78, length*(1.09*t-.18*t**4)-.062, bend*sin(2.8*t))
                    for b in (-1,0,1):
                        pts.append(q+Z*span*b-X*span*.52*(1-abs(b)))
                        colors.append((rgb('214931')*(1-t)+rgb('a1c557')*t)*(1.07 if b==0 else .92))
                        st.append((-2.-t,b))
                    if j:
                        for i in [0,1]:
                            a=(j-1)*3+i;idx.extend([(a,a+3,a+4),(a,a+4,a+1)])
                g=np.asarray(pts).reshape(-1,3,3)
                normals=unit(np.cross(np.gradient(g,axis=0),np.gradient(g,axis=1)))
                leaf=mesh(pts,idx,np.array(colors),'Foliage',n=normals.reshape(-1,3))
                leaf.surface=np.array(st)
        tone=rgb(rng.choice(['7751bf','7161cc','9967c9','6e62cd','835dc0']))
        blooms=3 if h>.435 else 2
        for j in range(blooms+2):
            with at(y=137.508*j+u(-18,18)):
                bud=j>=blooms
                end=V((.07+.095*j if not bud else u(.123,.29))*h,h*(u(.91,1.04) if j==0 else u(.67,.928)),.012)
                mid=end*V(.67,.53,.44)
                pipe(-Y*.063,mid,.0065,'426337','Foliage',7,rt=.0051)
                pipe(mid,end,.0051,'6d9442','Foliage',7,rt=.0038)
                with at(end,y=u(-39,39),x=u(-13,13),z=u(-14,14)):
                    # Layered spathes wrap the ovary and the tightly rolled, pointed bud.
                    orb(-Y*.018,(.019,.055,.021),'658738','Foliage',9,5)
                    if bud:
                        for k in range(3):
                            with at(y=120*k):
                                pts=[];idx=[];cs=[]
                                for l in range(6):
                                    t=l/5;a=t*1.63;rad=.001+.014*sin(t*pi)**.7
                                    for b in [-1,0,1]:
                                        pts.append(V(rad*cos(a+b*1.15),(.11*t-.032)*h*1.75,rad*sin(a+b*1.15)))
                                        cs.append(rgb('91a64c') if l<2 else (tone*(.57+.54*t)+12*k))
                                    if l:
                                        for b in (0,1):
                                            v=3*l+b;idx.extend([(v-3,v,v+1),(v-3,v+1,v-2)])
                                mesh(pts,idx,np.array(cs),'Foliage',n=norm(X+Y))
                        continue
                    scale=min(.98,max(.51,h*1.47))*u(.89,1.08)
                    for k in range(6):
                        fall=k%2==0
                        with at(y=k*60+u(-5,5)):
                            pts=[];cs=[];st=[];idx=[]
                            count=8 if fall else 6
                            for m in range(count+1):
                                t=m/count
                                for l in range(7):
                                    b=(l-3)/3
                                    rip=sin(13*b+1.7*k+3*t)
                                    f=sin(pi*(t**1.34))**.51
                                    wide=(.055 if fall else .033)*(.148+.852*f)
                                    w=wide*b
                                    if fall:
                                        q=V(.139*t-.036*t**4-.009*t**5*abs(b), .049*sin(t*3.44)-.039*t**3+.01*b*b*f, w)
                                        q[1]+=.0055*abs(b)*t*rip+.006*(1-abs(b))*sin(5*t)
                                    else:
                                        q=V(.017*t+.032*sin(pi*t*.72)-.014*b*b*f,.099*t-.013*t**3*b*b,w)
                                        q[0]+=.004*t*rip
                                    q[2]+=.008*t*sin(4*t+k)
                                    pts.append(q*scale)
                                    colour=tone*(.68+.32*t)+rgb('41365d')*(.21+.41*b*b+.15*rip)
                                    if fall:
                                        cream=max(0.,min(1.,(1.54-2.2*t)*(1.48-1.6*abs(b))))
                                        colour=colour*(1-cream)+rgb('faf6ed')*cream
                                        if l==3 and m in (1,2,3,4):colour=rgb('ffbf32')
                                    else:colour=colour*(.85+.23*t)+rgb('302646')*(.24+.15*rip)
                                    cs.append(np.minimum(255,colour))
                                    st.append((-4.-t,b))
                                    if m and l:
                                        a=len(pts)-1;idx.extend([(a-8,a-1,a),(a-8,a,a-7)])
                            grid=np.array(pts).reshape(count+1,7,3)
                            normals=unit(np.cross(np.gradient(grid,axis=1),np.gradient(grid,axis=0)))
                            petal=mesh(pts,idx,np.array(cs),'Foliage',n=normals.reshape(-1,3))
                            petal.surface=np.array(st)
                            if fall:
                                with at((.025*scale,.031*scale,0),z=-39):
                                    orb(O,(.012*scale,.047*scale,.022*scale),'d7b6ec','Foliage',8,5)
                    orb((0,.021*scale,0),(.022*scale,.045*scale,.024*scale),'f7be48','Foliage',9,5)
