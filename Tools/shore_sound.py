"""Loopable non-musical shore wash. Periodic spectral filtering avoids a loop click."""
from pathlib import Path
import wave
import numpy as np
target=Path(__file__).absolute().parent.parent/'Natsunagi/Assets/Nagi/Art'
rng=np.random.default_rng(5017)
rate=32000
def emit(name,channels,gain):
    out=np.stack(channels,axis=-1)
    out*=gain/np.max(abs(out))
    with wave.open(str(target/(name+'.wav')),'wb') as wav:
        wav.setparams((len(channels),2,rate,len(out),'NONE','NONE'))
        wav.writeframes((out*32760).astype('<i2').tobytes())
def air(t,low,high):
    freq=np.fft.rfftfreq(len(t),1/rate)
    spec=np.fft.rfft(rng.normal(0,1,len(t)))
    spec*=1/(1+(low/(.1+freq))**4)/(1+(freq/high)**3)
    samp=np.fft.irfft(spec,n=len(t))
    return samp/samp.std()
def wash():
    dur=34;n=dur*rate;t=np.arange(n)/rate
    base=air(t,61,314)
    shore=air(t,165,1102)
    sound=[]
    for ch in range(2):
        data=.17*base+.05*air(t,130,610)
        for i,a in enumerate([.74,6.45,11.34,16.24,23.41,28.51]):
            tick=(t-a+ch*(.25*np.cos(i*3.1)))%dur
            body=(1-np.exp(-1.4*tick))**3*np.exp(-.625*tick)
            fizz=(1-np.exp(-2.8*tick))**3*np.exp(-.947*tick)
            foam=air(t,1200,6400)*(.78+.16*air(t,1.8,9.1))
            data+=body*(.55*base+.92*air(t,141,470)+.73*shore)+fizz*(.72*air(t,466,1544)+.46*foam)
        sound.append(data)
    emit('Foam',sound,.51)
def fx():
    t=np.arange(int(.14*rate))/rate
    pulse=(1-np.exp(-t*1400))*np.exp(-t*69)
    emit('Porcelain',[(np.sin(5441*t)+np.sin(3111*t)*.72+air(t,365,2408)*.42)*pulse],.358)
    n=rate*39;t=np.arange(n)/rate
    data=np.zeros(n)
    for a,g in [(4.29,.77),(5.472,.39),(22.83,.68),(23.33,.49),(24.85,.19),(35.68,.34)]:
        d=(t-a)%39
        for f,k in [(1689,.63),(1711,.41),(3724,.169),(5338,.065)]:
            data+=k*g*np.sin(2*np.pi*f*d)*np.exp(-d*(2.2+f*.0003))*(1-np.exp(-d*370))
    emit('Furin',[data],.225)
def rustle():
    # Short, dry non-tonal paper noise with a fingertip flick and soft landing.
    global rng
    rng=np.random.default_rng(208)
    t=np.arange(int(.656*rate))/rate
    data=air(t,540,6300)*(.38*np.exp(-((t-.268)/.131)**2)+.17*np.exp(-((t-.106)/.036)**2))
    data+=air(t,125,1335)*(.41*np.exp(-((t-.413)/.103)**2)+.84*np.exp(-((t-.541)/.019)**2))
    for j in [.091,.32,.476,.552]:
        data+=air(t,640,8000)*.18*np.exp(-((t-j)/.006)**2)
    emit('Paper',[data*np.sin(np.pi*t/.656)],.384)
def tap():
    # Short glass impact for the interactive furin. Two close shell resonances
    # beat audibly. End both the transient and the return contact at zero.
    global rng
    rng=np.random.default_rng(317)
    t=np.arange(int(2.58*rate))/rate
    y=np.zeros_like(t)
    for delay,force in [(0,.78),(.234,.285)]:
        u=np.maximum(0,t-delay)
        contact=air(t,760,7420)*.20*np.exp(-u*225)
        for hz,weight,decay in [(1593,.53,2.51),(1611,.32,2.97),(3783,.166,4.0),(5711,.114,7.8),(7981,.056,11.)]:
            contact+=weight*np.sin(2*np.pi*hz*u)*np.exp(-u*decay)
        y+=contact*force*(1-np.exp(-u*1250))
    emit('GlassTap',[y*np.minimum(1,(2.58-t)/.22)],.265)
def purr():
    # Non-musical feline purr, irregular glottal pulses and two soft breaths.
    global rng
    rng=np.random.default_rng(427)
    t=np.arange(int(3.91*rate))/rate
    cycle=np.sin(3.475*t-.48+.093*np.sin(8.213*t))
    f=24.33+1.75*cycle+.21*air(t,2.1,8.)
    v=np.cumsum(f)/rate
    pulse=np.exp(-(((v+.5)%1-.5)*9.3)**2)
    body=air(t,61,235)*(.39+.61*pulse)
    flutter=air(t,123,569)*pulse
    source=(pulse-.19)*.75+body*.27+flutter*.133+.031*air(t,430,1426)
    amp=(.22+.78*abs(cycle)**.48)*(1.-np.exp(-8.*t))*np.minimum(1.,(3.91-t)/1.24)
    emit('Purr',[source*amp],.61)
def seal():
    # Rubber compresses on paper, then the wooden stop clicks back.
    global rng
    rng=np.random.default_rng(2704)
    t=np.arange(int(.312*rate))/rate
    out=np.zeros_like(t)
    for delay,gain in [(0,1.),(.014,.36),(.177,.48),(.194,.17)]:
        elapsed=np.maximum(0,t-delay)
        body=air(t,123,701)*np.exp(-elapsed*71)
        wood=air(t,1054,5271)*np.exp(-elapsed*165)
        out+=gain*(body+.69*wood)*(1-np.exp(-elapsed*3100))
    emit("Stamp",[out],.56)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    single=parser.add_mutually_exclusive_group()
    for option, synth in (('cat',purr),('stamp',seal),('tap',tap),('paper',rustle)):
        single.add_argument('--'+option+'-only',dest='only',action='store_const',const=synth)
    only=parser.parse_args().only
    if only:
        only()
    else:
        # The original shore and switch recordings share the initial 5017
        # stream. Generate them before any of the individually seeded sounds.
        wash()
        fx()
        for synth in (purr,seal,tap,rustle):
            synth()
