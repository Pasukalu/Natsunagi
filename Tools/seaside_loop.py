"""Use the approved stereo master and keep its release across the bar line."""
from pathlib import Path
import wave
import numpy as np

root=Path(__file__).resolve().parents[1]
def render():
    with wave.open(str(root.parent.parent/'Seaside Memories.wav'),'rb') as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels(),f.getnframes())==(48000,2,2,5562240)
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2).astype(float)/32768
    length=round(140*60*48000/74)
    a=x[:length].copy()
    tail=x[length:]
    seconds=np.arange(len(tail))[:,None]/48000
    def ramp(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    # Preserve the last downbeat verbatim at the splice. Bring the
    # matching opening voicing in during the decay, before beat two.
    v=ramp((seconds-.045)/.66)
    a[:len(tail)]=tail*(1-.80*v)*(1-ramp((seconds-.73)/.83))+a[:len(tail)]*np.sin(v*np.pi/2)
    assert np.array_equal(a[:2048],x[length:length+2048])
    for path,db in [(root/'Work/Seaside Memories - Loop.wav',-1.5),
                    (root/'Natsunagi/Assets/Nagi/Art/SummerLetters.wav',-10.0)]:
        samples=np.rint(a*10**(db/20)*32767).astype('<i2')
        with wave.open(str(path),'wb') as f:
            f.setparams((2,2,48000,0,'NONE','not compressed'))
            f.writeframes(samples.tobytes())
        print(path.name,length,len(a)/48000,'seconds, RMS',round(10*np.log10(np.mean(a*a))+db,2))

if __name__=='__main__':render()
