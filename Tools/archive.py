"""Package the release without Unity caches. Verify every extracted byte before publishing locally."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
import argparse, csv, os, re, shutil, struct

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

def require(ok, what):
    if not ok:
        raise ValueError(what)

def digest(file):
    h=sha256()
    with file.open("rb") as src:
        for chunk in iter(lambda:src.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def project_files():
    """Only cull obsolete generated meshes. Never change the working tree."""
    folders=("Natsunagi/Assets","Natsunagi/Packages","Natsunagi/ProjectSettings")
    files=[f for d in folders for f in Path(d).rglob("*") if f.is_file()
           and f.name not in ("Thumbs.db",".DS_Store") and not f.name.endswith(".tmp")]
    pool=Path("Natsunagi/Assets/Nagi/Generated")
    candidates={}
    for mesh in pool.glob("*.asset"):
        with mesh.open("rb") as stream:
            if b"--- !u!43 " not in stream.read(128):continue
        meta=Path(str(mesh)+".meta")
        guid=re.search(rb"(?m)^guid: ([0-9a-f]{32})",meta.read_bytes())
        require(guid and guid[1] not in candidates,"Missing or duplicate GUID "+str(mesh))
        candidates[guid[1]]=mesh
    refs=set()
    # This project uses text serialization. If another scene, prefab, material,
    # asset or project setting references the mesh, retain that dependency too.
    for path in files:
        if path.suffix in {".unity",".asset",".prefab",".mat",".controller",".anim",".playable",".overrideController",".renderTexture",".json",".cs"}:
            if path.parent==pool and path.suffix==".asset":continue
            refs.update(re.findall(rb"[0-9a-f]{32}",path.read_bytes()))
    require(len(candidates.keys() & refs)>400,"Check Unity text serialization and the main scene")
    unused=[mesh for guid,mesh in candidates.items() if guid not in refs]
    skip=set(unused)|{Path(str(mesh)+".meta") for mesh in unused}
    print(f"Unreferenced generated meshes left in the working tree: {len(unused)}, {sum(m.stat().st_size for m in unused):,} bytes.",flush=True)
    return sorted(f for f in files if f not in skip)

def manifest_hash(files):
    return sha256("".join(digest(f)+"  "+f.as_posix()+"\n" for f in sorted(files)).encode()).hexdigest()

class Album(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls=[]
        self.ids=set()
        self.photos=[]

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get("id"):
            require(a["id"] not in self.ids,"Duplicate HTML id")
            self.ids.add(a["id"])
        if tag=="img" and a.get("loading")=="lazy":
            self.photos.append(a["src"])
        for attr in ("href","src","poster"):
            if a.get(attr):
                self.urls.append(a[attr])

def verify_links(files):
    names={f.resolve() for f in files}
    def check(path,url):
        url=urlsplit(url)
        if url.scheme=="https":
            return
        target=(path.parent/unquote(url.path)).resolve()
        require(target in names or (target.is_dir() and any(target in f.parents for f in names)),str(target))
    album=Album()
    index=Path("Gallery/index.html")
    album.feed(index.read_text(encoding="utf8"))
    require(len(set(album.photos))==len(album.photos)==226,"Regenerate Gallery/index.html after the full Simulation")
    for url in album.urls:
        if url.startswith("#"):
            require(url[1:] in album.ids,url)
        else:
            check(index,url)
    for doc in (Path("README.md"),Path("Tools/Guide.md")):
        for url in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding="utf8")):
            check(doc,url)
    print("Album, internal references and documentation checked.",flush=True)

def verify_release():
    require(not Path("Natsunagi/Temp/UnityLockfile").exists(),"Close the Unity project first")
    minimum={"Scene-StandaloneWindows64":234,"ClientSim":148,"BundleAudit-PC":125,"Stroll":57,
             "SeaGlass/Full":60,"SeaGlass/Tracks":27,"SeaGlass/Wade":44,"SeaGlass/Encore":35,"SeaGlass/Lookout":26,
             "SeaGlass/Summer":31,"SeaGlass/Feed":22,"SeaGlass/Mail":8,"Summer/Clearance":32,
             "Line/Reflection":220,"Line/Breeze":25,"Line/Listening":3,"SeaGlass/PierWade":11,
             "Cloud/Current/WindProof":35,"Cloud/Playback":8,
             "Line/Continuity":16,"Line/ShowAudio":79}
    for report,n in minimum.items():
        data=Path("QA",report+".txt").read_text(encoding="utf-8-sig")
        require("FAIL" not in data and re.search(r"(?:Failed checks|Checks failed): 0\s*$",data),report)
        require(len(re.findall("^PASS ",data,re.M))>=n,report)
    with Path("QA/Visibility-StandaloneWindows64.csv").open(encoding="utf-8-sig",newline="") as src:
        views=list(csv.DictReader(src))
    require(len(views)==289 and all(int(v["ChangedPixels"])==0 and
            v["TrianglesFrustum"]==v["TrianglesFullDetail"] for v in views),
            "Check paired occlusion renders before packaging")
    repro=Path("QA/Reproduction-PC.txt").read_text(encoding="utf-8-sig")
    rows=re.findall(r"^PASS\s+([A-F0-9]{64})  (.+)$",repro,re.M)
    require(len(set(file for h,file in rows))==len(rows)==32 and all(digest(Path(file)).upper()==h for h,file in rows),"Source assets changed since the generation check")
    require(digest(Path("Work/island.nagi")) in Path("QA/Summer/Clearance.txt").read_text(encoding="utf-8-sig"),"Rerun the mesh clearance check")
    rooms=Path("QA/Summer/Play.txt").read_text(encoding="utf-8-sig")
    margins=re.findall(r"^Framing (\d+) minimum projected bounds margin ([-.0-9]+)$",rooms,re.M)
    require({int(cut) for cut,v in margins if float(v)>0}=={6,7,8,9},"Check prop framing in the short film")
    require(Path("QA/Summer/Map.txt").read_text(encoding="utf-8-sig").count("17 distinct paths and pins, offline photos, 4 audio stops")==4,"Run TestMap.cjs")
    listening=Path("QA/Line/Listening.txt").read_text(encoding="utf8")
    for title in ("SummerLetters","Wade","GlassTap"):
        require(digest(Path("Gallery/Audio",title+".mp3")).upper() in listening,"Regenerate "+title+" preview")
    album_test=Path("QA/Album-PC.txt").read_text(encoding="utf-8-sig")
    require(album_test.count("keyboard and swipe wrapping")==5 and album_test.count("single-frame controls")==5
            and album_test.count("seven videos")==5,"Run TestAlbum.cjs")
    require(digest(Path("QA/Cloud/Wind.csv")).upper() in Path("QA/Cloud/Playback.txt").read_text(encoding="utf8"),
            "Check the current sky capture with verify_wind.py")
    continuity=Path("QA/Line/Continuity.txt").read_text(encoding="utf8")
    for name in ("Compare","PierWalk"):
        require(digest(Path("Gallery",name+".mp4")).upper() in continuity, "Rerun Tools/verify_motion.py")
    for name in ("Gallery/Hanabi.mp4","Natsunagi/Assets/Nagi/Art/Hanabi.wav"):
        require(digest(Path(name)).upper() in Path("QA/Line/ShowAudio.txt").read_text(encoding="utf8"),"Rerun Tools/verify_show.py")
    with Path("QA/Line/Timeline.csv").open(encoding="utf-8-sig",newline="") as f:
        timeline=list(csv.DictReader(f))
    require(len(timeline)==1080 and all(int(t["frame"])==k for k,t in enumerate(timeline)),"Incomplete comparison film")
    for start,end,speed in ((0,240,1),(240,600,16),(600,840,1),(840,1080,1)):
        require(all(abs(float(timeline[j]["seconds"])-float(timeline[j-1]["seconds"])-speed/60)<.00002
                    for j in range(start+1,end)), "Comparison timeline discontinuity")
    with Path("QA/SeaGlass/PierWade.csv").open(encoding="utf-8-sig",newline="") as f:
        take=list(csv.DictReader(f))
    require(len(take)==480 and all(int(t["unityFrame"])==k+int(take[0]["unityFrame"]) and abs(float(t["seconds"])-k/60)<.001
                                  for k,t in enumerate(take)),"Rerun PierWade")
    require(digest(Path("Tools/Compare.cs"))==digest(Path("Natsunagi/Assets/Nagi/Editor/NagiCompare.cs")), "Use the same capture code in both test projects")
    temporal=Path("QA/Line/Stable/Temporal.txt").read_text(encoding="utf-8-sig")
    sweeps=re.findall(r"View (\d+) moving=(True|False) reversals=(\d+) energy=\d+ samples=(\d+)",temporal)
    require("Signal backing bright intrusions 0 / 6806" in temporal and len(sweeps)==8 and
            {(int(v),m) for v,m,_,_ in sweeps}=={(v,m) for v in (3,16,17,22) for m in ("True","False")} and
            all(int(size)>500000 and int(count)/int(size)<.00005 for _,_,count,size in sweeps),
            "Check the camera sweeps for new high-contrast reflection reversals")
    d=Path("Builds/Windows")
    fingerprint=digest(d/"Natsunagi.vrcw").upper()
    require(fingerprint in (d/"Build.txt").read_text(encoding="utf8"),"Windows build")
    size=(d/"Natsunagi.vrcw").stat().st_size
    audit=Path("QA/BundleAudit-PC.txt").read_text(encoding="utf8")
    require(f"Windows / {size:,} bytes" in audit and fingerprint in audit,"Rerun the PC bundle audit")
    for name,report,seconds in [("Natsunagi","Tour",115.5),("Play","Summer/Play",28.8),("AfterRain","Line/Motion",60.),("Hanabi","Line/LiveShow",121.),("Compare","Line/Compare",18.),("PierWalk","Line/PierWalk",8.),("Wind","Cloud/Playback",26.)]:
        movie=Path("Gallery",name+".mp4")
        require(digest(movie).upper() in Path("QA",report+".txt").read_text(encoding="utf8"),"Refresh "+report)
        with movie.open("rb") as f:
            header=f.read(262144)
        tracks=[duration/scale for hit in re.finditer(b"mdhd",header)
                for scale,duration in [struct.unpack_from(">II",header,hit.start()+16)]]
        require(len(tracks)==(1 if name in ("Compare","PierWalk","Wind") else 2) and all(abs(t-seconds)<.04 for t in tracks),tracks)
    print("Windows SDK bundle, QA reports and MP4 tracks checked.",flush=True)

def package():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name",default="Natsunagi-PC.zip")
    parser.add_argument("--restore",default="PC-Restore",help="New subdirectory of Work")
    args=parser.parse_args()
    name=Path(args.name)
    require(name.name==args.name and name.suffix==".zip" and Path(args.restore).name==args.restore and args.restore not in (".","..",""),"Use simple file names")
    stage=Path("Work")/(name.name+".tmp")
    scratch=Path(os.environ.get("NATSUNAGI_RELEASE_SCRATCH") or ROOT/"Work")
    dest=scratch/args.restore
    require(not stage.exists() and not dest.exists(),"Choose a fresh restore folder and check for an incomplete archive")
    verify_release()
    files=[Path(x) for x in ("README.md","Test-Desktop.cmd","Open-Unity.cmd","Work/island.nagi",
        "QA/ClientSim.txt","QA/Stroll.txt","QA/BundleAudit-PC.txt","QA/Arrival.jpg","QA/Mirror.jpg",
        "QA/MirrorOff.jpg","QA/MirrorRestored.jpg","QA/Visibility-StandaloneWindows64.csv",
        "QA/Visibility-StandaloneWindows64.txt","QA/Tour.txt","QA/Overview.jpg","QA/SeaGlass/Full.txt","QA/SeaGlass/Wade.txt","QA/SeaGlass/Encore.txt",
        "QA/Reproduction-PC.txt","QA/Album-PC.txt","QA/Final/RingViews.jpg",
        "QA/SeaGlass/Summer.txt","QA/SeaGlass/Mail.txt","QA/SeaGlass/Feed.txt",
        "QA/Summer/Clearance.txt","QA/Summer/Play.txt","QA/Summer/Map.txt","QA/Line/Verification.txt",
        "QA/Line/Breeze.txt","QA/Line/Listening.txt","QA/Visibility-StandaloneWindows64-Meshes.csv")]
    files.extend(Path(x) for x in ("QA/Line/Continuity.txt","QA/Line/Timeline.csv","QA/Line/PierWalk.txt",
        "QA/Line/ShowAudio.txt","QA/SeaGlass/PierWade.csv","QA/SeaGlass/PierWade.txt"))
    files.extend(Path("QA/Cloud",n) for n in ("Wind.csv","Playback.txt"))
    for era in ("Current","Previous"):
        folder=Path("QA/Cloud")/era
        files.append(folder/"WindProof.txt")
        files.extend(folder.glob("*.jpg"))
    files.extend(Path("Work/LineAudio").glob("*.wav"))
    files.extend(Path(x) for x in ("Work/LineAudio/files.json","QA/SeaGlass/Tracks.txt","QA/Line/Motion.txt","QA/Line/Audio.txt","QA/Line/Reflection.txt","QA/SeaGlass/Lookout.txt","QA/Line/LiveShow.txt","QA/Line/Compare.txt","QA/Line/Baseline/Temporal.txt","QA/Line/Stable/Temporal.txt","QA/Line/Stable/Signal20.jpg","QA/Line/Baseline/Signal20.jpg"))
    for folder in ("QA/Summer/Play","QA/Summer/Close","QA/Line/Pairs"):
        files.extend(Path(folder).glob("*.jpg"))
    for osname in ("StandaloneWindows64",):
        files.extend(Path("QA",p+"-"+osname+".txt") for p in ("Scene","Network"))
    if Path("Shione.md").is_file():
        files.append(Path("Shione.md"))
        files.extend(x for x in Path("QA/Shione").rglob("*") if x.suffix in (".jpg",".png",".txt"))
    project=project_files()
    require(manifest_hash(project) in Path("QA/Line/Verification.txt").read_text(encoding="utf8"),
            "Run the clean import check on this project revision before packaging")
    files.extend(project)
    for folder in ("Gallery","Builds/Windows","Tools","QA/InPlay","QA/OnFoot","QA/SeaGlass/Play"):
        files.extend(f for f in Path(folder).rglob("*") if f.is_file() and "__pycache__" not in f.parts
                     and f.name not in ("Thumbs.db",".DS_Store","LastTarget.jpg") and not f.name.endswith(".tmp"))
    album=Album()
    album.feed(Path("Gallery/index.html").read_text(encoding="utf8"))
    thumbs={Path("Gallery")/photo for photo in album.photos}
    files=[f for f in files if f.parent!=Path("Gallery/Preview") or f in thumbs]
    require(len(files)==len(set(files)) and all(f.is_file() and not f.is_symlink() and ROOT in f.resolve().parents for f in files),"Missing or repeated file")
    verify_links(files)
    manifest={}
    with ZipFile(stage,"x",compression=ZIP_DEFLATED,compresslevel=5) as z:
        for f in sorted(files):
            manifest[f.as_posix()]=digest(f)
            store=f.suffix.lower() in {".mp4",".jpg",".png",".zip",".vrcw"}
            z.write(f,"Nagi/"+f.as_posix(),compress_type=ZIP_STORED if store else ZIP_DEFLATED)
        z.writestr("Nagi/SHA256SUMS.txt","".join(h+"  "+p+"\n" for p,h in manifest.items()))
    with ZipFile(stage) as z:
        z.extractall(dest)
    for key,value in manifest.items():
        require(digest(dest/"Nagi"/key)==value,key)
    h=digest(stage)
    if name.exists():
        old=digest(name)
        backup=scratch/("Backup-"+old[:16])
        original=Path("Work/Original-2026-12-26")/name
        if not original.exists() or digest(original)!=old:
            backup.mkdir(exist_ok=True)
            if not (backup/name).exists():
                shutil.copy2(name,backup/name)
            require(digest(backup/name)==old,"Backup mismatch")
            (backup/(name.name+".sha256")).write_text(old+"  "+name.name+"\n",encoding="utf8")
    stage.replace(name)
    require(h==digest(name),"Archive hash mismatch")
    Path(name.name+".sha256").write_text(h+"  "+name.name+"\n",encoding="utf8")
    print(f"{name} / {len(files)} verified files / {name.stat().st_size:,} bytes / {h}")

if __name__=="__main__":
    package()
