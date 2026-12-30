"""Verify a fresh Unity import from the project files selected by archive.py."""
from archive import ROOT,project_files,manifest_hash,digest,require
from pathlib import Path
import subprocess,shutil,sys,os,tempfile

def run():
    editor=os.environ.get("NATSUNAGI_EDITOR") or str(ROOT/"Work/Unity22/Editor/Unity.exe")
    require(Path(editor).is_file(),"Set NATSUNAGI_EDITOR to Unity.exe")
    # An independent scratch volume can hold the Library cache on a full drive.
    storage=Path(os.environ.get("NATSUNAGI_IMPORT_DIR") or ROOT/"Work")
    dest=Path(tempfile.mkdtemp(prefix="CoastImport-",dir=storage))
    print(dest,flush=True)
    files=project_files()
    fingerprint=manifest_hash(files)
    for f in files+[Path("Tools/Unity.ps1"),Path("Tools/Workspace.ps1")]:
        (dest/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(f,dest/f)
        require(digest(f)==digest(dest/f),f)
    require(not (dest/"Natsunagi/Library").exists(),"Unexpected cache")
    subprocess.run(["pwsh","-NoProfile","-File","Tools/Unity.ps1","-Stage","Check","-Editor",editor],cwd=dest,check=True)
    rows=["Natsunagi PC / Unity fresh import / no Library cache",f"{len(files)} project files / SHA256 manifest {fingerprint}"]
    for name in ["Scene-StandaloneWindows64.txt","Network-StandaloneWindows64.txt"]:
        f=Path("QA")/name
        require(digest(f)==digest(dest/f),"Report differs: "+name)
        rows.append("PASS   "+name+" identical SHA256 "+digest(f))
    require(manifest_hash(project_files())==fingerprint,"Project changed during test")
    (ROOT/"QA/Line").mkdir(exist_ok=True)
    (ROOT/"QA/Line/Verification.txt").write_text("\n".join(rows)+"\n",encoding="utf8")
    print(*rows,sep="\n")
if __name__=="__main__":run()
