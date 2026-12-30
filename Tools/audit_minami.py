"""Offline readback of the Natsunagi PC release. No Unity process or VRChat login.

Python 3.10+ with UnityPy==1.25.2 (including its lz4 dependency).
Run after Assemble, Distance, Occlusion, Check and Build in the same export.

    python Tools/audit_minami.py
    python Tools/audit_minami.py --root E:/Restored/Nagi --deps E:/PythonPackages
    python Tools/audit_minami.py --bundle E:/Build/Natsunagi.vrcw --report -

By default the project root is the parent of Tools. A local Work/Inspect or
--deps folder can supply preinstalled Python packages on an offline machine.
The audit reads the .vrcw, its sibling Build.txt, the Unity scene, Plan.json,
runtime assets, shader sources, and QA/Scene- and Network-StandaloneWindows64.txt.
The exit code is nonzero on mismatch, unreadable input or missing dependencies.
"""

import argparse
import ast
import base64
import gzip
import hashlib
import json
import math
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TARGET = "StandaloneWindows64"
SCENE = "Assets/Nagi/Natsunagi.unity"
# Pre-cinema IDs 10..147, sorted by number, one "ID name" pair per line.
# No BOM, LF separators, no terminal newline. This independent reference
# catches accidental renumbering even if a new Unity report agrees with it.
REEF_NETWORK_SHA256 = "bcb355ba271576b30efcecbd49fb3107035f60872ca2fd3a6ae88b20e856dd7a"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def match(pattern, text):
    hit = re.search(pattern, text, re.MULTILINE)
    if hit is None:
        raise ValueError("Missing source field " + pattern)
    return hit[1]


def single(items, label):
    if len(items) != 1:
        raise ValueError(f"Expected one {label}, found {len(items)}")
    return items[0]


def owner(component):
    return component.m_GameObject.deref().read().m_Name


def near(vector, xyz):
    return math.dist((vector.x, vector.y, vector.z), xyz) < 0.001


def asset_guid(path):
    return match(r"^guid: (\w+)$", read(path))


def unity_name(block):
    name = match(r"^  m_Name: (.*)$", block)
    # Unity escapes Japanese characters as \uNNNN and the centre dot as \xB7.
    return ast.literal_eval(name) if name.startswith('"') else name


def source_index(folder):
    """Read just the records written by this project's text-mode Unity scene.

    Unity remaps file IDs and reorders public variables when building. Compare
    stable keys (program GUID, owner, component type, asset/owner name) instead.
    Repeated owners such as 'Liquid' stay distinct via the reference multiset.
    """
    scene = read(folder / "Natsunagi.unity")
    parts = re.split(r"^--- !u!\d+ &(-?\d+)\n(\w+):\n", scene, flags=re.M)
    records = list(zip(parts[1::3], parts[2::3], parts[3::3]))
    objects, components, assets = {}, {}, {}
    for uid, kind, block in records:
        if kind == "GameObject":
            objects[uid] = (unity_name(block), int(match(r"^  m_Layer: (\d+)", block)),
                            int(match(r"^  m_IsActive: ([01])", block)))
            components[uid] = (kind, uid)
        else:
            parent = re.search(r"^  m_GameObject: \{fileID: (-?\d+)", block, re.M)
            if parent:
                components[uid] = (kind, parent[1])
    for ext, kind in (("mat", "Material"), ("wav", "AudioClip"),
                      ("renderTexture", "RenderTexture"), ("png", "Texture2D")):
        for path in folder.rglob(f"*.{ext}.meta"):
            assets[asset_guid(path)] = (kind, path.name.removesuffix(f".{ext}.meta"))

    bindings = Counter()
    for uid, kind, block in records:
        if kind != "MonoBehaviour" or "\n  programSource:" not in block:
            continue
        guid = match(r"^  programSource: \{fileID: \d+, guid: (\w+)", block)
        refs = []
        variables = block.split("\n  publicVariablesUnityEngineObjects:", 1)[1]
        for fid, asset in re.findall(r"^  - \{fileID: (-?\d+)(?:, guid: (\w+))?", variables, re.M):
            if asset:
                refs.append(assets[asset])
            else:
                ref_type, go = components[fid]
                refs.append((ref_type, objects[go][0]))
        bindings[objects[components[uid][1]][0], guid, tuple(sorted(refs))] += 1
    return (Counter(k for _, k, _ in records), Counter(objects.values()), bindings,
            int(match(r"^  capacity: (\d+)", scene)))


def binding_key(pointer):
    obj = pointer.deref()
    if not obj:
        raise ValueError("Unresolved Udon object reference")
    kind = obj.type.name
    value = obj.read()
    name = owner(value) if hasattr(value, "m_GameObject") else value.m_Name
    return kind, name


def variable(behaviour, key, fmt="i"):
    """Read one fixed-width scalar from this SDK's binary public variable table.

    Field names are length-prefixed UTF-16. The SDK reorders table entries, so
    locate the key and its named Value locally rather than using fixed offsets.
    """
    def token(s):
        return b"\x01" + struct.pack("<I", len(s)) + s.encode("utf-16le")

    raw = base64.b64decode(behaviour.serializedPublicVariablesBytesString, validate=True)
    start = raw.find(token(key))
    label = token("Value")
    value = raw.find(label, start, start + 160)
    if start < 0 or value < 0:
        raise ValueError(f"Missing binary field {key} on {owner(behaviour)}")
    return struct.unpack_from("<" + fmt, raw, value + len(label))[0]


def planned_vectors(behaviour, vectors):
    # In the 3.10.7 binary table Vector4s contain four unnamed float32s
    # (tag 0x20). Check their actual values and sequence in the exported Udon.
    raw = base64.b64decode(behaviour.serializedPublicVariablesBytesString, validate=True)
    offset = 0
    for vector in vectors:
        record = b"".join(b"\x20" + struct.pack("<f", v) for v in vector)
        location = raw.find(record, offset)
        if location < 0:
            return False
        offset = location + len(record)
    return offset > 0


def stereo_variants(tree):
    """Follow the 2022.3 subprogram indices into the D3D11 compressed segments."""
    from lz4.block import decompress
    from UnityPy.enums import ShaderCompilerPlatform, ShaderGpuProgramType

    d3d = tree["platforms"].index(ShaderCompilerPlatform.kShaderCompPlatformD3D11)
    blob = bytes(tree["compressedBlob"])
    chunks = [decompress(blob[pos:pos + size], uncompressed_size=out)
              for pos, size, out in zip(tree["offsets"][d3d], tree["compressedLengths"][d3d],
                                        tree["decompressedLengths"][d3d], strict=True)]
    parsed = tree["m_ParsedForm"]
    key = parsed["m_KeywordNames"].index("STEREO_INSTANCING_ON")
    allowed = (ShaderGpuProgramType.kShaderGpuProgramDX11VertexSM40,
               ShaderGpuProgramType.kShaderGpuProgramDX11VertexSM50)
    count = struct.unpack_from("<I", chunks[0])[0]
    checked = set()
    for sub in parsed["m_SubShaders"]:
        for shader_pass in sub["m_Passes"]:
            vertex = [v for group in shader_pass["progVertex"]["m_PlayerSubPrograms"]
                      for v in group if v["m_GpuProgramType"] in allowed]
            stereo = [v for v in vertex if key in v["m_KeywordIndices"]]
            if vertex and not stereo:
                raise ValueError("D3D11 vertex pass has no stereo variant")
            for v in stereo:
                idx = v["m_BlobIndex"]
                if not 0 <= idx < count:
                    raise ValueError("Invalid D3D11 program index")
                start, size, chunk = struct.unpack_from("<III", chunks[0], 4 + idx * 12)
                data = chunks[chunk][start:start + size]
                dxbc = data.find(b"DXBC")
                if (len(data) != size or dxbc < 0 or b"STEREO_INSTANCING_ON" not in data[:dxbc]
                        or struct.unpack_from("<I", data, 4)[0] != v["m_GpuProgramType"]
                        or not 32 <= struct.unpack_from("<I", data, dxbc + 24)[0] <= size - dxbc):
                    raise ValueError(f"Invalid D3D11 stereo vertex payload {idx}")
                checked.add(idx)
    return len(checked)


class Audit:
    def __init__(self, root, bundle):
        self.root, self.bundle = root, bundle
        self.project = root / "Natsunagi"
        self.folder = self.project / "Assets/Nagi"
        self.qa = root / "QA"
        self.has_cinema = (self.folder / "Runtime/NagiCinema.cs").is_file()
        self.lines = ["NATSUNAGI  /  Windows PC  /  independent SDK bundle readback"]
        self.entries = defaultdict(list)
        self.scripts = defaultdict(list)
        self.bound = defaultdict(list)
        self.failures = 0

    def check(self, ok, message, detail=""):
        self.lines.append(("PASS   " if ok else "FAIL   ") + message
                          + (f"  ({detail})" if not ok and detail else ""))
        if not ok:
            self.failures += 1

    def compare(self, actual, expected, message):
        if actual == expected:
            self.check(True, message)
            return
        if isinstance(actual, Counter):
            diff = f"missing {list((expected - actual).items())[:2]}, extra {list((actual - expected).items())[:2]}"
        elif isinstance(actual, set):
            diff = f"missing {expected - actual}, extra {actual - expected}"
        elif isinstance(actual, list):
            first = next((i for i, (a, b) in enumerate(zip(actual, expected)) if a != b),
                         min(len(actual), len(expected)))
            diff = f"row {first + 1} expected {expected[first:first+1]}, got {actual[first:first+1]}"
        else:
            diff = f"expected {expected}, got {actual}"
        self.check(False, message, diff[:420])

    def section(self, title, function):
        self.lines.extend(("", title))
        try:
            function()
            return True
        except Exception as exc:
            self.check(False, f"{title} could not finish", f"{type(exc).__name__}: {exc}")
            return False

    def load(self):
        import UnityPy
        from UnityPy.enums import BuildTarget

        data = self.bundle.read_bytes()
        digest = hashlib.sha256(data).hexdigest().upper()
        receipt = self.bundle.with_name("Build.txt")
        if self.bundle.resolve() in {(self.root/"Natsunagi.vrcw").resolve(), (self.root.parent/"Natsunagi.vrcw").resolve()}:
            receipt = self.project.parent/"Builds/Windows/Build.txt"
        stamp = read(receipt).splitlines()
        unity = match(r"^m_EditorVersion: (.+)$", read(self.project / "ProjectSettings/ProjectVersion.txt"))
        sdk = json.loads(read(self.project / "Packages/com.vrchat.worlds/package.json"))["version"]
        self.lines.extend((f"UnityPy {UnityPy.__version__} / Unity {unity} / VRChat Worlds SDK {sdk}",
                           f"Windows / {len(data):,} bytes", "SHA256 " + digest))
        self.check("SHA256 " + digest in stamp and f"{self.bundle.name}   {len(data)} bytes" in stamp,
                   "File size and SHA-256 match the sibling Build.txt")
        self.check({f"VRChat Worlds SDK {sdk}", f"Unity {unity}", f"BuildTarget {TARGET}", f"Scene {SCENE}"}
                   <= set(stamp), "Export target, source scene, Unity and SDK versions match the project")
        self.plan = json.loads(read(self.folder / "Editor/Plan.json"))
        self.report = read(self.qa / f"Scene-{TARGET}.txt")
        self.check(f"/   {TARGET}   /   {unity}" in self.report and "FAIL" not in self.report
                   and self.report.rstrip().endswith("Checks failed: 0"), "Unity scene report passed on Windows")
        self.counts, self.objects, self.bindings, self.capacity = source_index(self.folder)
        env = UnityPy.load(data)
        targets, versions = set(), set()
        for o in env.objects:
            self.entries[o.type.name].append(o)
            targets.add(o.assets_file._m_target_platform)
            versions.add(o.assets_file.unity_version)
            if o.type.name == "MonoBehaviour":
                value = o.read()
                self.scripts[value.m_Script.deref().read().m_ClassName].append(value)
        self.compare(targets, {BuildTarget.StandaloneWindows64}, "All serialized files target StandaloneWindows64")
        self.compare(versions, {unity}, "Serialized files identify the project's Unity version")
        container = single(self.entries["AssetBundle"], "asset bundle").read()
        self.compare([path for path, _ in container.m_Container], [SCENE], f"One scene, {SCENE}")
        self.desc = single(self.scripts["VRCSceneDescriptor"], "scene descriptor")
        self.boxes = defaultdict(list)
        for o in self.entries["BoxCollider"]:
            box = o.read()
            self.boxes[box.m_GameObject.m_PathID].append(box)
        self.transforms = {}
        for o in self.entries["Transform"]:
            t = o.read()
            self.transforms[t.m_GameObject.m_PathID] = t

    def world(self):
        d = self.desc
        pipeline = single(self.scripts["PipelineManager"], "pipeline manager")
        self.check(not pipeline.blueprintId and pipeline.m_GameObject.m_PathID == d.m_GameObject.m_PathID
                   and self.capacity == d.capacity > 0, f"Empty blueprint ID and capacity {self.capacity}")
        spawn = single(d.spawns, "spawn").deref().read()
        self.check(not spawn.m_Father.m_PathID and near(spawn.m_LocalPosition, self.plan["spawn"]["p"]),
                   "World-space spawn matches the island plan within 1 mm")
        inventory = Counter((go.m_Name, go.m_Layer, int(go.m_IsActive))
                            for go in (o.read() for o in self.entries["GameObject"]))
        if self.has_cinema:
            self.check(inventory[("Cinema controls", 8, 0)] == 1,
                       "Cinema controls start hidden on the world interaction layer")
        total = int(match(r"(\d+) game objects", self.report))
        self.compare(sum(inventory.values()), total, f"{total} scene objects in Unity and bundle")
        self.compare(inventory, self.objects, "Object names, layers and initial active flags match the source scene")
        for kind in ("Transform", "RectTransform", "Canvas", "CanvasRenderer", "BoxCollider", "Rigidbody", "Camera", "Light", "AudioSource",
                     "MeshFilter", "MeshRenderer", "LODGroup", "OcclusionArea"):
            self.compare(len(self.entries[kind]), self.counts[kind], f"{kind} count matches scene ({self.counts[kind]})")
        self.check(not any(x.startswith("Nagi") for x in self.scripts),
                   "No project editor probes or UdonSharp proxies in the exported world")
        solids = Counter(s["n"] for s in self.plan["solid"])
        actual = Counter(owner(b) for boxes in self.boxes.values() for b in boxes
                         if b.m_Enabled and not b.m_IsTrigger and b.m_GameObject.deref().read().m_Layer == 11)
        doors = {s["n"] for s in self.plan["craft"] if s["index"] == 0}
        solids["Door panel"] = len(doors)
        self.compare(actual, solids, f"{solids.total()} enabled environment colliders including moving workshop doors")
        panels = [b for boxes in self.boxes.values() for b in boxes if owner(b) == "Door panel"]
        parents = []
        for b in panels:
            t = self.transforms[b.m_GameObject.m_PathID]
            part = t.m_Father.deref().read()
            door = part.m_Father.deref().read()
            parents.append(owner(door))
            self.check(b.m_Enabled and not b.m_IsTrigger and near(b.m_Size,(1.21,1.99,.083))
                       and near(t.m_LocalPosition,(0,0,0)) and owner(part) == "Craft " + owner(door),
                       f"{owner(door)} has a fitted solid panel attached to its sliding mesh")
        self.compare(Counter(parents), Counter(doors), "One moving panel per workshop door")
        for label in ("Deep water limit", "Shallows divider"):
            chain = [s for s in self.plan["solid"] if s["n"] == label]
            pieces = [b for boxes in self.boxes.values() for b in boxes if owner(b)==label]
            endpoints = []
            for s in chain:
                x,y,z = s["p"]
                length,h,width = s["d"]
                theta = math.radians(s["y"])
                b = single([b for b in pieces if near(self.transforms[b.m_GameObject.m_PathID].m_LocalPosition,s["p"])], label)
                tr = self.transforms[b.m_GameObject.m_PathID]
                r = tr.m_LocalRotation
                if not (b.m_Enabled and not b.m_IsTrigger and near(b.m_Size,s["d"]) and near(b.m_Center,(0,0,0))
                        and near(tr.m_LocalScale,(1,1,1)) and b.m_GameObject.deref().read().m_Layer==11
                        and abs(r.w*math.cos(theta/2)+r.y*math.sin(theta/2))>.999999
                        and y-h/2 < -2.3 and y+h/2 > 8.5 and width>=.13):
                    raise ValueError(f"{label} at {x,z} does not match solid coast specification")
                endpoints.append([(x+u*math.cos(theta),z-u*math.sin(theta)) for u in (-length/2+.064,length/2-.064)])
            self.check(len(pieces)==len(chain)>2 and all(math.dist(pair[1],endpoints[(i+1)%len(chain)][0])<.001
                       for i,pair in enumerate(endpoints)),f"{len(chain)} {label} panels overlap at all joints, including the closing joint")

    def network(self):
        rows = self.desc.NetworkIDs
        ids = sorted((r.ID, r.gameObject.deref().read().m_Name) for r in rows)
        table = read(self.qa / f"Network-{TARGET}.txt").splitlines()
        self.check(rows and len({r.ID for r in rows}) == len({r.gameObject.m_PathID for r in rows}) == len(rows),
                   f"{len(rows)} unique network IDs on distinct scene objects")
        self.compare([f"{uid} {name}" for uid, name in ids], table, "Every network ID and name matches Unity")
        if self.has_cinema:
            old = [f"{uid} {name}" for uid, name in ids if 10 <= uid <= 147]
            self.check(len(old)==138 and hashlib.sha256("\n".join(old).encode("utf-8")).hexdigest()==REEF_NETWORK_SHA256,
                       "All 138 pre-cinema ID/name pairs preserved")
            self.check([(uid, name) for uid, name in ids if not 10 <= uid <= 147] == [(148, "Nagi Cinema")],
                       "The cinema is the only additional network object, ID 148")
        registered = Counter((row.gameObject.m_PathID, name.split(".")[-1])
                             for row in rows for name in row.SerializedTypeNames)
        present = Counter((b.m_GameObject.m_PathID, cls) for cls in ("VRCPickup", "VRCObjectSync", "UdonBehaviour")
                          for b in self.scripts[cls])
        self.compare(registered, present, "Descriptor covers every pickup, object sync and Udon component exactly once")

    def programs(self):
        named = {asset_guid(p): p.name.removesuffix(".asset.meta")
                 for p in (self.folder / "Runtime").glob("Nagi*.asset.meta")}
        compiled = self.scripts["SerializedUdonProgramAsset"]
        programs = {p.m_Name for p in compiled}
        bound = Counter()
        total_refs = 0
        for b in self.scripts["UdonBehaviour"]:
            guid = b.serializedProgramAsset.deref().read().m_Name
            if not b.m_Enabled or not base64.b64decode(b.serializedPublicVariablesBytesString, validate=True):
                raise ValueError(f"Disabled or missing public variable table on {owner(b)}")
            refs = tuple(sorted(binding_key(p) for p in b.publicVariablesUnityEngineObjects))
            bound[owner(b), guid, refs] += 1
            total_refs += len(refs)
            self.bound[named.get(guid, guid)].append(b)
        self.compare(bound, self.bindings,
                     f"{bound.total()} Udon owners/program GUIDs and {total_refs} public object references match source")
        self.compare(programs, {key[1] for key in self.bindings}, f"{len(compiled)} compiled program GUIDs match scene")
        self.check(len(programs) == len(compiled) and named.keys() <= programs,
                   "All project Udon assets are bound, with no duplicate compiled programs")
        for p in compiled:
            asset = self.project / "Assets/SerializedUdonPrograms" / (p.m_Name + ".asset")
            source = bytes.fromhex(match(r"^  serializedProgramCompressedBytes: (\w+)$", read(asset)))
            actual = bytes(p.serializedProgramCompressedBytes)
            decoded = gzip.decompress(actual)
            if not decoded or decoded != gzip.decompress(source):
                raise ValueError(f"Program payload mismatch on {named.get(p.m_Name, p.m_Name)}")
        self.check(bool(compiled), "Every compiled Udon payload decompresses and matches the project bytes")
        self.lines.append("Project Udon counts   " + ", ".join(f"{name} {len(self.bound[name])}"
                          for name in sorted(named.values())))

    @staticmethod
    def links(behaviour, kind):
        return [name for cls, name in map(binding_key, behaviour.publicVariablesUnityEngineObjects)
                if cls == kind]

    def trigger(self, behaviour):
        boxes = self.boxes[behaviour.m_GameObject.m_PathID]
        return (behaviour.proximity > 0 and behaviour.interactText
                and any(c.m_IsTrigger and c.m_Enabled for c in boxes))

    def seats(self):
        seats = self.scripts["VRCStation"]
        plan = {f"Seat {i:02}": row for i, row in enumerate(self.plan["seats"], 1)}
        self.compare(Counter(map(owner, seats)), Counter(plan.keys()), f"{len(plan)} planned seats")
        udon = {u.m_GameObject.m_PathID: u for u in self.scripts["UdonBehaviour"]}
        lagoons = self.plan.get("lagoons", [])
        water = Counter()
        for seat in seats:
            row = plan[owner(seat)]
            key = seat.m_GameObject.m_PathID
            t = self.transforms[key]
            enter = seat.stationEnterPlayerLocation.deref().read()
            leave = seat.stationExitPlayerLocation.deref().read()
            # In this generator all station roots have unit scale, one yaw
            # rotation and an identity parent. Rotate the exit into local space.
            dx, dy, dz = (a - b for a, b in zip(row["exit"], row["p"]))
            yaw = math.radians(row["y"])
            c, s = math.cos(yaw), math.sin(yaw)
            q = t.m_LocalRotation
            if not (seat.m_Enabled and seat.seated and not seat.disableStationExit and self.trigger(udon[key])
                    and near(t.m_LocalPosition, row["p"]) and near(t.m_LocalScale, (1, 1, 1))
                    and abs(q.y * math.sin(yaw/2) + q.w * math.cos(yaw/2)) > .999999
                    and near(enter.m_LocalPosition, (0, -.399, .342) if row["n"].endswith("Float") else (0, 0, 0))
                    and near(leave.m_LocalPosition, (c*dx - s*dz, dy, s*dx + c*dz))
                    and all(v.m_Father.deref().read().m_GameObject.m_PathID == key for v in (enter, leave))):
                raise ValueError(f"Station, trigger or exit mismatch on {owner(seat)}")
            if t.m_LocalPosition.y < -.5:
                for bay in lagoons:
                    x0, x1, z0, z1 = bay["d"]
                    a = math.radians(bay["y"])
                    c, s = math.cos(a), math.sin(a)
                    def inside(point):
                        x, z = point[0] - bay["p"][0], point[2] - bay["p"][2]
                        return x0 <= c*x - s*z <= x1 and z0 <= s*x + c*z <= z1
                    if inside(row["p"]) and inside(row["exit"]):
                        water[bay["n"]] += 1
                        break
                else:
                    raise ValueError(f"Seat or exit outside planned tide pool on {owner(seat)}")
        self.check(bool(seats), "Station triggers, orientations, entry and exit transforms match Plan.json")
        self.check(len(lagoons) >= 2 and all(water[bay["n"]] == 2 for bay in lagoons),
                   f"Two ring seats and exit points inside each tide pool ({dict(water)})")

    def stories(self):
        for kind, labels in (("NagiHanko", [s["n"] for s in self.plan["seals"]]),
                             ("NagiJournal", [s["n"] for s in self.plan["leaves"]]),
                             ("NagiMugi", ["Pet Mugi"]), ("NagiFurin", [self.plan["chime"]["n"]]+[s["n"] for s in self.plan["touchBells"]])):
            group = self.bound[kind]
            self.check(group and Counter(map(owner, group)) == Counter(labels) and all(map(self.trigger, group)),
                       f"{kind} controls with enabled triggers and prompts ({len(labels)})")
        guide = single(self.bound["NagiWalkbook"], "walking guide")
        name = self.plan["passport"]["n"]
        self.check(owner(guide) == name and all(name in self.links(b, "MonoBehaviour")
                   for b in self.bound["NagiHanko"]) and
                   set(map(owner, self.bound["NagiHanko"])) <= set(self.links(guide, "MonoBehaviour")),
                   "Personal guide and stamp presses link to each other")
        for kind, key, field in (("NagiJournal", "leaves", "direction"), ("NagiHanko", "seals", "index")):
            self.compare({owner(b): variable(b, field) for b in self.bound[kind]},
                         {s["n"]: s["index"] for s in self.plan[key]}, f"{kind} {field} values match the plan")
        teas = self.bound["NagiTea"]
        cups = {owner(self.transforms[b.m_GameObject.m_PathID].m_Father.deref().read()) for b in teas}
        liquids = [single(self.links(b, "Material"), "liquid surface") for b in teas]
        self.check(len(teas) == len(cups) == len(set(liquids)) == 4
                   and set(liquids) == {"Liquid " + n.removeprefix("Hold ") for n in cups},
                   "Four held cups have separate liquid materials and oscillator programs")
        hands = single(self.bound["NagiClock"], "station clock")
        self.compare(Counter(self.links(hands, "Transform")), Counter(s["n"] for s in self.plan["hands"]),
                     "Clocks at the station and the co-op have all planned hand transforms")

    def pickups(self):
        if "remote" not in self.plan:
            raise ValueError("This plan predates the portable panel and gravity-free release")
        plan = {s["n"]: s for s in self.plan["pickups"]}
        personal = {self.plan["remote"]["n"], self.plan["passport"]["n"]}
        cans = {s["index"]: n for n, s in plan.items() if "index" in s}
        holds, sync = self.scripts["VRCPickup"], self.scripts["VRCObjectSync"]
        self.compare(Counter(map(owner, holds)), Counter(plan.keys() | personal),
                     f"{len(holds)} pickups including the personal panel and walking guide")
        self.compare(Counter(map(owner, sync)), Counter(plan.keys()), f"{len(sync)} shared props have ObjectSync")
        self.compare(Counter(map(owner, self.bound["NagiDrink"])), Counter(plan.keys()),
                     "Release controller bound to each shared prop")
        self.check(sync and all(s.m_Enabled and s.ForceKinematicOnRemote and not s.AllowCollisionOwnershipTransfer
                                for s in sync), "Remote kinematic poses and no collision ownership transfer")
        rb = {x.m_GameObject.m_PathID: x for x in (o.read() for o in self.entries["Rigidbody"])}
        for p in holds:
            name, key = owner(p), p.m_GameObject.m_PathID
            body, boxes = rb[key], self.boxes[key]
            available = name not in cans.values() and name!="Hold Shirokuma"
            if not (p.m_Enabled and p.AutoHold == 3 and p.allowManipulationWhenEquipped and p.proximity > 0
                    and p.InteractionText and body.m_IsKinematic and not body.m_UseGravity and boxes
                    and bool(p.pickupable) == available and all(bool(c.m_Enabled) == available for c in boxes)):
                raise ValueError(f"Hold, release or availability mismatch on {name}")
            if name in personal and not (p.ExactGrip.deref().type.name == "Transform" and p.UseText):
                raise ValueError(f"No grip or use text on {name}")
        self.check(bool(holds), "Auto-hold, gravity-free initial poses, matching colliders and local grips")
        controls={owner(b):b for b in self.bound["NagiDrink"]}
        drinks=[b for b in controls.values() if 1<=variable(b,"kind")<=3]
        tableware={"Hold "+s for s in ("Shino","Asagi","Aoba","Hagi","Ruri","Seigaiha","Island mikan")}
        food={"Hold Strawberry parfait":4,"Hold Shirokuma":5,"Hold Hanami dango":4}
        self.compare({owner(b) for b in drinks}, plan.keys() - {"Hold Summer letter","Hold Goldfish fan","Hold Pillow Tide","Hold Pillow Plum"}-tableware-food.keys(),
                     "Beverages and shop props have separate behaviours")
        self.check(len(drinks)==10 and all(variable(controls[x],"kind")==0 for x in tableware),
                   "Six independent ceramics and the mikan are pickable props")
        self.check(all(variable(controls[k],"kind")==v and variable(controls[k],"portions")==(-3 if v==5 else 4)
                     for k,v in food.items()),"Parfait and dango full, shaved ice waits for the first batch")
        shared={"Hold Strawberry parfait","Hold Shirokuma","Hold Island mikan"}
        self.check(all(variable(controls[k],"returnDelay","f")==0 if k in shared else
                       variable(controls[k],"returnDelay","f")>0 for k in tableware|food.keys()),
                   "Three shared items stay on release, seven remaining shop items auto-return")
        self.compare({owner(b) for b in self.bound["NagiWorkshop"]},
                     {"Indigo door","Marine door","Noren","Helm","Pier bell","Indigo bath"},
                     "Doors, cloth, wheel and bell bindings")
        self.compare({owner(b):variable(b,"mode") for b in self.bound["NagiWorkshop"] if self.trigger(b)},
                     {s["n"]:s["index"] for s in self.plan["craft"]},"All workshop triggers have the intended mode and interaction text")
        ice=single(self.bound["NagiKori"],"ice machine")
        self.check(self.trigger(ice) and {"Kori spindle","Kori wheel","Kori block","Float Kori snow","Kori flakes","Kori flurry A","Kori flurry B"}<=set(self.links(ice,"Transform"))
          and {"Float Syrup 0","Float Syrup 1","Float Syrup 2"}<=set(self.links(ice,"GameObject"))
          and "Hold Shirokuma" in self.links(ice,"MonoBehaviour") and "Grinding ice" in self.links(ice,"AudioSource"),
          "Reachable shaver bound to the bowl, spindle, crank, three syrups, falling ice and sound")
        self.check({"Float Parfait "+str(k) for k in range(1,5)}<=set(self.links(controls["Hold Strawberry parfait"],"GameObject")),
                   "All four parfait layers linked to the held glass")
        self.check(all((variable(b, "kind") == 3) == (owner(b) in cans.values()) and
                       variable(b, "portions") == (-2 if owner(b) in cans.values() else 4) for b in drinks),
                   "Cans start inside the machine, tea and soda start full")
        self.check(drinks and all({"Sip", "Pour", "Tab", "Vend"} <= set(self.links(b, "AudioClip"))
                                  and "Sip" in self.links(b, "AudioSource") for b in drinks),
                   f"{len(drinks)} drinks linked to sip, refill, open and vending sounds")
        self.check(cans and all("Can" in self.links(b, "Transform")
                   and len([s for s in self.links(b, "GameObject") if s.startswith("Mark ")]) == 4
                   for b in drinks if owner(b) in cans.values()), f"{len(cans)} cans initially locked with fill marks")
        gestures = {owner(b): variable(b, "gesture") for b in self.bound["NagiDrink"] if variable(b,"gesture") != 0}
        self.compare(gestures,{"Hold Goldfish fan":2,"Hold Pillow Plum":1,"Hold Pillow Tide":1},
                     "Two cotton gestures and one hand fan with independent pickup controllers")
        controls = self.bound["NagiComfort"]
        self.compare({owner(b):variable(b,"mode") for b in controls if self.trigger(b)},
                     {s["n"]:s["index"] for s in self.plan["comfort"]},"Every curtain pull, lamp and feeder has an interaction trigger")
        self.check(any({"Carp","Pool"} <= set(self.links(b,"Material")) for b in controls),
                   "Fish and ripple materials bound to the same timed feeding event")
        letter=single([b for b in self.bound["NagiDrink"] if owner(b)=="Hold Summer letter"],"postcard")
        self.check(self.plan["slot"]["n"] in self.links(letter,"Transform") and "Stamp" in self.links(letter,"AudioClip"),
                   "Letter is bound to mailbox slot and confirmation sound")
        choices = {owner(b): b for b in self.bound["NagiChoice"]}
        fan = single(self.bound["NagiFan"], "fan motor")
        expected = {s["n"]: cans[s["index"]] for s in self.plan["selections"]}
        expected.update({s["n"]: owner(fan) for s in self.plan["fanKeys"]})
        self.check(choices.keys() == expected.keys() and all(self.trigger(choices[n])
                   and self.links(choices[n], "MonoBehaviour") == [dst] for n, dst in expected.items()),
                   f"{len(self.plan['selections'])} vending selectors and {len(self.plan['fanKeys'])} fan controls"
                   " each wired to their planned target")
        self.check(all(variable(choices[s["n"]], "speed") == s["index"] for s in self.plan["fanKeys"]),
                   "Fan speed and cycle values match their planned keys")

    def controls(self):
        remote = single(self.bound["NagiRemote"], "handset")
        panel = self.plan["remote"]["n"]
        mirrors = [v for v in self.scripts["VRCMirrorReflection"] if not owner(v).endswith(" portrait")]
        water = [v for v in self.scripts["VRCMirrorReflection"] if owner(v).endswith(" portrait")]
        self.check(len(water)==3 and set(map(owner,water))=={"Tide portrait","Rain portrait","Koi portrait"}
                   and all(not v.m_GameObject.deref().read().m_IsActive and v.mirrorResolution==1024
                   and v.maximumAntialiasing==2 and v.cameraClearFlags==2
                   and v.customClearColor.a==0 and v.customShader.m_PathID for v in water),
                   "Three Udon-controlled water planes, 1024 per eye, 2x AA, transparent background and custom shading")
        self.check(owner(remote) == panel and len(mirrors) == 2 and len(set(map(owner, mirrors))) == 2
                   and set(map(owner, mirrors)) <= set(self.links(remote, "GameObject"))
                   and all(not m.m_GameObject.deref().read().m_IsActive and m.mirrorResolution == 0
                           and m.maximumAntialiasing == 8 for m in mirrors),
                   "Personal panel linked to two initially off mirrors, Auto resolution and 8x MSAA ceiling")
        buttons, docks = self.bound["NagiSwitch"], self.bound["NagiDock"]
        self.check(len(buttons) == len(self.plan["buttons"]) and all(self.trigger(b)
                   and owner(self.transforms[b.m_GameObject.m_PathID].m_Father.deref().read()) == panel
                   and panel in self.links(b, "MonoBehaviour") for b in buttons),
                   f"{len(buttons)} active button triggers parented to the single movable panel")
        self.compare(Counter(variable(b, "mode") for b in buttons),
                     Counter(s["index"] for s in self.plan["buttons"]), "Every planned panel mode is present")
        self.check({variable(b, "mode") for b in buttons if variable(b, "state", "?")} == {1, 4, 6},
                   "Day, waves and local music selected on entry")
        music=single([b for b in buttons if variable(b,"mode")==6],"music switch")
        self.check("SummerLetters" in self.links(music,"AudioSource") and
                   "LED6" in self.links(music,"GameObject") and
                   all("SummerLetters" not in self.links(b,"AudioSource") for b in buttons if b is not music),
                   "Dedicated BGM key drives its own LED and is the only switch bound to the score")
        self.check(Counter(map(owner, docks)) == Counter(x["n"] for x in self.plan["docks"])
                   and all(self.trigger(b) and panel in self.links(b, "MonoBehaviour") for b in docks),
                   f"{len(docks)} recall controls reference the same panel")
        wiper = single(self.bound["NagiWiper"], "cab wiper")
        self.check(self.trigger(wiper) and len(set(self.links(wiper, "Transform"))) == 4
                   and "Wiper" in self.links(wiper, "AudioSource"), "Cab wiper trigger, arms, blades and motor audio")
        shore = single(self.bound["NagiShore"], "wading controller")
        self.check({"Tide portrait","Rain portrait","Koi portrait"} <= set(self.links(shore,"GameObject")),
            "Shore program connected to all three surfaces")
        self.check("Sea" in self.links(shore, "Material") and "Wade" in self.links(shore, "AudioSource"),
                   "Wading controller linked to sea material and local water audio")
        self.compare(self.links(shore,"AudioClip"),["Wade","Wade2","Wade3","Wade4","Wade5","Wade6"],
                     "Six distinct footfalls in the controller's alternating left/right banks")
        viewer = single(self.bound["NagiViewer"], "viewfinder")
        cam = single(self.entries["Camera"], "viewfinder camera").read()
        target = cam.m_TargetTexture.deref().read()
        screen = single([p for p in viewer.publicVariablesUnityEngineObjects
                         if binding_key(p) == ("GameObject", "Optical screen")], "optical screen")
        mat = single([m for m in (x.read() for x in self.entries["Material"])
                      if m.m_Name == "Viewer"], "viewfinder material")
        tex = dict(mat.m_SavedProperties.m_TexEnvs)["_MainTex"].m_Texture
        self.check(self.trigger(viewer) and self.links(viewer, "Camera") == [owner(cam)] and not cam.m_Enabled
                   and not screen.deref().read().m_IsActive and cam.m_TargetTexture.deref().type.name == "RenderTexture"
                   and tex.deref().path_id == cam.m_TargetTexture.deref().path_id
                   and target.m_Width > 0 and target.m_Height > 0,
                   f"Idle viewfinder camera and screen share a {target.m_Width} x {target.m_Height} render target")

    def hanabi(self):
        self.check("Natsunagi/Hanabi" in self.shader_names, "Sea fireworks shader present in the PC bundle")
        show = single(self.bound["NagiHanabi"], "fireworks controller")
        timing = self.plan["festival"]
        shells = self.plan["shells"]
        duration = variable(show, "duration", "f")
        night = single([b for b in self.bound["NagiSwitch"] if variable(b, "mode") == 0], "night switch")
        self.check(owner(show) == timing["n"] and self.trigger(show)
                   and self.links(show, "MonoBehaviour") == [owner(night)],
                   "Interactive fireworks control linked to the panel's night switch")
        linked = [p.deref().read() for p in show.publicVariablesUnityEngineObjects
                  if p.deref().type.name == "GameObject"]
        self.check({"Hanabi", "Festival light"} <= {g.m_Name for g in linked if not g.m_IsActive},
                   "Fireworks and start indicator initially off")
        materials = [p.deref().read() for p in show.publicVariablesUnityEngineObjects
                     if p.deref().type.name == "Material"]
        self.check({"Hanabi", "Sea"} <= {m.m_Name for m in materials
                   if dict(m.m_SavedProperties.m_Floats).get("_Hanabi", 0) < 0},
                   "Fireworks and sea reflections share the inactive initial clock")
        self.check(planned_vectors(show, (s["p"] + [s["angle"]] for s in shells))
                   and planned_vectors(show, (s["d"] + [s["width"]] for s in shells)),
                   f"{len(shells)} shell positions, timings, colours and radii in exported Udon match Plan.json")
        sound = single([p.deref().read() for p in show.publicVariablesUnityEngineObjects
                        if p.deref().type.name == "AudioSource" and owner(p.deref().read()) == "Festival audio"], "show sound")
        self.check(sound.m_Enabled and not sound.Mute and sound.Priority==48
                   and abs(sound.m_Volume-.98)<.001 and sound.m_audioClip.deref().read().m_Name=="Hanabi",
                   "Independent festival source, Hanabi clip, priority 48 and 0.98 gain")
        self.check(abs(duration - timing["width"]) < .001 and not sound.m_PlayOnAwake and not sound.Loop
                   and abs(sound.m_audioClip.deref().read().m_Length - duration) < .05,
                   f"{duration:g} second fireworks schedule matches the initially silent one-shot audio")

    def cinema(self):
        if not self.has_cinema:
            return
        controller = single(self.bound["NagiCinema"], "NagiCinema Udon controller")
        player = single(self.scripts["VRCAVProVideoPlayer"], "AVPro player")
        screen = single(self.scripts["VRCAVProVideoScreen"], "AVPro screen")
        speaker = single(self.scripts["VRCAVProVideoSpeaker"], "AVPro speaker")
        field = single(self.scripts["VRCUrlInputField"], "video URL field")
        refs = {p.m_PathID for p in controller.publicVariablesUnityEngineObjects if p.m_FileID==0}
        self.check(owner(controller)=="Nagi Cinema" and controller._syncMethod==3 and self.trigger(controller)
                   and player.m_GameObject.m_PathID==controller.m_GameObject.m_PathID and player.m_Enabled
                   and player.object_reader.path_id in refs and not player.autoPlay and not player.loop
                   and not player.videoURL.url and not self.entries["VideoClip"],
                   "Manual sync, interactive AVPro player, no startup URL, auto-play, looping or embedded movies")
        self.check(field.m_Enabled and field.object_reader.path_id in refs and field.m_TextComponent.m_PathID,
                   "Cinema controller bound to a VRC URL field with a text component")
        self.check(screen.m_GameObject.m_PathID in refs
                   and single(self.bound["NagiRemote"],"personal remote").object_reader.path_id in refs,
                   "Cinema controls point to the display and the bedroom mirror controller")
        for label, item in (("Cinema screen", screen), ("Cinema speaker", speaker)):
            self.check(owner(item)==label and item.videoPlayer.m_PathID==player.object_reader.path_id and item.m_Enabled,
                       label+" points to the same AVPro player")
        plane = single([x.read() for x in self.entries["MeshRenderer"]
                        if x.read().m_GameObject.m_PathID==screen.m_GameObject.m_PathID], "cinema renderer")
        material = plane.m_Materials[screen.materialIndex].deref().read()
        self.check(material.m_Shader.m_PathID==self.shader_names["Natsunagi/Cinema"]
                   and screen.textureProperty in dict(material.m_SavedProperties.m_TexEnvs),
                   "Video screen uses the stereo cinema shader and an existing video texture slot")
        source = single([x.read() for x in self.entries["AudioSource"]
                         if x.read().m_GameObject.m_PathID==speaker.m_GameObject.m_PathID], "cinema speaker output")
        self.check(source.object_reader.path_id in refs and source.m_Enabled and not source.m_audioClip.m_PathID
                   and 0 <= source.m_Volume <= 1, "Cinema audio is a dedicated local source bound to the controls")
        canvases = [c.read() for c in self.entries["Canvas"]]
        interactive = {c.m_GameObject.m_PathID for c in canvases if c.m_RenderMode==2 and c.m_Enabled}
        for kind in ("GraphicRaycaster", "VRCUiShape"):
            interactive &= {r.m_GameObject.m_PathID for r in self.scripts[kind] if r.m_Enabled}
        self.check(bool(interactive) and all(c.m_RenderMode==2 for c in canvases),
                   "World-space display and controls with GraphicRaycaster and VRCUiShape on the same canvas")
        events = set()
        methods = set(re.findall(r"public\s+void\s+(\w+)\s*\(\s*\)",read(self.folder/"Runtime/NagiCinema.cs")))
        for button in self.scripts["Button"]:
            calls = button.m_OnClick.m_PersistentCalls.m_Calls
            call = single(calls, owner(button)+" click")
            event = call.m_Arguments.m_StringArgument
            if not (button.m_Enabled and call.m_CallState and call.m_MethodName=="SendCustomEvent"
                    and call.m_Target.m_PathID==controller.object_reader.path_id and event in methods):
                raise ValueError(f"Missing cinema button event on {owner(button)}: {event}")
            events.add(event)
        expected = {"LoadFilm", "TogglePlay", "BackTen", "AheadTen", "StopFilm",
                    "LocalDown", "LocalUp", "LocalMute", "Resync", "CloseScreen"}
        self.compare(events, expected, "All ten controls send their designated public cinema events")
        fonts = {o.path_id: o.read() for o in self.entries["Font"]}
        paths = list(self.folder.rglob("*.ttf"))
        self.check(len(fonts)==len(paths)==1 and bytes(next(iter(fonts.values())).m_FontData)==paths[0].read_bytes(),
                   "Embedded cinema font matches the project TTF")
        self.check(self.scripts["Text"] and all(t.m_FontData.m_Font.m_PathID in fonts for t in self.scripts["Text"]),
                   "Every cinema label references the embedded font")

    def geometry(self):
        mirrors = {m.m_GameObject.m_PathID for m in self.scripts["VRCMirrorReflection"]}
        counts = {}
        for item in self.entries["MeshFilter"]:
            f = item.read()
            key = f.m_GameObject.m_PathID
            if key in mirrors and f.m_Mesh.m_PathID == 10210:
                counts[key] = 2  # Unity's built-in Quad has no local Mesh record.
                continue
            submeshes = f.m_Mesh.deref().read().m_SubMeshes
            if not submeshes or any(s.topology != 0 or s.indexCount <= 0 or s.indexCount % 3
                                    or not s.vertexCount for s in submeshes):
                raise ValueError(f"Invalid triangle mesh on {owner(f)}")
            counts[key] = sum(s.indexCount // 3 for s in submeshes)
        renderers = {o.path_id: o.read() for o in self.entries["MeshRenderer"]}
        self.check(len(counts) == len(renderers) == len(self.entries["MeshFilter"])
                   and {r.m_GameObject.m_PathID for r in renderers.values()} == counts.keys(),
                   f"{len(counts)} distinct renderer and mesh pairs including mirror quads")
        expected = int(match(r"(\d+) triangles", self.report))
        total = sum(counts.values())
        self.compare(total, expected, f"All geometry agrees with Unity ({total:,} triangles)")
        foliage=[r for r in renderers.values() if owner(r)=="Foliage"]
        petals=sum(counts[r.m_GameObject.m_PathID] for r in foliage)
        self.check(not self.entries["LODGroup"] and all(owner(r)!="Distant" for r in renderers.values())
                   and int(match(r"Alternate distant meshes: (\d+)", self.report))==0,
                   "PC bundle has no distance-based mesh replacements")
        self.check(petals>=400000 and all(r.m_Enabled for r in foliage)
                   and petals==int(match(r"(\d+) foliage triangles",self.report))
                   and len(foliage)==int(match(r"(\d+) full-detail foliage meshes",self.report)),
                   f"{len(foliage)} full-detail flower and leaf meshes, {petals:,} triangles")
        self.compare(total, int(match(r"Full detail[^\n]*?(\d+) triangles", self.report)),
                     f"{total:,} full-detail triangles including inactive surfaces")
        light = single(self.entries["Light"], "light").read()
        self.check(light.m_Enabled and light.m_Shadows.m_Type==2 and light.m_Shadows.m_Strength>.8, "Sun with real-time soft avatar shadows")
        data = single(self.entries["OcclusionCullingData"], "occlusion data")
        settings = single(self.entries["OcclusionCullingSettings"], "occlusion settings").read()
        pvs = data.read().m_PVSData
        static = settings.m_StaticRenderers
        self.check(settings.m_OcclusionCullingData.deref().path_id == data.path_id and len(pvs) > 1000
                   and static and all(p.m_PathID in renderers for p in static),
                   f"Baked occlusion bound to {len(static)} renderers ({len(pvs):,} PVS bytes)")

    def shaders(self):
        self.shader_names = {}
        for obj in self.entries["Shader"]:
            tree = obj.read_typetree()
            name = tree["m_ParsedForm"]["m_Name"]
            self.shader_names[name] = obj.path_id
            try:
                count = stereo_variants(tree)
                self.check(count > 0, f"{name} / D3D11 / {count} STEREO_INSTANCING_ON vertex payloads")
            except Exception as exc:
                self.check(False, name + " stereo bytecode", f"{type(exc).__name__}: {exc}")
        declared = {match(r'^\s*Shader\s+"([^"]+)"', read(p)) for p in (self.folder / "Shaders").glob("*.shader")}
        actual = {n for n in self.shader_names if n.startswith("Natsunagi/")}
        self.compare(actual, declared, f"All {len(declared)} project shaders present")
        self.check(len(self.shader_names) == len(self.entries["Shader"]) and "FX/MirrorReflection" in self.shader_names,
                   f"{len(self.shader_names)} distinct shaders including the SDK mirror")

    def textures(self):
        from UnityPy.enums import TextureFormat

        # Unity may embed the dynamic font's default material and initial atlas.
        # Only resources directly referenced by the serialized Font can be classified as UI.
        fonts = [o.read() for o in self.entries["Font"]] if self.has_cinema else []
        font_mats = {f.m_DefaultMaterial.m_PathID for f in fonts if f.m_DefaultMaterial.m_PathID}
        font_atlases = {f.m_Texture.m_PathID for f in fonts if f.m_Texture.m_PathID}
        all_mats = {m.path_id: m.read() for m in self.entries["Material"]}
        mats = {key: m for key, m in all_mats.items() if key not in font_mats}
        self.compare(len(mats), int(match(r"(\d+) valid materials", self.report)),
                     f"{len(mats)} materials agree with the scene report")
        used = {p.m_PathID for item in self.entries["MeshRenderer"] for p in item.read().m_Materials}
        used.add(single(self.entries["RenderSettings"], "render settings").read().m_SkyboxMaterial.m_PathID)
        self.compare(used, set(mats), "Every material is assigned to a renderer or the skybox")
        shader_refs = {m.m_Shader.deref().path_id for m in mats.values()}
        for key in font_mats & all_mats.keys():
            m = all_mats[key]
            if m.m_Shader.m_PathID in self.shader_names.values():
                shader_refs.add(m.m_Shader.m_PathID)
            tex = dict(m.m_SavedProperties.m_TexEnvs).get("_MainTex")
            if tex and tex.m_Texture.m_PathID:
                font_atlases.add(tex.m_Texture.m_PathID)
        self.compare(shader_refs, set(self.shader_names.values()), "All bundled shaders are referenced by materials")
        for name,suffix,mode,gate,depth in [("Tide portrait","",0,64,8),("Rain portrait"," Paving",1,32,8),("Koi portrait"," Pond",2,0,4)]:
            m=single([v for v in mats.values() if v.m_Name==name],name)
            surface=single([v for v in self.scripts["VRCMirrorReflection"] if owner(v)==name],name)
            f=dict(m.m_SavedProperties.m_Floats)
            self.check(m.m_Shader.m_PathID==surface.customShader.m_PathID==self.shader_names["Natsunagi/Water Portrait"+suffix] and
                       f["_Mode"]==mode and f["_Gate"]==gate and f["_SurfaceDepth"]==depth,
                       f"{name} matches shader, pass, stencil and depth settings in SDK output")
        for name,shader in (("RainFilm","After Rain"),("PavingEcho","Water Reflection"),
                            ("Sea","Inland Sea"),("SeaEcho","Water Reflection"),("CleanWater","End Water"),("CleanRain","End Water")):
            mat=single([m for m in mats.values() if m.m_Name==name],name)
            correct=mat.m_Shader.m_PathID==self.shader_names["Natsunagi/"+shader]
            if name.endswith("Echo"):
                salt=name=="SeaEcho"
                gate=dict(mat.m_SavedProperties.m_Floats)["_Gate"]
                mark=dict(mat.m_SavedProperties.m_Floats)["_Mark"]
                correct=correct and gate==(64 if salt else 32) and ("_TIDAL" in mat.m_ValidKeywords)==salt
                correct=correct and gate+mark==96 and mat.m_CustomRenderQueue==(2457 if salt else 2465)
            if name in ("CleanWater","CleanRain"):
                salt=name=="CleanWater"
                gate=dict(mat.m_SavedProperties.m_Floats)["_Gate"]
                correct=correct and gate==(64 if salt else 32) and mat.m_CustomRenderQueue==(2459 if salt else 2468)
            renderer=single([r for r in (o.read() for o in self.entries["MeshRenderer"]) if owner(r)==name],name+" renderer")
            self.check(correct and renderer.m_Enabled and renderer.m_GameObject.deref().read().m_IsActive
                       and renderer.m_Materials[0].m_PathID==mat.object_reader.path_id,
                       f"Active water renderer {name} uses {shader} with the intended surface settings")
        mapped = {t.m_Texture.deref().path_id for m in mats.values() for _, t in m.m_SavedProperties.m_TexEnvs
                  if t.m_Texture.m_PathID and t.m_Texture.deref().type.name == "Texture2D"}
        textures = [o for o in self.entries["Texture2D"] if o.path_id not in font_atlases]
        self.compare(mapped, {o.path_id for o in textures}, "All world textures bound to materials")
        expected = {name: (int(w), int(h), fmt) for name, w, h, fmt in
                    re.findall(r"^([\w -]+): (\d+) x (\d+) (\S+)$", self.report, re.M)}
        sizes = {}
        payload = 0
        for o in textures:
            tex = o.read()
            sizes[tex.m_Name] = tex.m_Width, tex.m_Height, TextureFormat(tex.m_TextureFormat).name
            size = len(tex.image_data) + tex.m_StreamData.size
            if size == 0 or size != tex.m_CompleteImageSize:
                raise ValueError(f"Texture payload length mismatch on {tex.m_Name}")
            if tex.m_Name in ("Type", "Bindery") and (tex.m_MipCount < 2 or tex.m_TextureSettings.m_Aniso < 8):
                raise ValueError(f"Missing text mipmaps or low anisotropy on {tex.m_Name}")
            payload += size
        self.check(sizes and len(sizes) == len(textures) and sizes == expected,
                   f"{len(sizes)} texture sizes and formats exactly match the Unity import report",
                   str(set(sizes.items()) ^ set(expected.items())))
        self.check(all(fmt == "BC7" for w, h, fmt in sizes.values()),
                   f"All PC atlases use BC7 ({payload:,} texture bytes including mip levels)")
        self.check(all(sizes[key][:2] == (4096, 4096) for key in ("Type", "Bindery")),
                   "4096 x 4096 type and book atlases, mipmaps and anisotropic filtering")
        self.lines.append("Baked light atlas   %d x %d %s" % sizes["Baked"])

    def audio(self):
        from UnityPy.helpers.ResourceReader import get_resource_data

        clips = {}
        takes={}
        for o in self.entries["AudioClip"]:
            clip = o.read()
            p = clip.m_Resource
            payload = get_resource_data(p.m_Source, o.assets_file, p.m_Offset, p.m_Size)
            if clip.m_Length <= 0 or not payload.startswith(b"FSB5") or len(payload) != p.m_Size:
                raise ValueError("Missing or invalid audio payload for " + clip.m_Name)
            clips[o.path_id] = clip.m_Name
            if clip.m_Name.startswith("Wade"):
                takes[clip.m_Name]=(clip.m_Length,clip.m_Channels,clip.m_Frequency,hashlib.sha256(payload).hexdigest())
        self.check(len(takes)==len(set(x[-1] for x in takes.values()))==6
                   and all(.7<s<1.1 and c==1 and f==48000 for s,c,f,h in takes.values()),
                   "Six different compressed 48 kHz mono water takes, 0.7 to 1.1 seconds each")
        wav = {p.stem for p in (self.folder / "Art").glob("*.wav")}
        self.compare(Counter(clips.values()), Counter(wav), f"{len(clips)} audio clips with FSB5 payloads match Art")
        sources = [o.read() for o in self.entries["AudioSource"]]
        score=single([s for s in sources if owner(s)=="SummerLetters"],"background music")
        piece=score.m_audioClip.deref().read()
        self.check(score.m_PlayOnAwake and score.Loop and abs(score.m_Volume-.315)<.001 and
                   piece.m_Frequency==48000 and piece.m_Channels==2 and abs(piece.m_Length-140*60/74)<.001,
                   "Seaside Memories, 35 bars, 48 kHz stereo, starts on entry at 0.315 gain, looped")
        if self.has_cinema:
            speaker = single(self.scripts["VRCAVProVideoSpeaker"],"AVPro speaker")
            stream = single([s for s in sources if s.m_GameObject.m_PathID==speaker.m_GameObject.m_PathID],
                            "cinema stream")
            self.check(owner(stream)=="Cinema speaker" and not stream.m_audioClip.m_PathID and stream.m_Enabled,
                       "Exactly one active stream input on the AVPro speaker")
            sources = [s for s in sources if s is not stream]
        self.check(sources and all(s.m_Enabled and s.m_audioClip.deref().path_id in clips for s in sources),
                   f"All {len(sources)} audio sources linked to exported clips")
        for key,kind,parent,duration,repeat in (("Fan","NagiFan","Fan cage",1.6,True),("Purr","NagiMugi","Pet Mugi",4.06,False)):
            sound=single([s for s in sources if owner(s)==key],key)
            holder=self.transforms[sound.m_GameObject.m_PathID].m_Father.deref().read()
            target=single(self.bound[kind],key+" Udon")
            clip=sound.m_audioClip.deref().read()
            self.check(owner(holder)==parent and key in self.links(target,"AudioSource") and
                       bool(sound.Loop)==repeat and not sound.m_PlayOnAwake and
                       not sound.Mute and sound.m_Enabled and sound.Priority<100 and
                       clip.m_Name==key and clip.m_Frequency==48000 and clip.m_Channels==1 and
                       abs(clip.m_Length-duration)<.02,
                       f"{key} bound to {kind} on its own object, outside the shore mute group, mono 48 kHz")
        used = {clips[s.m_audioClip.m_PathID] for s in sources}
        used.update(name for u in self.scripts["UdonBehaviour"] for name in self.links(u, "AudioClip"))
        self.compare(used, wav, "Every sound is referenced by a source or Udon")

    def run(self):
        if self.section("Export and project", self.load):
            for name, fn in (("Scene", self.world), ("Network IDs", self.network),
                             ("Udon", self.programs), ("Seats and wading", self.seats),
                             ("Books, tea and keepsakes", self.stories), ("Hold and dispense", self.pickups),
                             ("Panel and instruments", self.controls), ("Geometry and visibility", self.geometry),
                             ("Stereo vertex programs", self.shaders), ("Sea fireworks", self.hanabi),
                             ("Materials and textures", self.textures), ("Picture-frame cinema", self.cinema), ("Audio", self.audio)):
                self.section(name, fn)
        self.lines.extend(("", "File inspection only. No in-client interaction, headset performance or multiplayer test.",
                           f"Checks passed: {sum(x.startswith('PASS ') for x in self.lines)}",
                           f"Checks failed: {self.failures}"))
        return "\n".join(self.lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=ROOT, help="Extracted Nagi folder containing Natsunagi and QA")
    parser.add_argument("--bundle", type=Path, help="Default: ROOT/Natsunagi.vrcw. Pass --bundle for a staging build.")
    parser.add_argument("--deps", type=Path, help="Optional offline directory containing the UnityPy package")
    parser.add_argument("--report", help="Default: ROOT/QA/BundleAudit-PC.txt. Use - for console only")
    args = parser.parse_args()
    deps = args.deps or args.root / "Work/Inspect"
    if deps.is_dir():
        sys.path.insert(0, str(deps.resolve()))
    bundle = args.root / "Natsunagi.vrcw"
    checker = Audit(args.root, args.bundle or bundle)
    report = checker.run()
    if args.report != "-":
        path = Path(args.report) if args.report else args.root / "QA/BundleAudit-PC.txt"
        if path.suffix.lower() != ".txt" or path.name in {"Build.txt", f"Scene-{TARGET}.txt", f"Network-{TARGET}.txt"}:
            parser.error("Choose a separate .txt report file")
        path.write_text(report, encoding="utf-8")
    print(report, end="")
    return int(checker.failures != 0)


if __name__ == "__main__":
    sys.exit(main())

