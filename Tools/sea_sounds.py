"""Non-musical, original foley for the PC world. Run alone to keep the shore mix unchanged."""
import numpy as np
import shore_sound as base
from shore_sound import rate, air, emit
pi=np.pi

def sec(d):
    return np.arange(int(d*rate))/rate

def envelope(t,a,d):
    x=np.clip((t-a)/d,0.,1.)
    return np.sin(pi*x)**2

def bubble(t,at,hz,decay,amp):
    d=np.maximum(0,t-at)
    return amp*(1-np.exp(-d*1541))*np.exp(-d*decay)*np.sin(2*pi*hz*d*(.82+d*1.86))

def drinks():
    base.rng=np.random.default_rng(910)
    t=sec(.57)
    y=air(t,432,2380)*envelope(t,0,.35)*.132+air(t,143,590)*envelope(t,.141,.31)*.137
    for a,h,v in ((.043,428,.15),(.12,655,.15),(.162,470,.21),(.196,272,.57),(.238,162,.31),(.358,488,.114)):
        y+=bubble(t,a,h,31,v)
    emit('Sip',[y*envelope(t,0,.57)**.32],.52)
    t=sec(.932)
    y=air(t,312,4302)*envelope(t,.02,.75)*.19+air(t,133,621)*envelope(t,.053,.773)*.25
    for i in range(64):
        a=base.rng.uniform(.07,.764)
        y+=bubble(t,a,(.5+a)*base.rng.uniform(341,1170),base.rng.uniform(38,134),base.rng.uniform(.11,.51))
    emit('Pour',[y*envelope(t,0,.932)**.25],.52)
    t=sec(.956)
    y=air(t,2716,9501)*(1-np.exp(-66*np.maximum(0,t-.08)))*np.exp(-6.8*np.maximum(0,t-.08))*.396
    for a,force in ((.007,.37),(.083,1.1),(.117,.49)):
        d=np.maximum(0,t-a)
        y+=force*np.exp(-d*73)*(1-np.exp(-d*5402))*(air(t,601,6822)+.47*np.sin(d*6902)+.4*np.sin(d*15107))
    emit('Tab',[y*np.minimum(1,(.956-t)*8)],.72)
    t=sec(.815)
    y=air(t,148,731)*envelope(t,0,.324)*.224
    for a,v in ((.028,.42),(.102,.375),(.305,.92),(.415,.411),(.491,.231)):
        d=np.maximum(0,t-a)
        y+=v*(1-np.exp(-d*4211))*np.exp(-d*42)*(air(t,412,4021)*.395+air(t,80,401)*.617+.264*np.sin(15182*d)+.24*np.sin(3295*d))
    emit('Vend',[y*envelope(t,0,.815)**.05],.74)

def ventilator():
    base.rng=np.random.default_rng(712)
    t=sec(6)
    out=air(t,61,472)*(.95+.07*np.sin(2*pi*32.5*t)+.037*air(t,.4,1.1))+.30*air(t,315,1667)
    out+=np.sin(2*pi*104*t+.27*np.cos(2*pi*.5*t))*.18+np.sin(2*pi*51*t)*.129
    emit('Fan',[out],.54)
    t=sec(2.76)
    y=air(t,80,694)*.056
    for i in range(4):
        d=i*.65
        y+=envelope(t,d,.65)*(air(t,308,1225)*.28+air(t,1802,6865)*.13)
        y+=envelope(t,d+.523,.151)*air(t,90,530)*.304
    emit('Wiper',[y*envelope(t,0,2.76)**.21],.45)
    t=sec(.66)
    y=air(t,157,1630)*envelope(t,.0,.248)*.35+air(t,1187,6843)*envelope(t,.037,.417)*.177
    for j in range(73):
        y+=bubble(t,base.rng.uniform(.021,.483),base.rng.uniform(264,2037),base.rng.uniform(48,175),base.rng.uniform(.037,.258))
    emit('Wade',[y*envelope(t,0,.66)**.24],.56)
def fireworks():
    """Distant, short air rushes, low reports and late crackle over water."""
    from festival import SHELLS, DURATION
    base.rng=np.random.default_rng(20260707)
    t=sec(DURATION)
    y=np.zeros_like(t)
    for n,(at,x,h,z,size,_) in enumerate(SHELLS):
        delay=np.linalg.norm((x-4,h-1.6,z-21))/343.
        start=int((at+delay-1.22)*base.rate)
        u=sec(4.08)
        d=u-1.22
        level=(size/17)**.71
        f=air(u,263,1704)*.083*envelope(u,0,1.17)
        f+=air(u,670,4400)*.032*envelope(u,.28,.77)
        for a,s in [(0.,1.),(.095,.24),(.314,.129),(.443,.078)]:
            drift=np.maximum(0,d-a)
            edge=1-np.exp(-drift*375)
            f+=edge*s*(air(u,46,141)*np.exp(-drift*6.95)*.93+
                     air(u,168,883)*np.exp(-drift*13.1)*.44+
                     air(u,51,296)*np.exp(-drift*2.72)*.246)
        for i in range(32 if n%4==3 else 15):
            delay=base.rng.uniform(.23,1.99 if n%4==3 else 1.55)
            j=round((delay+1.22)*base.rate)
            part=sec(.085)
            f[j:j+len(part)]+=air(part,770,3986)*np.exp(-part*67)*base.rng.uniform(.022,.143)
        y[start:start+len(u)]+=level*f
    y=np.tanh(y*.78)
    emit('Hanabi',[y],.69)

if __name__=='__main__':
    drinks()
    ventilator()
    fireworks()
