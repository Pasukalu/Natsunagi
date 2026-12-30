using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static IslandAssets;
using Object=UnityEngine.Object;
public static class NagiOcclusion
{
    // Use actual opaque architecture only. Never let the plant cards, water,
    // moveable pieces, panes or any billboard block a visibility cell.
    public static void Run(){
        if(!Application.isBatchMode)throw new Exception("Batch only");
        var scene=EditorSceneManager.OpenScene(SceneFile);
        var blockers=new HashSet<string>{"01 Facade","02 Roof","03 Tea lounge","04 Sleeping alcove","21 Kazemachi","22 Shione garden"};
        var opaque=new HashSet<string>{"Wood","Paint","Linen","Stone"};
        int n=0;
        foreach(var r in Object.FindObjectsOfType<MeshRenderer>(true)){
            if(!r.transform.parent) continue;
            string zone=r.transform.parent.name;
            if(!char.IsDigit(zone[0])||zone=="10 Horizon"||zone=="15 Local settings"||zone=="17 Field notes"||zone=="25 Mugi")continue;
            if(r.name=="Halo"||r.name=="Stars"||r.name=="Chit"||r.name=="Vapour"||r.name=="Carp"||r.name=="Hanabi")continue;
            var flags=StaticEditorFlags.OccludeeStatic;
            int sector=zone.IndexOf(" sector ",StringComparison.Ordinal);
            if(blockers.Contains(sector>0?zone.Substring(0,sector):zone)&&opaque.Contains(r.name)){flags|=StaticEditorFlags.OccluderStatic;n++;}
            GameObjectUtility.SetStaticEditorFlags(r.gameObject,flags);
        }
        var region=GameObject.Find("26 Visibility");if(!region)region=new GameObject("26 Visibility");
        var area=region.GetComponent<OcclusionArea>();if(!area)area=region.AddComponent<OcclusionArea>();
        area.transform.position=new Vector3(-.71f,1.83f,-4.47f);
        area.size=new Vector3(38.28f,7.59f,60.62f);
        var info=new SerializedObject(area);
        var include=info.FindProperty("m_IsViewVolume");
        if(include!=null){include.boolValue=true;info.ApplyModifiedPropertiesWithoutUndo();}
        StaticOcclusionCulling.smallestOccluder=.93f;
        StaticOcclusionCulling.smallestHole=.115f;
        StaticOcclusionCulling.backfaceThreshold=100;
        EditorSceneManager.SaveScene(scene);
        StaticOcclusionCulling.Compute();
        EditorSceneManager.SaveScene(scene);
        AssetDatabase.SaveAssets();
        Debug.Log("NAGI Occlusion baked over the walkable area; "+n+" architectural batches");
    }
}

public static class NagiProfile
{
    static Camera cam;
    static RenderTexture target;
    static Texture2D tex;
    static List<string> lines=new List<string>();
    static List<int> triOn=new List<int>(),triOff=new List<int>(),drawOn=new List<int>(),drawOff=new List<int>();
    static int maxError,views;
    static LODGroup[] groups;
    static List<int> full=new List<int>();
    static readonly Dictionary<string,int> volume=new Dictionary<string,int>();
    static readonly Dictionary<string,int> frequency=new Dictionary<string,int>();
    static void Measure(string name,Vector3 position,Quaternion rotation,float fov,float aspect){
        cam.transform.SetPositionAndRotation(position,rotation);
        cam.aspect=aspect;cam.fieldOfView=fov;
        Color32[] before=null;
        string[] first=null;
        string data=name;
        // Only occlusion changes between the two passes.
        cam.useOcclusionCulling=false;
        cam.Render();cam.Render();
        for(int t=0;t<2;t++){
            cam.useOcclusionCulling=t==1;
            // Flush the previous culling results before recording this view.
            cam.Render();
            NagiVisible.seen.Clear();
            cam.Render();
            int n=NagiVisible.seen.Count,count=NagiVisible.seen.Sum(r=>r.triangles);
            if(n==0 || count==0)throw new Exception("No visibility callbacks");
            (t==1?triOn:triOff).Add(count);
            (t==1?drawOn:drawOff).Add(n);
            data+=","+n+","+count;
            RenderTexture.active=target;
            tex.ReadPixels(new Rect(0,0,target.width,target.height),0,0,false);
            Color32[] pix=tex.GetPixels32();
            if(t==0){
                full.Add(NagiVisible.seen.Sum(r=>r.name=="Distant"?
                    (int)r.transform.parent.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0)/3:r.triangles));
                before=pix;
                first=NagiVisible.seen.Select(r=>r.transform.parent.name+" / "+r.name).ToArray();
            }
            else{
                foreach(var r in NagiVisible.seen){
                    string mesh=r.GetComponent<MeshFilter>().sharedMesh.name;
                    if(!volume.ContainsKey(mesh)){volume[mesh]=0;frequency[mesh]=0;}
                    volume[mesh]+=r.triangles;
                    frequency[mesh]++;
                }
                int diff=0;
                for(int j=0;j<pix.Length;j++){
                    if(Math.Abs(pix[j].r-before[j].r)+Math.Abs(pix[j].g-before[j].g)+Math.Abs(pix[j].b-before[j].b)>15)diff++;
                }
                data+=","+diff;maxError=Math.Max(maxError,diff);
                if(diff>0){
                    Directory.CreateDirectory("../QA/OcclusionProof");
                    string key="../QA/OcclusionProof/"+name;
                    File.WriteAllBytes(key+"-on.png",tex.EncodeToPNG());
                    tex.SetPixels32(before);
                    File.WriteAllBytes(key+"-off.png",tex.EncodeToPNG());
                    File.WriteAllLines(key+".txt",first.Except(NagiVisible.seen.Select(r=>r.transform.parent.name+" / "+r.name)));
                    Debug.LogWarning("NAGI Inspect "+name+" / "+diff+" changed pixels");
                }
            }
        }
        lines.Add(data+","+full.Last());views++;
    }
    static string Range(string label,List<int> table){
        var a=table.OrderBy(t=>t).ToArray();
        return label+" min "+a[0]+" / median "+a[a.Length/2]+" / p95 "+a[(int)(a.Length*.95)]+" / max "+a.Last()+" / mean "+a.Average().ToString("F1");
    }
    public static void Run(){
        if(!Application.isBatchMode)throw new Exception("Batch only");
        EditorSceneManager.OpenScene(SceneFile);
        var plan=LoadPlan();
        cam=new GameObject("Visibility samples").AddComponent<Camera>();cam.enabled=false;
        cam.nearClipPlane=.03f;cam.farClipPlane=880;cam.allowHDR=false;cam.allowMSAA=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;
        cam.renderingPath=RenderingPath.Forward;cam.clearFlags=CameraClearFlags.Skybox;
        target=new RenderTexture(480,270,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);target.Create();
        tex=new Texture2D(480,270,TextureFormat.RGB24,false,false);cam.targetTexture=target;
        var old=RenderTexture.active;
        foreach(var f in Object.FindObjectsOfType<MeshFilter>()){
            var probe=f.gameObject.AddComponent<NagiVisible>();
            probe.triangles=(int)f.sharedMesh.GetIndexCount(0)/3;
        }
        groups=Object.FindObjectsOfType<LODGroup>();
        if(groups.Length!=0)throw new InvalidOperationException("Unexpected distance-based LOD");
        NagiVisible.lens=cam;
        lines.Add("View,RenderersFrustum,TrianglesFrustum,RenderersOcclusion,TrianglesOcclusion,ChangedPixels,TrianglesFullDetail");
        foreach(var s in plan.camera)
            Measure(s.n,s.Position,Quaternion.LookRotation(Spot.To3(s.aim)-s.Position),
                Camera.HorizontalToVerticalFieldOfView(s.angle*1.31f,16f/9f),16f/9f);
        foreach(var path in plan.paths){
            var point=path.points[path.points.Length/2];
            for(int k=0;k<8;k++)
                Measure(path.n+" "+k*45,new Vector3(point[0],1.57f,point[1]),Quaternion.Euler(4,k*45,0),89f,1f);
        }
        foreach(var bay in plan.lagoons){
            foreach(int k in new[]{1,2,3})
                for(int yaw=0;yaw<360;yaw+=45)
                    Measure(bay.n+" water "+k+" "+yaw,Spot.To3(bay.points[k])+Vector3.up*1.28f,Quaternion.Euler(7,yaw,0),88f,1);
        }
        cam.targetTexture=null;RenderTexture.active=old;
        target.Release();Object.DestroyImmediate(target);Object.DestroyImmediate(tex);Object.DestroyImmediate(cam.gameObject);
        string prefix="../QA/Visibility-"+EditorUserBuildSettings.activeBuildTarget;
        File.WriteAllLines(prefix+".csv",lines);
        File.WriteAllLines(prefix+"-Meshes.csv",new[]{"Mesh,Views,Triangles,MeanPerView"}
            .Concat(volume.OrderByDescending(p=>p.Value).Select(p=>p.Key.Replace(',',' ') +","+frequency[p.Key]+","+
                p.Value/frequency[p.Key]+","+(p.Value/(double)triOn.Count).ToString("F1",System.Globalization.CultureInfo.InvariantCulture))));
        var messages=new[]{
            "Unity "+Application.unityVersion+" / "+SystemInfo.graphicsDeviceName+" / "+SystemInfo.graphicsDeviceType+" / "+EditorUserBuildSettings.activeBuildTarget,
            "OnWillRenderObject, one sample per visible MeshRenderer per camera. No extra mirror pass, sky or avatars counted.",
            views+" views: "+plan.camera.Length+" photo positions and "+(views-plan.camera.Length)+" directions from "+plan.paths.Length+" walking routes and two shallow bays. Mirror off.",
            "Full mesh detail at every distance. First pass frustum only, second adds baked occlusion. No headset FPS estimate.",
            "Quality LOD bias "+QualitySettings.lodBias+" / "+groups.Length+" groups",
            Range("Triangles full detail",full),
            "Combined mean triangle reduction "+(100*(1.0-triOn.Average()/full.Average())).ToString("F2")+"%",
            Range("Triangles before",triOff),Range("Triangles after ",triOn),Range("Renderers before",drawOff),Range("Renderers after ",drawOn),
             "Occlusion mean reduction "+(100*(1.0-triOn.Average()/triOff.Average())).ToString("F2")+"% triangles and "+(100*(1.0-drawOn.Average()/drawOff.Average())).ToString("F2")+"% renderers",
            "Largest pixel difference per paired 480 x 270 render (sum of RGB channel differences > 15): "+maxError
        };
        File.WriteAllLines(prefix+".txt",messages);
        Debug.Log("NAGI "+string.Join(" | ",messages));
    }
}
