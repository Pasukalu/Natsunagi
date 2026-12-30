"""Edit the already recorded Sound takes into the local Unity clips.
All processing is offline. Original takes live in Work/LineAudio. No services.
"""
import json, wave
from pathlib import Path
import numpy as np
from festival import SHELLS, DURATION

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'Work'/'LineAudio'
ART=ROOT/'Natsunagi'/'Assets'/'Nagi'/'Art'
SR=48000
TAKES=json.loads((SOURCE/'files.json').read_text(encoding='utf-8-sig'))
TAKES['step']='music-12s-621aeac29a8c.wav'

def load(key,start=0.,end=120.,stereo=False):
    with wave.open(str(SOURCE/TAKES[key])) as f:
        assert f.getframerate()==SR and f.getsampwidth()==2
        f.setpos(round(SR*start))
        x=np.frombuffer(f.readframes(round(SR*(end-start))),'<i2').reshape(-1,f.getnchannels()).astype(np.float64)/32768.
    x-=x.mean(0)
    return x if stereo else x.mean(1)

def shape(x,lo=65,hi=11000):
    # Smooth, zero phase roll-off, especially above the droplets and glass transients.
    if x.ndim==2:return np.stack([shape(ch,lo,hi) for ch in x.T],axis=1)
    a=np.pad(x,(2048,2048),'reflect')
    f=np.fft.rfftfreq(len(a),1/SR)
    g=1./np.sqrt((1.+(lo/np.maximum(.001,f))**4)*(1.+(f/hi)**4))
    return np.fft.irfft(np.fft.rfft(a)*g,n=len(a))[2048:-2048]

def fade(x,attack=.006,release=.092):
    y=x.copy()
    for t,a in [(attack,y),(release,y[::-1])]:
        n=min(len(y)//2,round(t*SR))
        ramp=np.sin(np.linspace(0,np.pi/2,n))**2
        a[:n]*=ramp.reshape((n,)+(1,)*(x.ndim-1))
    return y

def loop(x,seconds):
    n=round(seconds*SR)
    a=np.linspace(0,np.pi/2,n).reshape((n,)+(1,)*(x.ndim-1))
    y=x[:-n].copy()
    y[:n]=x[-n:]*np.cos(a)+x[:n]*np.sin(a)
    return y

def master(x,db=-24,peak=.61):
    # Loudest 80 ms rather than whole file RMS: silence must not turn up a click.
    hop=3840
    z=x[:len(x)//hop*hop].reshape(len(x)//hop,-1)
    rms=np.sqrt(np.mean(z*z,axis=1))
    gain=10**(db/20)/max(1e-7,rms.max())
    return peak*np.tanh(x*gain/peak)

def emit(key,x):
    assert np.isfinite(x).all() and .002<np.abs(x).max()<.96
    data=np.round(32767*x).astype('<i2')
    with wave.open(str(ART/(key+'.wav')),'wb') as f:
        f.setparams((1 if data.ndim==1 else data.shape[1],2,SR,len(x),'NONE','NONE'))
        f.writeframes(data.tobytes())
    print('%-15s %6.2f s  peak %5.1f dBFS   RMS %5.1f dBFS'%(key,len(x)/SR,20*np.log10(np.abs(x).max()),10*np.log10(np.mean(x*x))))

def mix():
    # The current looping score is maintained separately by seaside_loop.py.
    emit('Foam',master(loop(shape(load('sea',.26,35.84,True),72,7320),1.58),-21.6,.47))
    bell=shape(load('bell',.448,6.46),453,7950)
    emit('GlassTap',master(fade(bell[:int(SR*2.6)],.018,.62),-22.8,.45))
    # Distant chimes remain sparse and quiet beneath the ambient shore.
    bed=np.zeros(29*SR)
    for t,g,rate in [(1.89,.422,1.02),(3.45,.206,.962),(14.775,.304,1.11),(22.63,.297,.99)]:
        tone=np.interp(np.arange(0,len(bell),rate),np.arange(len(bell)),bell)
        bed[int(t*SR):int(t*SR)+len(tone)]+=g*fade(tone,.025,.63)
    emit('Furin',master(bed,-29,.23))
    # Soft, isolated movements. Trim the pre-roll to the action.
    for name,src,start,end,level,lo,hi in [
        ('Purr','cat',.12,5.71,-24,39,3800),('Paper','paper',.751,2.33,-20.6,177,8710),
        ('Porcelain','cup',.122,.87,-23,229,6400),('Sip','sip',.482,1.634,-23,124,6270),
        ('Stamp','stamp',.157,.649,-18,78,6890),('Tab','can',.248,1.156,-18,133,9710),
        ('Vend','vend',.167,2.315,-19.7,71,6730),('KoiDrop','koi',.196,2.81,-21,156,9700),
        ('Cotton','cloth',.334,1.805,-20,89,7460),('Slider','slide',.614,1.637,-22,91,6740),
        ('Uchiwa','fan',.138,.889,-21,137,5650),('Wiper','wiper',.236,2.361,-24,104,5670),
        ('Pour','pour',.283,2.31,-19.5,148,6210)]:
        x=shape(load(src,start,end),lo,hi)
        emit(name,master(fade(x,.014,.164),level,.61))
    emit('Fan',master(loop(shape(load('motor',.745,8.55),44,3200),.473),-21.9,.42))
    # Keep the continuous swish and the falling droplets. Skip the slate
    # click at 0.29 s and the heavily clipped first and last splashes.
    for name,a,b in [('Wade',2.672,3.464),('Wade2',3.595,4.369),('Wade3',5.637,6.564),
                     ('Wade4',6.696,7.592),('Wade5',7.638,8.676),('Wade6',9.799,10.801)]:
        x=shape(load('step',a,b),104,4140)
        emit(name,master(fade(x,.043,.237),-22,.387))
    fireworks()

def fireworks():
    fire=shape(load('fire',.87,3.82),38,4930)
    # Centre each report on the retarded arrival of its own starburst.
    leading=np.argmax(abs(fire))/SR
    y=np.zeros(int(DURATION*SR))
    for i,(at,x,h,z,size,_) in enumerate(SHELLS):
        speed=.892+.146*(.5+.5*np.cos(2.441*i))
        tone=fade(np.interp(np.arange(0,len(fire),speed),np.arange(len(fire)),fire),.06,.36)
        delay=np.linalg.norm((x-4,h-1.6,z-21))/343.
        start=round((at+delay-leading/speed)*SR)
        for sec,vol in [(0.,1.),(.137,.22),(.306,.127)]:
            j=start+round(sec*SR)
            y[j:j+len(tone)]+=tone[:len(y)-j]*((size/17)**.73*vol)
    emit('Hanabi',master(fade(y,.3,.8),-14.5,.721))

if __name__=='__main__':mix()

