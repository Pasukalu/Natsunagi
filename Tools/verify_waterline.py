from PIL import Image
import numpy as np
from pathlib import Path
r=Path("QA/Waterline")
def pix(folder,name):
 return np.asarray(Image.open(r/folder/(name+".png")).convert("RGB"),dtype=np.float32)
preview=Image.new('RGB',(3*325,2*328),'#102535')
for place in ['East','South']:
 for test in ['Night','Day','Low','Overhead','Left','Right','OffAxis']:
  name=place+test
  base=pix("Before",name+'Off')
  ref=pix("After",name+'Off')
  before=np.abs(pix('Before',name)-base).sum(2)
  after=np.abs(pix('After',name)-ref).sum(2)
  legs=(base.min(2)>140)&(before>12)
  ratio=after.sum()/max(1,before.sum())
  loss=after[legs].sum()/max(1,before[legs].sum())
  assert before.sum()>100000 and after.max()>30 and legs.sum()>100 and np.mean(abs(ref-base))<.2,name
  assert .08<ratio<(.65 if test=='Low' else .4) and loss<(.36 if test=='OffAxis' else .16),name
  if place=='East' and test in ['Night','Day','Low']:
   for row,folder in enumerate(['Before','After']):
    image=Image.open(r/folder/(name+'.png')).convert('RGB')
    image=image.crop((290,97,670,481)).resize((322,325),Image.Resampling.LANCZOS)
    preview.paste(image,(['Day','Night','Low'].index(test)*325,row*328))
  print("PASS",name,round(after.sum()/max(1,before.sum()),3),int(legs.sum()),round(after[legs].sum()/max(1,before[legs].sum()),3),int(after.max()),np.mean(abs(ref-base)).round(4))

preview.save(r/'Compare.jpg',quality=96)
print('14 paired views, same-frame off controls. Columns: total reflected RGB ratio, overlap pixels, overlap RGB ratio, peak RGB difference, off-control MAE.')
print('Failed checks: 0')