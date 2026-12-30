"""Inspect the two local SDK bundles without starting Unity or uploading anything.
Requires Python 3.10+ and UnityPy 1.25.2. Run after NagiCheck on each platform.
"""
import hashlib
import sys
import json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Work/Inspect'))
import UnityPy
from UnityPy.enums import BuildTarget, ShaderCompilerPlatform, TextureFormat

REPORT = []
SCENE = 'Assets/Nagi/Natsunagi.unity'


def check(ok, message):
    if not ok:
        raise ValueError(message)
    REPORT.append('PASS   ' + message)


def inspect(os, platform, compiler, stereo):
    folder = ROOT / 'Builds' / os
    data = (folder / 'Natsunagi.vrcw').read_bytes()
    stamp = (folder / 'Build.txt').read_text(encoding='utf-8-sig').splitlines()
    REPORT.append(f'\n{os} / {len(data):,} bytes')
    check('SHA256 ' + hashlib.sha256(data).hexdigest().upper() in stamp, 'SHA-256 matches the SDK export')
    env = UnityPy.load(data)
    entries = defaultdict(list)
    scripts = defaultdict(list)
    for obj in env.objects:
        entries[obj.type.name].append(obj)
        if obj.type.name == 'MonoBehaviour':
            behaviour = obj.read()
            scripts[behaviour.m_Script.deref().read().m_ClassName].append(behaviour)
    targets = {obj.assets_file._m_target_platform for obj in env.objects}
    check(targets == {platform}, 'All serialized files target ' + BuildTarget(platform).name)
    bundle, = entries['AssetBundle']
    check([name for name, asset in bundle.read().m_Container] == [SCENE], 'One world scene: ' + SCENE)
    descriptor, = scripts['VRCSceneDescriptor']
    pipeline, = scripts['PipelineManager']
    check(not pipeline.blueprintId and len(descriptor.spawns) == 1 and descriptor.capacity == 12,
          'Unpublished scene, one spawn, capacity 12')
    plan = json.loads((ROOT/'Natsunagi/Assets/Nagi/Editor/Plan.json').read_text(encoding='utf-8-sig'))
    report = (ROOT/'QA'/('Scene-'+BuildTarget(platform).name+'.txt')).read_text(encoding='utf-8-sig')
    count = int(re.search(r'([0-9]+) game objects',report)[1])
    boxes = len(plan['solid'])+len(plan['seats'])+len(plan['buttons'])+len(plan['pickups'])+2+1+len(plan['leaves'])+len(plan['seals'])+2
    check(len(entries['GameObject']) == count and len(entries['BoxCollider']) == boxes,
          f'{count} objects and {boxes} box colliders match the assembled world')
    check(len(scripts['VRCStation']) == len(plan['seats']) == 27 and all(s.seated for s in scripts['VRCStation']),
          '27 seats')
    names = lambda typename: {item.m_GameObject.deref().read().m_Name for item in scripts[typename]}
    check(names('VRCObjectSync')=={s['n'] for s in plan['pickups']} and
          names('VRCPickup')==names('VRCObjectSync') | {plan['passport']['n']} and
          len(entries['Rigidbody']) == 6, 'Exactly five synced props and a separate local reading copy')
    guide, = [b for b in scripts['VRCPickup'] if b.m_GameObject.deref().read().m_Name == plan['passport']['n']]
    check(guide.ExactGrip.m_PathID and guide.UseText and guide.pickupable, 'The guide retains its grip transform, use text and pickup flag')
    mirror, = scripts['VRCMirrorReflection']
    check(not mirror.m_GameObject.deref().read().m_IsActive and mirror.mirrorResolution == 1024,
          'Mirror initially off, resolution 1024')
    interactions = scripts['UdonBehaviour']
    check(len(interactions) == 27 + 12 + 3 + 2 + 2 + 1 + 1 + 5 + 1 and all(len(item.serializedProgramAsset.deref().read().serializedProgramCompressedBytes)
                                          for item in interactions),
          '54 Udon behaviours (including the guide, stamps, liquids, cat and bell) resolve to compiled programs')
    by_name = {b.m_GameObject.deref().read().m_Name: b for b in interactions}
    panels = [b for n, b in by_name.items() if n.startswith(('Lobby · ', 'Bedside · '))]
    check(len(panels) == 12 and len({b.serializedProgramAsset.m_PathID for b in panels}) == 1
          and all(b.serializedPublicVariablesBytesString for b in panels),
          'Twelve buttons linked to the settings program with serialized bindings')
    for labels, message in [
        ([s['n'] for s in plan['seals']], 'Four stamp pads'),
        (['Hold Summer walk'], 'Personal walk book'),
        (['Page forward','Page back'], 'Table book'),
        (['Pet Mugi'], 'Cat'), (['Wish bell'], 'Garden bell'), (['18 Station time'], 'Clock')]:
        group = [by_name[k] for k in labels]
        check(len({b.serializedProgramAsset.m_PathID for b in group})==1 and
              all(b.serializedPublicVariablesBytesString for b in group), message+' compiled with serialized bindings')
    tea = [b for b in interactions if b.m_GameObject.deref().read().m_Name=='Liquid']
    check(len(tea)==2 and all(b.serializedPublicVariablesBytesString for b in tea),
          'Two instances of the tea oscillator')
    ids = sorted((entry.ID, entry.gameObject.deref().read().m_Name) for entry in descriptor.NetworkIDs)
    table = (ROOT / 'QA' / ('Network-' + BuildTarget(platform).name + '.txt')).read_text(encoding='utf-8-sig')
    check(len(ids) == len({i for i, n in ids}) == 57 and [f'{i} {n}' for i, n in ids] == table.splitlines(),
          '57 unique network IDs exactly match the Unity report')
    triangles = 0
    for obj in entries['MeshFilter']:
        f = obj.read()
        if f.m_Mesh.m_PathID == 10210 and f.m_GameObject.deref().read().m_Name == 'VRCMirror':
            triangles += 2  # Unity's built-in Quad
        else:
            triangles += sum(s.indexCount // 3 for s in f.m_Mesh.deref().read().m_SubMeshes)
    mesh_count = len(entries['MeshFilter'])
    check(mesh_count==len(entries['MeshRenderer']) and triangles==int(re.search(r'(\d+) triangles',report)[1]),
          f'{mesh_count} mesh filters / {triangles:,} triangles including mirror match the scene')
    check(len(entries['Material']) == int(re.search(r'(\d+) valid materials',report)[1]) and len(entries['Shader']) == 13
          and all(o.read().m_Shader.deref().type.name == 'Shader' for o in entries['Material']),
          'All scene materials resolve to one of 13 compiled shaders')
    for o in entries['Shader']:
        shader = o.read_typetree()
        program = shader['m_ParsedForm']
        variants = [group for sub in program['m_SubShaders'] for p in sub['m_Passes']
                    for group in p['progVertex']['m_PlayerSubPrograms']]
        keywords = {program['m_KeywordNames'][index] for group in variants
                    for variant in group for index in variant['m_KeywordIndices']}
        check(compiler in shader['platforms'] and shader['compressedBlob'] and stereo in keywords,
              program['m_Name'] + ' / ' + ShaderCompilerPlatform(compiler).name.removeprefix('kShaderCompPlatform')
              + ' / compiled ' + stereo + ' vertex variant')
    textures = {o.read().m_Name: o.read() for o in entries['Texture2D']}
    formats = Counter(TextureFormat(t.m_TextureFormat).name for t in textures.values())
    sizes = 4096 if os == 'Windows' else 2048
    texture_specs = re.findall(r'^([A-Za-z]+): (\d+) x (\d+) (\S+)$',report,re.M)
    check(len(texture_specs)==17 and {s[0] for s in texture_specs}==set(textures),
          'All 17 texture atlases accounted for')
    check(all((textures[n].m_Width,textures[n].m_Height)==(int(w),int(h)) for n,w,h,fmt in texture_specs),
          'All texture sizes agree with target imports')
    check(all(k=='BC7' if os=='Windows' else k.startswith('ASTC_') for k in formats)
          and textures['Baked'].m_Width == textures['Baked'].m_Height == sizes,
          f'Light atlas {sizes} x {sizes}, texture formats {dict(formats)}')
    check(len(entries['AudioSource']) == 11 and {o.read().m_Name for o in entries['AudioClip']} ==
          {'Foam','Furin','Porcelain','Paper','Purr','GlassTap','Stamp'}, '11 sources share seven original sound effects')
    culling,=entries['OcclusionCullingData']
    check(len(culling.read_typetree()['m_PVSData'])>1000,'Baked occlusion data present and nonempty')
    groups=[o.read_typetree() for o in entries['LODGroup']]
    renderers={o.path_id for o in entries['MeshRenderer']}
    check(len(groups)==30 and all(g['m_Enabled'] and len(g['m_LODs'])==2 and
          g['m_LODs'][0]['screenRelativeHeight']>g['m_LODs'][1]['screenRelativeHeight'] and
          all(len(t['renderers'])==1 and t['renderers'][0]['renderer']['m_PathID'] in renderers
              for t in g['m_LODs']) for g in groups),'30 two-level LOD groups with working high and distant renderer references')
    check(len(entries['Light'])==1 and not entries['Camera'],'One light and no capture cameras')
    check(len(scripts['SerializedUdonProgramAsset'])==12 and
          not any(key.startswith('Nagi') for key in scripts),'Compiled programs only, no editor test components')
    return ids


if __name__ == '__main__':
    REPORT.append('NATSUNAGI  /  On-disk VRChat world bundle inspection  /  UnityPy 1.25.2')
    pc = inspect('Windows', 19, 4, 'STEREO_INSTANCING_ON')
    quest = inspect('Android', 13, 9, 'STEREO_MULTIVIEW_ON')
    check(pc == quest, 'The two exported bundles have identical network ID to object name mappings')
    REPORT.append('\nThese are file checks. No headset performance or multiplayer test is inferred.')
    REPORT.append('Checks failed: 0')
    (ROOT / 'QA/BundleAudit.txt').write_text('\n'.join(REPORT) + '\n', encoding='utf-8')
    print(sum(line.startswith('PASS') for line in REPORT), 'bundle checks passed')
