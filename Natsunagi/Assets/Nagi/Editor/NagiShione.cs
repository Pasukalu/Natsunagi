using System;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

public static class NagiShione {
    public static void Run(){
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var folder="../QA/Shione/"+(Environment.GetEnvironmentVariable("NAGI_PASS")??"Current")+"/";
        Directory.CreateDirectory(folder);
        var cam=new GameObject("Station and garden proof").AddComponent<Camera>();
        cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;cam.farClipPlane=880;cam.useOcclusionCulling=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        var hold=new CommandBuffer{name="Fixed rain"};
        hold.SetGlobalVector("_Time",new Vector4(.4f,8,16,24));
        cam.AddCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeSkybox,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeForwardAlpha,hold);
        string log="Unity Direct3D11. Fixed time, camera strafe at 0.5 mm per frame, 48 frames. Luma reversals > 14/255 on successive differences in the marked rectangles, original pixel scale.\n";
        var echo=GameObject.Find("Water reflections/PavingEcho").GetComponent<Renderer>();
        void Target(int width,int height,int aa,Action<Texture2D> run){
            var rt=new RenderTexture(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            NagiFrame.Create(rt,aa);cam.targetTexture=rt;
            var tex=new Texture2D(width,height,TextureFormat.RGB24,false,false);
            try{run(tex);}finally{cam.targetTexture=null;rt.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);}
        }
        void Read(Texture2D tex){cam.Render();NagiFrame.Read(cam.targetTexture,tex);}
        void Mark(int v){
            cam.ResetProjectionMatrix();cam.aspect=3840f/2019f;cam.fieldOfView=60;cam.nearClipPlane=.03f;
            var p=v==0?new Vector3(4.354f,1.136f,-9.412f):v==1?new Vector3(4.894f,1.096f,-1.021f):new Vector3(-12.44f,1.518f,-10.324f);
            cam.transform.SetPositionAndRotation(p,Quaternion.Euler(v==0?14.1f:v==1?16.76f:12.9f,v==0?186.23f:v==1?178.31f:197.95f,0));
        }
        Target(1920,1010,4,tex=>{
            for(int v=0;v<3;v++){
                Mark(v);Read(tex);
                File.WriteAllBytes(folder+new[]{"Alley","Platform","Garden"}[v]+".jpg",tex.EncodeToJPG(98));
            }
        });
        for(int r=0;r<3;r++){
            int cx=new[]{2382,2333,2671}[r],cy=new[]{1226,1126,1483}[r]-45;
            int w=r==0?240:r==1?250:302,h=r==0?230:336;
            foreach(int aa in new[]{1,4})Target(w,h,aa,tex=>{
                Mark(r==0?0:1);
                Vector3 start=cam.transform.position;
                Matrix4x4 crop=Matrix4x4.identity;crop.m00=3840f/w;crop.m11=2019f/h;crop.m03=(3840f-2*cx)/w;crop.m13=(2*cy-2019f)/h;
                cam.projectionMatrix=crop*cam.projectionMatrix;
                foreach(bool active in new[]{true,false}){
                    if(!active&&aa>1)continue;
                    echo.enabled=active;
                    int[] prev=new int[w*h],last=new int[w*h],freq=new int[w*h];
                    int jumps=0,peak=0,area=0;
                    for(int k=0;k<48;k++){
                        cam.transform.position=start+cam.transform.right*((k-24)*.0005f);
                        Read(tex);
                        var a=tex.GetPixels32();
                        if(k==24&&active&&aa==4)File.WriteAllBytes(folder+"Patch"+(r+1)+".png",tex.EncodeToPNG());
                        for(int j=0;j<a.Length;j++){
                            int val=(a[j].r+a[j].g*2+a[j].b)/4;
                            int d=val-prev[j];
                            if(k>1&&last[j]*d<0&&Math.Min(Math.Abs(last[j]),Math.Abs(d))>14){
                                jumps++;if(freq[j]++==0)area++;peak=Math.Max(peak,freq[j]);
                            }
                            last[j]=d;prev[j]=val;
                        }
                    }
                    log+=$"Patch {r+1} / {aa}x / echo {active}: reversals {jumps}, affected pixels {area}, peak per pixel {peak}, samples {46*w*h}\n";
                    File.WriteAllText(folder+"Station.txt",log);
                    echo.enabled=true;
                }
            });
        }
        cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(cam.gameObject);
        Debug.Log("NAGI Station and courtyard proof complete");
    }
}