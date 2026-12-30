"""Inspect the final H.264 cloud clip and the native ClientSim frame numbers."""
from pathlib import Path
import argparse, csv, subprocess
import numpy as np
from verify_motion import ROOT, bin_path, sha

def sample(movie, frame, tool):
    data=subprocess.check_output([tool,'-nostdin','-v','error','-xerror','-ss',str(frame/30),
        '-i',str(movie),'-frames:v','1','-an','-pix_fmt','gray','-f','rawvideo','pipe:1'])
    return np.frombuffer(data,'u1').reshape(1080,1920).astype('f')

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--ffmpeg',default=bin_path())
    ap.add_argument('--encode',type=Path,help='Directory containing 0000.jpg through 0779.jpg')
    a=ap.parse_args()
    path=ROOT/'QA/Cloud'
    movie=ROOT/'Gallery/Wind.mp4'
    if a.encode:
        subprocess.run([a.ffmpeg,'-nostdin','-v','error','-y','-framerate','30','-i',str(a.encode/'%04d.jpg'),
            '-frames:v','780','-an','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
            '-c:v','libx264','-threads','8','-preset','fast','-crf','15','-colorspace','bt709','-color_primaries','bt709',
            '-color_trc','bt709','-movflags','+faststart','-metadata','title=Natsunagi | Real time clouds',str(movie)],check=True)
    rows=list(csv.DictReader((path/'Wind.csv').open(encoding='utf-8-sig')))
    report=['Natsunagi / real time cloud movement / ClientSim / 1920x1080 / 30 Hz',
            'Fixed views. Check small sky patches over 90 frames in the decoded MP4.',
            'Each estimate minimises mean absolute luma error at integer offsets. The clouds also change shape.',
            'SHA256 '+sha(movie),'Timeline SHA256 '+sha(path/'Wind.csv')]
    def check(ok,line):
        if not ok:raise ValueError(line)
        report.append('PASS   '+line)
    log=subprocess.check_output([a.ffmpeg,'-nostdin','-v','error','-xerror','-i',str(movie),
        '-an','-progress','pipe:1','-f','null','-'],text=True)
    data=dict(line.split('=',1) for line in log.splitlines() if '=' in line)
    check(int(data['frame'])==780 and int(data['out_time_us'])==26000000,'780 decoded frames / 26.000 seconds')
    check(len(rows)==780 and all(int(r['unityFrame'])==int(rows[0]['unityFrame'])+j and
        int(r['frame'])==j and abs(float(r['seconds'])-j/30)<.002 for j,r in enumerate(rows)),
        'Consecutive Unity frames at real time, no skipped frame or shader clock override')
    check(all(float(r['heading'])==(-18.5 if i<150 else 1) for i,r in enumerate(rows)),'Two fixed camera headings')
    check(all(float(rows[i][key])>.999 for key,frames in [('dusk',range(420,570)),('night',range(630,780))]
              for i in frames),'Udon sunset and night transitions completed')
    # Separate wall-clock samples. Use the same rectangle for both frames.
    for name,frame,x,y,w,h in [('Station',18,1110,71,184,194),('Pier',170,775,120,220,240),
                              ('Sunset',430,455,110,320,245),('Night',650,362,426,305,189)]:
        first=sample(movie,frame,a.ffmpeg)
        second=sample(movie,frame+90,a.ffmpeg)
        crop=first[y:y+h:3,x:x+w:3]
        def offset(dx,dy):
            return float(np.abs(second[y+dy:y+h+dy:3,x+dx:x+w+dx:3]-crop).mean())
        still=offset(0,0)
        loss,dx,dy=min((offset(i,j),i,j) for i in range(-48,69) for j in range(-14,15))
        check(4<=dx<=50 and abs(dy)<12 and loss<.98*still,
              f'{name} / frames {frame}-{frame+90} / apparent translation ({dx},{dy}) px / luma error {still:.3f} -> {loss:.3f}')
    report.append('Failed checks: 0')
    (path/'Playback.txt').write_text('\n'.join(report)+'\n',encoding='utf8')
    print(*report,sep='\n')

if __name__=='__main__':run()
