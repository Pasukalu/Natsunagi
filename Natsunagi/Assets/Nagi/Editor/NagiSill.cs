using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Reproject points on the same narrow strip of oak for every camera pose.
// This avoids counting the seams themselves as the camera pans past them.
public static class NagiSill {
    public static void Run(){
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var dir="../QA/"+(Environment.GetEnvironmentVariable("NAGI_SILL")??"SillAfter")+"/";
        Directory.CreateDirectory(dir);
        const int w=768,h=288,steps=48,nx=169,nz=13;
        var cam=new GameObject("Threshold probe").AddComponent<Camera>();
        cam.enabled=false;cam.allowHDR=false;cam.allowMSAA=true;cam.useOcclusionCulling=false;
        cam.nearClipPlane=.03f;cam.farClipPlane=880;cam.fieldOfView=17.7f;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        var hold=new CommandBuffer{name="Freeze time for threshold test"};
        hold.SetGlobalVector("_Time",new Vector4(.4f,8,16,24));
        var events=new[]{CameraEvent.BeforeForwardOpaque,CameraEvent.BeforeSkybox,CameraEvent.BeforeForwardAlpha};
        foreach(var e in events)cam.AddCommandBuffer(e,hold);
        var tex=new Texture2D(w,h,TextureFormat.RGBA32,false,false);
        var log=new List<string>();
        foreach(int aa in new[]{1,4}){
            var rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            NagiFrame.Create(rt,aa);cam.targetTexture=rt;cam.aspect=(float)w/h;
            foreach(string name in new[]{"Indigo","Marine"}){
                var door=GameObject.Find("Craft "+name+" door").transform;
                var closed=door.position;
                var centre=new Vector3(closed.x,.2f,closed.z+.213f);
                foreach(bool opened in new[]{false,true}){
                    door.position=closed+Vector3.left*(opened?1.26f:0);
                    int changes=0,peak=0,count=0;
                    int[] last=new int[nx*nz],slope=new int[nx*nz];
                    var id=name+(opened?"Open":"Shut")+aa;
                    for(int k=0;k<steps;k++){
                        float u=(k-23.5f)/23.5f;
                        var eye=centre+new Vector3((opened?.124f:-.162f)+u*.102f,.903f+u*.009f,1.41f);
                        var aim=centre+new Vector3(-u*.078f,.029f,-.029f);
                        cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(aim-eye));
                        cam.Render();NagiFrame.Read(rt,tex);
                        if(k==24)File.WriteAllBytes(dir+id+".png",tex.EncodeToPNG());
                        var pix=tex.GetRawTextureData<Color32>();
                        for(int j=0;j<nz;j++)for(int i=0;i<nx;i++){
                            var p=cam.WorldToViewportPoint(centre+new Vector3(-.38f+.75f*i/(nx-1),0,-.01f-.066f*j/(nz-1)));
                            int x=(int)(p.x*w),y=(int)(p.y*h);
                            if(x<0||y<0||x>=w||y>=h)throw new Exception("Sample outside view");
                            var c=pix[y*w+x];int lum=(c.r+2*c.g+c.b)/4;
                            int ix=j*nx+i,delta=lum-last[ix];
                            if(k>=2){
                                count++;
                                int reversal=slope[ix]*delta<0?Math.Min(Math.Abs(slope[ix]),Math.Abs(delta)):0;
                                peak=Math.Max(peak,reversal);
                                if(reversal>=12)changes++;
                            }
                            slope[ix]=delta;last[ix]=lum;
                        }
                    }
                    var line=id+" frames="+steps+" samples="+count+" reversals>=12="+changes+" peak="+peak;
                    log.Add(line);Debug.Log("NAGI "+line);
                }
                door.position=closed;
            }
            cam.targetTexture=null;rt.Release();Object.DestroyImmediate(rt);
        }
        File.WriteAllLines(dir+"Motion.txt",log);
        cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(tex);Object.DestroyImmediate(cam.gameObject);
    }
}
