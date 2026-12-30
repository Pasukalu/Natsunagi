using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

public static class NagiStability {
    public static void Run(){
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        string folder="../QA/Line/"+(Environment.GetEnvironmentVariable("NAGI_PROOF")??"Stable")+"/";
        Directory.CreateDirectory(folder);
        var log=new List<string>{"Unity / 960x540 / 4x MSAA / 60 Hz / 48 frames per run. RGB temporal reversals > 24 levels in luma, excluding non-receivers."};
        var cam=new GameObject("Temporal proof").AddComponent<Camera>();
        cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;
        cam.nearClipPlane=.03f;cam.farClipPlane=880;cam.useOcclusionCulling=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        const int W=960,H=540;
        cam.aspect=W/(float)H;
        var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,4);cam.targetTexture=rt;
        var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);
        var hold=new CommandBuffer{name="Time sample"};
        cam.AddCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeSkybox,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeForwardAlpha,hold);
        var marks=NagiLine.Views();
        var root=GameObject.Find("Water reflections").transform;
        var all=Object.FindObjectsOfType<MeshRenderer>();
        Color32[] Read(float t,string save=null){
            hold.Clear();hold.SetGlobalVector("_Time",new Vector4(.05f*t,t,t*2,t*3));
            cam.Render();NagiFrame.Read(rt,tex);
            if(save!=null)File.WriteAllBytes(folder+save+".jpg",tex.EncodeToJPG(97));
            return tex.GetPixels32();
        }
        int Gray(Color32 p)=>(p.r+2*p.g+p.b)/4;
        try{
            var target=new Vector3(9.003f,.9915f,5.975f);
            cam.fieldOfView=29;
            int bad=0,n=0;
            for(int j=0;j<41;j++){
                float a=(j-20)*.047f;
                cam.transform.position=target+new Vector3(a,.28f,-1.96f);
                cam.transform.LookAt(target+Vector3.up*.085f);
                var img=Read(8,j%20==0?"Signal"+j:null);
                for(int x=-6;x<=6;x++)for(int y=-14;y<=14;y++){
                    float dx=x*.008f,dy=y*.01f;
                    if(Mathf.Abs(Mathf.Abs(dx)-Mathf.Abs(dy))<.055f)continue;
                    var p=cam.WorldToScreenPoint(target+new Vector3(dx,dy,-.0285f));
                    n++;if(Gray(img[(int)p.y*W+(int)p.x])>38)bad++;
                }
            }
            log.Add("Signal backing bright intrusions "+bad+" / "+n);
            foreach(int id in new[]{3,16,17,22}){
                var echo=root.Find(id==3?"PavingEcho":"SeaEcho").GetComponent<Renderer>();
                var m=marks[id-1];
                cam.fieldOfView=Camera.HorizontalToVerticalFieldOfView(m.angle*1.31f,cam.aspect);
                cam.transform.SetPositionAndRotation(m.Position,Quaternion.LookRotation(Spot.To3(m.aim)-m.Position));
                foreach(bool moving in new[]{false,true}){
                    int[] prev=null,older=null;
                    int[] prevOff=null,olderOff=null;
                    long flashes=0,area=0,energy=0,flashesOn=0,flashesOff=0,plain=0,both=0;
                    int[] hist=new int[W*H],flips=new int[W*H];
                    bool Flash(int x,int y,int z)=>Math.Abs(x-y)>24&&Math.Abs(y-z)>24&&(x-y)*(y-z)<0;
                    for(int k=0;k<48;k++){
                        float t=8+k/60f;
                        cam.transform.position=m.Position+cam.transform.right*(moving?(k-24)*.0016f:0);
                        echo.enabled=false;var off=Read(t);echo.enabled=true;
                        var on=Read(t,k==24&&!moving?"Water"+id:null);
                        var cur=new int[on.Length]; var raw=new int[on.Length];
                        for(int i=0;i<cur.Length;i++){
                            int b=raw[i]=Gray(off[i]),a=Gray(on[i]);
                            int c=cur[i]=a-b;
                            if(k>1&&Flash(a,prev[i]+prevOff[i],older[i]+olderOff[i])){flips[i]++;if(i<210*W)plain++;}
                            if(k<2||Math.Max(Math.Abs(c),Math.Max(Math.Abs(prev[i]),Math.Abs(older[i])))<4)continue;
                            area++;
                            bool actual=Flash(a,prev[i]+prevOff[i],older[i]+olderOff[i]);
                            bool sea=Flash(b,prevOff[i],olderOff[i]);
                            if(actual)flashesOn++;
                            if(sea)flashesOff++;
                            if(Flash(c,prev[i],older[i])){
                                hist[i]++; if(actual)both++;
                            }
                            int d=c-prev[i],e=prev[i]-older[i];
                            if(d*e<0){int gap=Math.Min(Math.Abs(d),Math.Abs(e));energy+=gap;if(gap>24)flashes++;}
                        }
                        older=prev;prev=cur;olderOff=prevOff;prevOff=raw;
                    }
                    log.Add("View "+id+" moving="+moving+" reversals="+flashes+" energy="+energy+" samples="+area);
                    log.Add("Raw reversals in reflection region / with="+flashesOn+" without="+flashesOff+" coincident="+both+" whole lower 210 rows="+plain+" repeat max="+hist.Max()+" distinct="+hist.Count(x=>x>0));
                    if(!moving && Environment.GetEnvironmentVariable("NAGI_RAW")=="1"){
                        File.WriteAllBytes(folder+"Raw"+id+".u8",Array.ConvertAll(flips,x=>(byte)x));
                    }
                    File.WriteAllLines(folder+"Temporal.txt",log);
                }
            }
            foreach(var r in all)r.forceRenderingOff=true;
            cam.transform.rotation=Quaternion.Euler(-17,6,0);cam.fieldOfView=54;
            foreach(float t in new[]{0f,12f,60f,180f,360f,720f})Read(t,"Sky"+t);
            Debug.Log("NAGI temporal sweep complete");
        }finally{cam.RemoveAllCommandBuffers();hold.Dispose();cam.targetTexture=null;rt.Release();
            Object.DestroyImmediate(cam.gameObject);Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);}
    }
}
