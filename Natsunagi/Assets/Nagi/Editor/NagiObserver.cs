#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.IO;
using UnityEngine;
// Editorial observer. The input scripts continue driving ClientSim as normal.
// Optional output. No object pose, Udon event or avatar move is injected here.
public static partial class NagiStroll
{
    static readonly bool filming=Environment.GetEnvironmentVariable("NAGI_FILM")=="1";
    static Camera lens;
    static RenderTexture film;
    static Texture2D page;
    static int cut=-1,k;
    static Vector3 a0,a1,b0,b1;
    static float aperture;
    static Transform followProp;
    static Vector3 propOffset;
    static float minEdge;
    static void Follow(int n,Transform prop,Vector3 offset,Vector3 eye,float fov,Vector3 travel){
        if(!filming)return;
        Roll(n,eye,Vector3.zero,fov,travel,Vector3.zero);
        followProp=prop;propOffset=offset;minEdge=1;
    }
    static void Roll(int n,Vector3 a,Vector3 b,float fov,Vector3 dolly,Vector3 pan){
        if(!filming)return;
        if(cut!=-1)throw new Exception("Short take "+cut+" lasted only "+k+" frames");
        cut=n;k=0;a0=a;a1=a+dolly;b0=b;b1=b+pan;aperture=fov;followProp=null;
        if(lens)return;
        Directory.CreateDirectory("../Work/PlayFilm");
        lens=new GameObject("ClientSim observer").AddComponent<Camera>();
        lens.enabled=false;lens.useOcclusionCulling=true;
        lens.allowHDR=false;lens.allowMSAA=true;
        lens.stereoTargetEye=StereoTargetEyeMask.None;lens.clearFlags=CameraClearFlags.Skybox;
        lens.cullingMask=LayerMask.GetMask("Default","Water","Interactive","Environment","Pickup");
        lens.renderingPath=RenderingPath.Forward;lens.nearClipPlane=.022f;lens.farClipPlane=880f;
        lens.aspect=16f/9f;
        film=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(film,4);lens.targetTexture=film;
        page=new Texture2D(1920,1080,TextureFormat.RGB24,false,false);
    }
    static void PrintFrame(){
        if(!filming||cut<0)return;
        float t=k/71f;t=Mathf.Lerp(t,Mathf.SmoothStep(0,1,t),.48f);
        lens.transform.position=Vector3.Lerp(a0,a1,t);
        lens.fieldOfView=aperture;
        if(followProp){
            var centre=followProp.position+propOffset;
            if(cut==6)lens.transform.position+=centre;
            lens.transform.LookAt(centre);
            foreach(var r in followProp.GetComponentsInChildren<MeshRenderer>()){
                if(!r.enabled || r.name=="Vapour" || r.name=="Distant")continue;
                var bounds=r.localBounds;
                for(int i=0;i<8;i++){
                    var p=bounds.center+Vector3.Scale(bounds.extents,V((i&1)==0?-1:1,(i&2)==0?-1:1,(i&4)==0?-1:1));
                    var v=lens.WorldToViewportPoint(r.transform.TransformPoint(p));
                    minEdge=Mathf.Min(minEdge,v.x,v.y,1-v.x,1-v.y,v.z);
                }
            }
        }else lens.transform.LookAt(Vector3.Lerp(b0,b1,t));
        var old=RenderTexture.active;
        var canvases=UnityEngine.Object.FindObjectsOfType<Canvas>();
        var flags=new bool[canvases.Length];
        for(int j=0;j<canvases.Length;j++){
            flags[j]=canvases[j].enabled;canvases[j].enabled=false;
        }
        var tips=UnityEngine.Object.FindObjectsOfType<TextMesh>();
        var hidden=new System.Collections.Generic.List<Renderer>();
        foreach(var tip in tips){
            var r=tip.GetComponent<Renderer>();
            if(r!=null&&!r.forceRenderingOff&&tip.GetComponentInParent<VRC.SDK3.ClientSim.ClientSimTooltip>()!=null){
                r.forceRenderingOff=true;hidden.Add(r);
            }
        }
        try{
            lens.Render();NagiFrame.Read(film,page);
            File.WriteAllBytes("../Work/PlayFilm/"+(cut*72+k).ToString("D4")+".jpg",page.EncodeToJPG(97));
        }finally{
            RenderTexture.active=old;
            for(int j=0;j<canvases.Length;j++)canvases[j].enabled=flags[j];
            foreach(var r in hidden)r.forceRenderingOff=false;
        }
        if(++k==72){
            if(followProp)Log("Framing "+cut+" minimum projected bounds margin "+minEdge.ToString("F3"));
            Log("Observer shot "+cut+" complete");cut=-1;
        }
    }
}
#endif
