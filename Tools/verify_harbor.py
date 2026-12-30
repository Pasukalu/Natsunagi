import sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
import UnityPy
from collections import Counter
env=UnityPy.load(str(Path(sys.argv[1]).resolve()))
objs=list(env.objects)
names={o.path_id:o.read().m_Name for o in objs if o.type.name=="GameObject"}
def owner(r):
    return names.get(r.m_GameObject.m_PathID,'')
counts=Counter()
for o in objs:
    if o.type.name=="BoxCollider":
        c=o.read()
        if c.m_Enabled and not c.m_IsTrigger:counts[owner(c)]+=1
for name in ("Net steps upper","Net steps turn","Net steps lower","Summer Maru deck","Summer Maru gangway","Beacon pavement","Boarding rail","Quay gate","Harbour sea floor"):
    assert counts[name]>0,(name,counts[name])
print('Verified collision for stairs, beacon, quay gates, sea floor, gangway and deck.')
seen=set()
for o in objs:
    if o.type.name=="MonoBehaviour":
        r=o.read()
        if not owner(r).endswith(' portrait'): continue
        assert r.m_ReflectLayers.m_Bits==262656
        assert r.m_Enabled and r.customShader.m_PathID and r.customClearColor.a==0
        seen.add(owner(r))
assert len(seen)==3,seen
print("Verified all 3 surfaces reference the player and reflection layers.")
casters=[]
for o in objs:
    if o.type.name!='Shader':continue
    p=o.read_typetree()['m_ParsedForm']
    if p['m_Name'] not in ['Natsunagi/'+q for q in ('Enamel','Roji','Seabed','After Rain')]:continue
    keys=p['m_KeywordNames']
    variants=[{keys[k] for k in v['m_KeywordIndices']} for sub in p['m_SubShaders'] for a in sub['m_Passes'] for g in a['progFragment']['m_PlayerSubPrograms'] for v in g]
    assert any('SHADOWS_SCREEN' in keys for keys in variants),p['m_Name']
    assert any({'SHADOWS_SCREEN','STEREO_INSTANCING_ON'}<=k for k in variants),p['m_Name']
    casters.append(p['m_Name'])
assert len(casters)==4
sea=next(o.read() for o in objs if o.type.name=='MeshRenderer' and owner(o.read())=='Sea')
assert not sea.m_ReceiveShadows and not sea.m_CastShadows
surface=sea.m_Materials[0].deref().read().m_Shader.deref().read_typetree()['m_ParsedForm']
assert surface['m_Name']=='Natsunagi/Inland Sea' and 'SHADOWS_SCREEN' not in surface['m_KeywordNames']
print('Verified open water has no shadow reception, while the tidal reflection remains.')
print('Verified PC VR shadow receiver variants:',', '.join(casters))


