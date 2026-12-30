"""Short, locally generated fabric, bamboo and pond foley."""
from sea_sounds import base,sec,air,envelope,bubble,emit,np
def make():
    base.rng=np.random.default_rng(628491)
    t=sec(1.31)
    x=air(t,322,3411)*envelope(t,0,1.27)*.12
    for i in range(9):
        a=.049+i*.123+base.rng.uniform(-.02,.021)
        x+=air(t,911,4845)*envelope(t,a,.047)*.117
        x+=air(t,221,395)*envelope(t,a,.062)*.145
    emit('Slider',[x],.49)
    t=sec(.713)
    x=air(t,109,1784)*envelope(t,0,.316)+air(t,353,5330)*envelope(t,.174,.511)*.42
    x+=air(t,51,119)*envelope(t,.014,.196)*1.72
    emit('Cotton',[x],.53)
    t=sec(.874)
    x=air(t,95,981)*(envelope(t,0,.388)+envelope(t,.355,.519)*.81)
    x+=air(t,623,2931)*(envelope(t,.056,.341)+envelope(t,.427,.36))*.36
    emit('Uchiwa',[x],.49)
    t=sec(1.966)
    x=air(t,659,3836)*envelope(t,0,.466)*.19
    for j in range(14):
        a=.71+j*.052
        x+=air(t,489,3660)*envelope(t,a,.085)*.19
        x+=bubble(t,a+.012,base.rng.uniform(475,1090),37,.69)
    emit('KoiDrop',[x],.46)
if __name__=='__main__':make()
