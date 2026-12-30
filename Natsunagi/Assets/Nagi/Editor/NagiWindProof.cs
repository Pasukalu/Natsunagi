using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Batch-only QA. Reproject known points on the two timber faces rather
// than comparing unrelated screen pixels while the observer is walking.
public static class NagiWindProof {
    static int Delta(Color32 a,Color32 b)=>Math.Abs(a.r-b.r)+Math.Abs(a.g-b.g)+Math.Abs(a.b-b.b);
    public static void Run(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Use a disposable, unsaved editor scene");
        var path=Environment.GetEnvironmentVariable("NAGI_PROBE_PATH")??"../QA/Cloud/Current";
        Directory.CreateDirectory(path);
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var results=new List<string>{"Natsunagi / D3D11 / sky, north door and hydrangea / 4x MSAA"};
        int failed=0;
        void Check(bool ok,string msg){
            if(!ok)failed++;
            results.Add((ok?"PASS   ":"FAIL   ")+msg);
        }
        var cam=new GameObject("Wind verification").AddComponent<Camera>();
        cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;
        cam.nearClipPlane=.03f;cam.farClipPlane=880f;cam.useOcclusionCulling=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        cam.clearFlags=CameraClearFlags.Skybox;cam.aspect=16f/9;
        RenderTexture rt=null;Texture2D tex=null;
        var all=Object.FindObjectsOfType<MeshRenderer>().Where(r=>!r.forceRenderingOff).ToArray();
        var clock=new CommandBuffer{name="Time samples for paired stills"};
        var events=new[]{CameraEvent.BeforeForwardOpaque,CameraEvent.BeforeSkybox,CameraEvent.BeforeForwardAlpha};
        foreach(var e in events)cam.AddCommandBuffer(e,clock);
        void Release(){
            cam.targetTexture=null;
            if(rt){rt.Release();Object.DestroyImmediate(rt);}
            if(tex)Object.DestroyImmediate(tex);
        }
        void Size(int w){
            Release();
            rt=new RenderTexture(w,w*9/16,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            NagiFrame.Create(rt,4);cam.targetTexture=rt;
            tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);
        }
        Color32[] Read(float t,string file=null,bool pixels=true){
            clock.Clear();clock.SetGlobalVector("_Time",new Vector4(.05f*t,t,2*t,3*t));
            cam.Render();
            if(!pixels&&file==null)return null;
            NagiFrame.Read(rt,tex);
            if(file!=null)File.WriteAllBytes(Path.Combine(path,file+".jpg"),tex.EncodeToJPG(98));
            return pixels?tex.GetPixels32():null;
        }
        void Set(int mode){
            RenderSettings.skybox.SetFloat("_Sunset",mode==1?1:0);
            RenderSettings.skybox.SetFloat("_Twilight",mode==2?1:0);
        }
        try {
            Size(960);
            foreach(var r in all)r.forceRenderingOff=true;
            string[] light={"Day","Dusk","Night"};
            for(int mode=0;mode<3;mode++){
                Set(mode);cam.fieldOfView=45;
                foreach(float yaw in new[]{-18.5f,1f,-43.5f,107.5f,-125f,171f}){
                    cam.transform.rotation=Quaternion.Euler(-15f,yaw,0);
                    var p=Read(1f);var q=Read(3f);
                    int changed=0;
                    for(int i=0;i<p.Length;i++)if(Delta(p[i],q[i])>15)changed++;
                    Check(changed>800,light[mode]+" yaw="+yaw+" degrees / 2s changed RGB>15: "+changed+" of "+p.Length);
                }
                cam.transform.rotation=Quaternion.Euler(-18,1,0);
                foreach(float t in new[]{14f,28f}){
                    var a=Read(t-1f/60);var b=Read(t);var c=Read(t+1f/60);
                    int max=0,bad=0;
                    for(int i=0;i<a.Length;i++){
                        int gap=Math.Max(Delta(a[i],b[i]),Delta(b[i],c[i]));
                        max=Math.Max(gap,max);if(gap>32)bad++;
                    }
                    Check(bad==0,light[mode]+" boundary "+t+"s / RGB>32: "+bad+" / max "+max);
                }
                if(mode>0){
                    cam.fieldOfView=3.2f;
                    cam.transform.rotation=Quaternion.Euler(mode==1?-4.87f:-10.96f,32,0);
                    var a=Read(0);var b=Read(7);int drift=0;
                    for(int i=0;i<a.Length;i++)if(Delta(a[i],b[i])>3)drift++;
                    Check(drift==0,(mode==1?"Sunset disc":"Crescent moon")+" / changed "+drift);
                }
            }
            Set(0);
            foreach(var r in all)r.forceRenderingOff=false;
            Size(1920);
            cam.fieldOfView=39;
            // The right jamb seen from the sea, directly beside the blue noren.
            var points=new List<Vector3>();
            for(int ix=-7;ix<=7;ix++)for(int iy=-5;iy<=5;iy++)
                points.Add(new Vector3(2.417f+ix*.008f,2.46f+iy*.009f,2.29f));
            var last=new Color32[points.Count];int flips=0,worst=0,total=0;
            for(int k=0;k<=36;k++){
                float u=k/36f;
                var eye=new Vector3(1.917f+.948f*u,1.611f+.142f*u,3.058f-.068f*u);
                cam.transform.position=eye;cam.transform.LookAt(new Vector3(2.539f,2.407f,2.225f));
                var pix=Read(2,k%9==0?"Door"+k.ToString("D2"):null);
                for(int j=0;j<points.Count;j++){
                    var v=cam.WorldToScreenPoint(points[j]);
                    if(v.x<=0||v.y<=0||v.x>=rt.width||v.y>=rt.height||v.z<=0)throw new Exception("Jamb sample outside frame");
                    Color32 col=pix[(int)v.y*rt.width+(int)v.x];
                    if(k>0){int gap=Delta(col,last[j]);worst=Math.Max(worst,gap);total++;if(gap>42)flips++;}
                    last[j]=col;
                }
            }
            Check(total==5940&&flips==0,"North door / 37 poses / "+total+" adjacent comparisons / RGB>42: "+flips+" / maximum "+worst);
            // Keep the actual LOD selection active; count which mesh Unity draws.
            var flower=GameObject.Find("21 Kazemachi blooms 1 1").transform.Find("Foliage");
            NagiVisible.lens=cam;
            foreach(var f in flower.GetComponentsInChildren<MeshFilter>()){
                var v=f.gameObject.AddComponent<NagiVisible>();
                v.triangles=(int)f.sharedMesh.GetIndexCount(0)/3;
            }
            var aim=new Vector3(-3.05f,.52f,-14.019f);cam.fieldOfView=68;
            int near=(int)flower.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0)/3;
            foreach(float dx in new[]{1f,2f,3f,4f,5f,6f,7f,8f}){
                cam.transform.position=new Vector3(aim.x+dx,1.52f,-12.97f);cam.transform.LookAt(aim);
                Read(3,null,false);NagiVisible.seen.Clear();Read(3,"Flowers"+dx.ToString("0"),false);
                var hit=NagiVisible.seen.ToArray();
                int count=hit.Sum(t=>t.triangles);
                Check(hit.Length==1&&hit[0].transform==flower&&count==near,"Hydrangea / "+Vector3.Distance(aim,cam.transform.position).ToString("F2")+" m / active triangles "+count+" of "+near);
            }
            cam.transform.position=new Vector3(1.65f,1.487f,-12.94f);cam.transform.LookAt(aim);
            cam.fieldOfView=21;Read(3,"Hydrangea",false);
            cam.transform.position=new Vector3(2.063f,1.757f,3.072f);cam.transform.LookAt(new Vector3(2.46f,2.48f,2.238f));
            cam.fieldOfView=50;Read(3,"Noren",false);
        } finally {
            Set(0);foreach(var r in all)r.forceRenderingOff=false;
            NagiVisible.lens=null;NagiVisible.seen.Clear();
            foreach(var e in events)cam.RemoveCommandBuffer(e,clock);
            clock.Dispose();Release();Object.DestroyImmediate(cam.gameObject);
            results.Add("Failed checks: "+failed);File.WriteAllLines(Path.Combine(path,"WindProof.txt"),results);
        }
        Debug.Log("NAGI Wind and garden proof / failed "+failed);
        if(failed>0)throw new Exception("See WindProof.txt");
    }
}
