using System;
using System.Linq;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using static IslandAssets;
using Object=UnityEngine.Object;

// Keep the multisample attachment and the CPU readback target separate.
// Direct ReadPixels on a 4x target produced varying edge samples even when
// repeating the very same camera, geometry and shader clock on D3D11.
public static class NagiFrame
{
    public static void Create(RenderTexture target,int samples){
        target.antiAliasing=samples;
        target.bindTextureMS=samples>1;
        if(!target.Create() || target.antiAliasing!=samples)
            throw new InvalidOperationException("Unsupported capture target, requested "+samples+"x MSAA");
    }
    public static void Read(RenderTexture target,Texture2D image){
        var previous=RenderTexture.active;
        RenderTexture resolved=null;
        try{
            if(target.antiAliasing>1){
                if(!target.bindTextureMS)throw new InvalidOperationException("Missing MSAA attachment");
                resolved=RenderTexture.GetTemporary(target.width,target.height,0,target.format,
                    target.sRGB?RenderTextureReadWrite.sRGB:RenderTextureReadWrite.Linear,1);
                // Materialise a newly pooled surface before its first resolve.
                // Otherwise its first activation can discard the resolved frame.
                RenderTexture.active=resolved;
                GL.Clear(false,true,Color.black);
                RenderTexture.active=null;
                target.ResolveAntiAliasedSurface(resolved);
            }
            RenderTexture.active=resolved?resolved:target;
            image.ReadPixels(new Rect(0,0,target.width,target.height),0,0,false);
        }finally{
            RenderTexture.active=previous;
            if(resolved)RenderTexture.ReleaseTemporary(resolved);
        }
    }
}

public static class NagiRender
{
    public static void Run(){Shoot(1120,630,"../QA/Views",false);}
    public static void Gallery(){Shoot(2560,1440,"../Gallery",true);}
    public static void Shoot(int width,int height,string dir,bool final, Spot[] views=null)
    {
        EditorSceneManager.OpenScene(SceneFile);
        Directory.CreateDirectory(dir);
        var src=LoadPlan();
        if(views!=null)src.camera=views;
        else src.camera=src.camera.Concat(NagiCoast.Angles()).OrderBy(s=>int.Parse(s.n.Split(' ')[0])).ToArray();
        var pier=GameObject.Find("34 Summer night").transform;
        var sky= pier.Find("Hanabi").gameObject;
        var light=pier.Find("Festival light").gameObject;
        var camera=new GameObject("Camera for stills").AddComponent<Camera>();
        camera.enabled=false;camera.allowMSAA=true;camera.allowHDR=false;camera.nearClipPlane=.03f;
        camera.farClipPlane=880;camera.clearFlags=CameraClearFlags.Skybox;
        camera.renderingPath=RenderingPath.Forward;
        camera.useOcclusionCulling=false;
        camera.stereoTargetEye=StereoTargetEyeMask.None;
        camera.aspect=width/(float)height;
        var rt=new RenderTexture(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,final?4:2);
        var tex=new Texture2D(width,height,TextureFormat.RGB24,false,false);
        var mats=AssetDatabase.FindAssets("t:Material",new[]{"Assets/Nagi/Generated"})
            .Select(g=>AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g))).Where(m=>m&&m.HasProperty("_Twilight")).ToArray();
        camera.targetTexture=rt;
        var old=RenderTexture.active;
        try{
            foreach(var s in src.camera){
                sky.SetActive(s.moment>0);
                light.SetActive(s.moment>0);
                foreach(var m in mats){
                    if(m.HasProperty("_Hanabi"))NagiFestival.SetPreview(m,src,s.moment);
                    m.SetFloat("_Twilight",s.dark?1:0);
                    m.SetFloat("_Sunset",s.dusk?1:0);
                    if(m.HasProperty("_Spread"))m.SetFloat("_Spread",s.index);
                    if(m.HasProperty("_Collected")){
                        m.SetFloat("_Page",s.index);
                        bool sample=s.n.Contains(" Walk ");
                        m.SetVector("_Collected",sample?new Vector4(1,s.index>0?1:0,s.index>1?1:0,s.index>2?1:0):Vector4.zero);
                    }
                }
                camera.transform.position=s.Position;
                camera.transform.LookAt(Spot.To3(s.aim));
                camera.fieldOfView=Camera.HorizontalToVerticalFieldOfView(s.angle*1.31f,camera.aspect);
                camera.Render();
                NagiFrame.Read(rt,tex);
                File.WriteAllBytes(Path.Combine(dir,s.n+".jpg"),tex.EncodeToJPG(final?96:90));
            }
        }
        finally{
            sky.SetActive(false);light.SetActive(false);
            foreach(var m in mats){
                if(m.HasProperty("_Hanabi"))NagiFestival.SetPreview(m,src,0);
                m.SetFloat("_Twilight",0);m.SetFloat("_Sunset",0);
                if(m.HasProperty("_Spread"))m.SetFloat("_Spread",0);
                if(m.HasProperty("_Collected")){m.SetFloat("_Page",0);m.SetVector("_Collected",Vector4.zero);}
            }
            camera.targetTexture=null;RenderTexture.active=old;
            Object.DestroyImmediate(tex);rt.Release();
            Object.DestroyImmediate(rt);Object.DestroyImmediate(camera.gameObject);
        }
        Debug.Log("NAGI Rendered "+src.camera.Length+" views to "+dir+" "+width+"x"+height);
    }
}
public static class NagiGallery
{
    public static void Run()=>NagiRender.Gallery();
}
