"""Prepare the close sounds from the original two effects plus a single dry cat chirp."""
from pathlib import Path
import numpy as np, shutil, wave
root=Path(__file__).resolve().parents[1]
art=root/'Natsunagi/Assets/Nagi/Art'
raw=root/'Work/AudioRepair'
sr=48000
def read(path):
    with wave.open(str(path),'rb') as f:
        assert f.getframerate()==sr and f.getsampwidth()==2
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).mean(1)/32768.
    return x-x.mean()
def original(name):
    path=raw/(name+'.source.wav')
    if not path.exists():shutil.copy2(art/(name+'.wav'),path)
    return read(path)
def eq(x,curve):
    freq,db=zip(*curve)
    g=10**(np.interp(np.fft.rfftfreq(len(x),1/sr),freq,db)/20)
    return np.fft.irfft(np.fft.rfft(x)*g,len(x))
def rms(x):return np.sqrt(np.mean(x*x))
def gain(x,db):return x*10**(db/20)/rms(x)
def fade(x,a,b):
    x=x.copy()
    i,j=round(sr*a),round(sr*b)
    x[:i]*=.5-.5*np.cos(np.linspace(0,np.pi,i))
    x[-j:]*=.5+.5*np.cos(np.linspace(0,np.pi,j))
    return x
def write(name,x):
    x=.82*np.tanh(x/.82)
    with wave.open(str(art/(name+'.wav')),'wb') as f:
        f.setparams((1,2,sr,len(x),'NONE','NONE'))
        f.writeframes(np.round(x*32767).astype('<i2').tobytes())
    v=eq(x,[(0,-90),(130,-40),(225,0)])
    print('%s %.2fs  peak %.1f dBFS, RMS %.1f dBFS, above 200 Hz %.1f dBFS'%(name,len(x)/sr,20*np.log10(abs(x).max()),20*np.log10(rms(x)),20*np.log10(rms(v))))
    assert abs(x).max()<.85 and rms(v)>.025
    return x
# For compact speakers preserve the motor fundamental but bring out the blade noise.
fan=original('Fan')
# Keep just the steady part of the recording. The original capture
# contains a long wind-down which must never recur at full speed.
piece=fan[int(sr*.42):int(sr*2.39)].copy()
edge=round(sr*.37)
phase=np.linspace(0,np.pi/2,edge)
piece[:edge]=piece[:edge]*np.sin(phase)+piece[-edge:]*np.cos(phase)
piece=piece[:-edge]
base=np.fft.rfft(piece)
phi=np.random.default_rng(516).uniform(-np.pi,np.pi,len(base))
layer=np.fft.irfft(abs(base)*np.exp(1j*phi),len(piece))
fan=piece*.58+layer*.8
fan=gain(eq(fan,[(0,-60),(32,-30),(84,-12),(158,-5),(250,0),(650,4),(1450,6),(3200,3),(7000,-36)]),-21.6)
# The source already loops. Match its value and local slope at the seam.
fan[-512:]+=np.linspace(0,1,512)**3*(2*fan[0]-fan[1]-fan[-1])
fan=write('Fan',fan)
assert abs(fan[0]-fan[-1])<.015
purr=original('Purr')
purr=gain(eq(purr,[(0,-70),(38,-18),(94,-8),(163,-2),(270,5),(460,8),(1320,10),(2500,6),(5000,-26)]),-24.0)
meow=read(next(raw.glob('music-*.wav')))
first=np.where(abs(meow)>.05*abs(meow).max())[0][0]
meow=meow[max(0,first-1000):]
meow=fade(eq(meow,[(0,-62),(150,-14),(375,0),(4000,0),(12000,-10)]),.008,.17)
meow=meow*(.58/np.max(np.abs(meow)))
x=fade(purr[:round(4.06*sr)],.43,.62)
x[:len(meow)]+=meow
x=write('Purr',x)
assert rms(x[:sr//2])>.036 and abs(x[-1])<.001
assert np.isfinite(x).all()

