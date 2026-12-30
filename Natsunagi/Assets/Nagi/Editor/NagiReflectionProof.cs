using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using static IslandAssets;
using Object=UnityEngine.Object;

// Editor-only, unsaved, same-frame render differences. One variable per pair.
public static class NagiReflectionProof
{
    const int W=864,H=486;
    static int Delta(Color32[] a,Color32[] b){
        int count=0;
        for(int j=0;j<a.Length;j++)
            if(Math.Abs(a[j].r-b[j].r)+Math.Abs(a[j].g-b[j].g)+Math.Abs(a[j].b-b[j].b)>15)count++;
        return count;
    }
    public static void Run(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        EditorSceneManager.OpenScene(SceneFile);
        Directory.CreateDirectory("../QA/Line");
        var lines=new List<string>{"Natsunagi / directional reflections / "+SystemInfo.graphicsDeviceType,
           "864 x 486. Paired renders at a fixed instant. A changed pixel has an absolute RGB difference sum above 15.",
           "4x MSAA uses explicit resolve to a single-sample sRGB target. The 1x control uses direct readback.",
           "L/R cameras spaced 64 mm apart. No HMD or client stereo renderer involved."};
        int errors=0,checks=0;
        void Check(bool valid,string label){
            checks++;
            if(!valid)errors++;
            lines.Add((valid?"PASS   ":"FAIL   ")+label);
        }
        var marks=NagiLine.Views();
        var root=GameObject.Find("Water reflections").transform;
        Renderer coastDepth=root.Find("CleanWater").GetComponent<Renderer>();
        Renderer rainDepth=root.Find("CleanRain").GetComponent<Renderer>();
        Renderer puddles=root.Find("RainFilm").GetComponent<Renderer>();
        Renderer water=GameObject.Find("10 Horizon/Sea").GetComponent<Renderer>();
        Renderer street=root.Find("PavingEcho").GetComponent<Renderer>();
        Renderer bay=root.Find("SeaEcho").GetComponent<Renderer>();
        var camera=new GameObject("Reflection proof").AddComponent<Camera>();
        camera.enabled=false;camera.allowMSAA=true;camera.allowHDR=false;
        camera.nearClipPlane=.03f;camera.farClipPlane=880;camera.clearFlags=CameraClearFlags.Skybox;
        camera.renderingPath=RenderingPath.Forward;camera.useOcclusionCulling=true;
        camera.stereoTargetEye=StereoTargetEyeMask.None;camera.aspect=W/(float)H;
        var hold=new CommandBuffer{name="Fixed reflection instant"};
        hold.SetGlobalVector("_Time",new Vector4(.4f,8,16,24));
        camera.AddCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
        var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);
        var old=RenderTexture.active;
        var hidden=new List<Renderer>();
        // An editor-only marker just above the surface, drawn after the echo.
        // Its visible fragments must not change when reflections are enabled.
        var gauge=new GameObject("Surface depth gauge");
        var plate=gauge.AddComponent<MeshFilter>();
        var probe=gauge.AddComponent<MeshRenderer>();
        probe.enabled=false;probe.allowOcclusionWhenDynamic=false;
        var ink=new Material(Shader.Find("Unlit/Color")){color=Color.magenta,renderQueue=2499};
        probe.sharedMaterial=ink;
        bool Mark(Color32 p)=>p.r>249&&p.b>249&&p.g<6;
        int Coverage(Color32[] a,Color32[] b){
            int n=0;
            for(int j=0;j<a.Length;j++)if(Mark(a[j])!=Mark(b[j]))n++;
            return n;
        }
        Color32[] Read(){
            camera.Render();
            NagiFrame.Read(camera.targetTexture,tex);
            return tex.GetPixels32();
        }
        Check(street.sharedMaterial.passCount==2&&bay.sharedMaterial.passCount==2&&
              bay.sharedMaterial.IsKeywordEnabled("_TIDAL")&&!street.sharedMaterial.IsKeywordEnabled("_TIDAL")&&
              street.sharedMaterial.GetFloat("_Gate")==32&&bay.sharedMaterial.GetFloat("_Gate")==64,
              "Street and sea have independent depth, colour and stencil masks");
        foreach(var chain in new[]{new[]{water,bay,coastDepth},new[]{puddles,street,rainDepth}}){
            var a=chain[0];var b=chain[1];var c=chain[2];
            Check(a.sharedMaterial.renderQueue<b.sharedMaterial.renderQueue&&
                b.sharedMaterial.renderQueue<c.sharedMaterial.renderQueue&&
                c.sharedMaterial.GetFloat("_Gate")==b.sharedMaterial.GetFloat("_Gate")&&
                c.sharedMaterial.GetFloat("_Gate")+b.sharedMaterial.GetFloat("_Mark")==96&&
                a.GetComponent<MeshFilter>().sharedMesh.vertices.SequenceEqual(c.GetComponent<MeshFilter>().sharedMesh.vertices),
                a.name+" restores depth on its exact receiver mesh using independent stencil bits");
        }
        Check(Object.FindObjectsOfType<Camera>(true).Length==2,"Only the existing telescope and this temporary capture camera");
        try{
            foreach(bool isolated in new[]{false,true}){
                if(isolated){
                    foreach(var r in Object.FindObjectsOfType<Renderer>())
                        if(!r.forceRenderingOff&&r!=probe&&r!=puddles&&r!=water&&r!=street&&r!=bay&&r!=coastDepth&&r!=rainDepth){
                            r.forceRenderingOff=true;hidden.Add(r);
                        }
                    camera.clearFlags=CameraClearFlags.SolidColor;
                    camera.backgroundColor=Color.black;
                }
                foreach(int samples in new[]{1,4}){
                    lines.Add((isolated?"Water and reflection renderers only":"Full scene")+" / "+samples+"x");
                    var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
                    try{
                        NagiFrame.Create(rt,samples);
                        camera.targetTexture=rt;
                        foreach(int id in new[]{1,3,6,16,17,22}){
                            var mark=marks[id-1];
                            var echo=id>=16?bay:street;
                            var plane=id>=16?water:puddles;
                            var q=Quaternion.LookRotation(Spot.To3(mark.aim)-mark.Position);
                            camera.fieldOfView=Camera.HorizontalToVerticalFieldOfView(mark.angle*1.31f,camera.aspect);
                            foreach(int eye in new[]{-1,1}){
                                camera.transform.SetPositionAndRotation(mark.Position+q*Vector3.right*(eye*.032f),q);
                                string label=mark.n+" / "+samples+"x / "+(eye<0?"L":"R");
                                var actual=Read();
                                int repeat=Delta(actual,Read());
                                echo.enabled=false;
                                int n=Delta(actual,Read());
                                plane.enabled=false;
                                var without=Read();
                                echo.enabled=true;
                                int orphan=Delta(without,Read());
                                plane.enabled=true;
                                int back=Delta(actual,Read());
                                Check(repeat==0,label+" repeated, residual pixels "+repeat);
                                Check(n>80&&n<W*H/2,label+" reflected geometry changes "+n+" pixels");
                                Check(orphan==0,label+" pixels with no receiving surface "+orphan);
                                Check(back==0,label+" restored, residual pixels "+back);
                                if(isolated&&(id==3||id==17||id==22)){
                                    var reset=id==3?rainDepth:coastDepth;
                                    plate.sharedMesh=plane.GetComponent<MeshFilter>().sharedMesh;
                                    gauge.transform.position=plane.transform.position+Vector3.up*.012f;
                                    probe.enabled=true;
                                    echo.enabled=false;
                                    var control=Read();
                                    echo.enabled=true;
                                    int missing=Coverage(control,Read());
                                    reset.enabled=false;
                                    int sensitivity=Coverage(control,Read());
                                    reset.enabled=true;
                                    probe.enabled=false;
                                    Check(control.Count(Mark)>300&&missing==0,label+" mask change at +12 mm after resolve "+missing);
                                    Check(sensitivity>80,label+" positive control, removed depth restore, mask change "+sensitivity);
                                }
                            }
                        }
                    }finally{
                        camera.targetTexture=null;RenderTexture.active=old;rt.Release();Object.DestroyImmediate(rt);
                    }
                }
            }
        }finally{
            foreach(var r in hidden)r.forceRenderingOff=false;
            puddles.enabled=water.enabled=street.enabled=bay.enabled=true;
            coastDepth.enabled=rainDepth.enabled=true;
            Object.DestroyImmediate(gauge);Object.DestroyImmediate(ink);
            camera.RemoveCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);hold.Dispose();
            Object.DestroyImmediate(tex);Object.DestroyImmediate(camera.gameObject);
        }
        lines.Add("Failed checks: "+errors);
        File.WriteAllLines("../QA/Line/Reflection.txt",lines);
        Debug.Log("NAGI Reflection proof / "+checks+" checks / failed "+errors);
        if(errors>0)throw new Exception("Inspect QA/Line/Reflection.txt");
    }
}
