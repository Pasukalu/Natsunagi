"""Check water motion in the actual decoded movies, separately from Unity's render tests."""
from pathlib import Path
import argparse, csv, hashlib, shutil, subprocess
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'QA/Line'
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest().upper()

def bin_path():
    tool=next((ROOT/'Work/MediaTools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'),None)
    return str(tool) if tool else shutil.which('ffmpeg')

def decode(file,ffmpeg,start,frames):
    # Only one frame and its predecessor are needed in memory.
    args=[ffmpeg,'-nostdin','-loglevel','error','-xerror','-ss',str(start),'-i',str(file),'-map','0:v:0',
          '-frames:v',str(frames),'-an','-vf','scale=in_range=tv:out_range=full,format=gray',
          '-pix_fmt','gray','-f','rawvideo','pipe:1']
    with subprocess.Popen(args,stdout=subprocess.PIPE) as ff:
        try:
            for j in range(frames):
                data=ff.stdout.read(1920*1080)
                if len(data)!=1920*1080:raise RuntimeError(f'Missing frame {j} from {file}')
                yield np.frombuffer(data,dtype='u1').reshape(1080,1920)
            if ff.stdout.read(1) or ff.wait()!=0:raise RuntimeError('Unexpected decode result')
        finally:
            if ff.poll() is None:ff.terminate()

def pier_mask():
    y,x=np.indices((864,960))
    # One fixed patch at the left of the stairs. Exclude the stair treads.
    return (x<380)&(y>=379-.26*x)&(y<722-.54*x)&(x>10)&((x<337)|(x>374))

def inspect_compare(file,ffmpeg):
    mask=pier_mask()
    series=np.zeros((2,2,239),dtype=np.int32)
    prev=None
    for i,img in enumerate(decode(file,ffmpeg,10,480)):
        scene,k=divmod(i,240)
        if k:
            for side in (0,1):
                x=side*960
                crop=np.s_[108:972,x:x+960]
                d=np.abs(np.subtract(img[crop],prev[crop],dtype=np.int16))
                if scene==0:d=d[mask]
                series[scene,side,k-1]=np.count_nonzero(d>16)
        prev=img
    return series

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--before',type=Path,help='Optional previous MP4 with the incorrect recording clock')
    ap.add_argument('--ffmpeg',default=bin_path())
    ap.add_argument('--source',type=Path,help='Optional folder of the old right-side JPEG frames')
    a=ap.parse_args()
    compare=ROOT/'Gallery/Compare.mp4'
    walk=ROOT/'Gallery/PierWalk.mp4'
    lines=['Natsunagi / water motion / local rendering and playback',
           'Numbering starts at frame zero. Test the actual H.264 decodes, both halves and the original time stamps.',
           'Pier: 97,168 px region beside stairs. Sails: full 960x864 half-frame. Count |delta Y| > 16 on 8-bit luma.',
           'The counts include normal parallax, moving water, occlusions and lens motion. They are not counts of flashes.']
    failures=[]
    def check(ok,text):
        lines.append(('PASS   ' if ok else 'FAIL   ')+text)
        if not ok:failures.append(text)
    stamp=QA/'Timeline.csv'
    records=list(csv.DictReader(stamp.open(encoding='utf-8-sig')))
    check(len(records)==1080 and all(int(row['frame'])==i for i,row in enumerate(records)),
          '1080 numbered samples in both 60 Hz comparison takes')
    intervals=[(0,240,1.),(240,600,16.),(600,840,1.),(840,1080,1.)]
    for scene,(lo,hi,speed) in enumerate(intervals,1):
        times=np.array([float(v['seconds']) for v in records[lo:hi]])
        error=np.max(np.abs(np.diff(times)-speed/60))
        check(error<.00002 and all(int(row['shot'])==scene for row in records[lo:hi]),
             f'Shot {scene}, {len(times)} frames, largest timing error {error*1000:.5f} ms')
    for k in (720,960):
        dt=float(records[k]['seconds'])-float(records[k-1]['seconds'])
        check(abs(dt-1./60)<.00002, f'{k/60:.2f} s, shader time {records[k-1]["seconds"]} -> {records[k]["seconds"]}')
    if a.source:
        from PIL import Image
        def metric(folder):
            values=[]
            for i in (720,960):
                x,y=(np.asarray(Image.open(folder/f'{j:04d}.jpg').convert('L'),dtype=np.int16) for j in [i-1,i])
                d=np.abs(y-x)
                values.append(int(np.count_nonzero((d[pier_mask()] if i==720 else d)>16)))
            return values
        original=metric(a.source);result=metric(ROOT/'Work/Compare')
        lines.append('Previous / current right-hand camera JPEG frames, before encoding')
        for i,at in enumerate([12,16]):lines.append(f'At {at}.00 seconds: {original[i]} -> {result[i]} changed pixels')
    for old,file in [(True,a.before),(False,compare)]:
        if not file:continue
        lines.append(('Earlier capture' if old else 'Current capture')+' / SHA256 '+sha(file))
        series=inspect_compare(file,a.ffmpeg)
        for shot,label in enumerate(['Pier','Sails']):
            for side,col in enumerate(['left','right']):
                values=series[shot,side]
                peak=int(values.max());q95=np.percentile(values,95)
                summary=(f'{label}, {col}: 239 transitions, at {12+4*shot} s {values[119]}, P95 {q95:.1f}, '
                         f'max {peak} at frame {601+240*shot+np.argmax(values)}')
                if old:lines.append(summary)
                else:check(peak<3*q95+64,summary)
    log=ROOT/'QA/SeaGlass/PierWade.csv'
    t=np.genfromtxt(log,names=True,delimiter=',')
    check(len(t)==480 and np.all(np.diff(t['unityFrame'])==1) and np.max(np.abs(np.diff(t['seconds'])-1/60))<1.e-5,
          '8-second A/D pass, 480 consecutive ClientSim frames, 60 Hz')
    eyes=np.stack([t['eyeX'],t['eyeY'],t['eyeZ']],axis=1)
    travel=np.linalg.norm(np.diff(eyes,axis=0),axis=1)
    check(travel.sum()>7.5 and travel.max()<.075 and {-1,0,1}==set(t['lateralKey']),
          f'Tracked head moved {travel.sum():.3f} m, largest step {100*travel.max():.2f} cm')
    lines.append('Single uninterrupted walk / SHA256 '+sha(walk))
    # Look at the area of open water below the pier, as well as the entire frame.
    stats=[];prev=None
    for img in decode(walk,a.ffmpeg,0,480):
        if prev is not None:
            d=np.abs(np.subtract(img,prev,dtype='i2'))
            stats.append([d.mean(),d[480:780,120:540].mean(),(d[480:780,120:540]>48).mean()])
        prev=img
    for col,label in enumerate(['Full frame mean |delta Y|','Water region mean |delta Y|','Water region fraction |delta Y| > 48']):
        values=np.array(stats)[:,col]
        q95=np.percentile(values,95)
        check(values.max()<3*q95+.001,f'{label}, P95 {q95:.4f}, max {values.max():.4f}, frame {1+np.argmax(values)}')
    lines.append('Failed checks: '+str(len(failures)))
    (QA/'Continuity.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(*lines,sep='\n')
    if failures:raise RuntimeError(failures)
if __name__=='__main__':main()
