"""Verify each fireworks report in both Unity's live stereo mix and the delivered MP4."""
import argparse, json, subprocess, wave
from pathlib import Path
from verify_motion import ROOT, bin_path, sha
QA=ROOT/'QA/Tide'
import numpy as np

def correlate(x,y):
    return float((x@y)/max(1.e-12,np.sqrt(float(x@x)*float(y@y))))

def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ffmpeg',default=bin_path())
    args=parser.parse_args()
    art=ROOT/'Natsunagi/Assets/Nagi'
    film=ROOT/'Gallery/Hanabi.mp4'
    audio=art/'Art/Hanabi.wav'
    plan=json.loads((art/'Editor/Plan.json').read_text(encoding='utf-8-sig'))
    label=(ROOT/'Work/ReefLiveShow/Mix.txt').read_text(encoding='utf-8-sig').splitlines()
    rate=int(label[-1])
    duration=plan["festival"]["width"]
    if rate!=48000 or 'skipped 0' not in label[1]: raise RuntimeError('Capture clock mismatch')
    live=np.fromfile(ROOT/'Work/ReefLiveShow/Mix.f32',dtype='<f4').reshape(-1,2)
    data=subprocess.check_output([args.ffmpeg,'-nostdin','-loglevel','error','-xerror','-i',str(film),
        '-map','0:a:0','-vn','-ar',str(rate),'-ac','2','-f','f32le','pipe:1'])
    movie=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    with wave.open(str(audio),'rb') as f:
        if f.getparams()[:3]!=(1,2,rate):raise RuntimeError('Expected one 48 kHz PCM track')
        ref=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f')/32768.
    # Find the offset of the entire reference in the original Unity capture,
    # then use that one offset for every burst and for the encoded sound track.
    x=live.mean(axis=1)
    n=1<<int(np.ceil(np.log2(len(x)+len(ref)-1)))
    score=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ref,n).conj(),n)[:len(x)-len(ref)+1]
    offset=int(score.argmax())
    lines=['Natsunagi / fireworks / ClientSim and final AAC',
           'No music or shore ambience. 48 kHz, two channels. One alignment for the entire show.',
           '150 ms around each scheduled sound arrival. Use the planned shot centre and the same acoustic delay as sound_mix.py.',
           'Movie SHA256 '+sha(film),'Reference SHA256 '+sha(audio)]
    errors=[]
    def check(ok,desc):
        lines.append(('PASS   ' if ok else 'FAIL   ')+desc)
        if not ok:errors.append(desc)
    check(len(plan['shells'])==75 and duration==120 and len(ref)==round(rate*duration),'75 shell times, 120 s reference')
    check(abs(offset-.5*rate)<=.06*rate, f'Audio alignment {offset/rate:.5f} s, trigger at 0.50000 s')
    for src,tag in [(live,'Unity master'),(movie,'Decoded AAC')]:
        peak=float(abs(src).max())
        c=correlate(src[offset:offset+len(ref)].mean(axis=1),ref)
        check(.1<peak<.99 and c>.94 and abs(len(src)-round((duration+1)*rate))<2048, f'{tag} peak {peak:.5f}, waveform correlation {c:.5f}, {len(src)} samples per channel')
    for j,s in enumerate(plan['shells'],1):
        delay=np.linalg.norm(np.array(s['p'])-[4,1.6,21])/343.
        sec=s['angle']+delay
        i=round(sec*rate);w=round(.075*rate)
        p=ref[i-w:i+w]
        a=live[offset+i-w:offset+i+w].mean(axis=1)
        b=movie[offset+i-w:offset+i+w].mean(axis=1)
        v,u=correlate(a,p),correlate(b,p)
        check(v>.95 and u>.90 and np.max(abs(b))>.05,f'Shell {j:02d} / burst {s["angle"]:.2f} s / audio in film {sec+offset/rate:.3f} s / Unity {v:.4f} / AAC {u:.4f} / AAC peak {np.max(abs(b)):.3f}')
    lines.append('Failed checks: '+str(len(errors)))
    (QA/'ShowAudio.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(*lines,sep='\n')
    if errors:raise RuntimeError(errors)
if __name__=='__main__':run()
