using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Editor only. Hold the camera still, isolate the real materials and compare
// coverage at two shader times. Rewind and make the same capture a third time.
public static class NagiBreeze
{
    const int W=960,H=540;
    const string Dir="../QA/Line/";
    static int Gap(Color32 a,Color32 b)=>Math.Abs(a.r-b.r)+Math.Abs(a.g-b.g)+Math.Abs(a.b-b.b);
    public static void Run(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        Directory.CreateDirectory(Dir+"Pairs");
        var log=new List<string>{
            "Natsunagi / isolated shader motion and cab trim / "+SystemInfo.graphicsDeviceType,
            "960 x 540, 4x MSAA. Each pair uses the same static camera. The sky is hidden for plant samples.",
            "Black mask cutoff RGB sum 48. Colour delta threshold 15. Cab samples follow the same 3D points."};
        int failed=0,count=0;
        void Check(bool ok,string description){
            count++;
            log.Add((ok?"PASS   ":"FAIL   ")+description);
            if(!ok)failed++;
        }
        var cam=new GameObject("Breeze proof").AddComponent<Camera>();
        cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;
        cam.nearClipPlane=.03f;cam.farClipPlane=880f;cam.useOcclusionCulling=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        cam.aspect=(float)W/H;cam.backgroundColor=Color.black;
        var marks=NagiLine.Views();
        var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,4);cam.targetTexture=rt;
        var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);
        var hold=new CommandBuffer{name="Breeze sample time"};
        cam.AddCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeSkybox,hold);
        var all=Object.FindObjectsOfType<MeshRenderer>().Where(r=>!r.forceRenderingOff).ToArray();
        void Aim(int id){
            var view=marks[id-1];
            cam.transform.SetPositionAndRotation(view.Position,Quaternion.LookRotation(Spot.To3(view.aim)-view.Position));
            cam.fieldOfView=Camera.HorizontalToVerticalFieldOfView(view.angle*1.31f,cam.aspect);
        }
        Color32[] Read(float t,string file=null){
            hold.Clear();hold.SetGlobalVector("_Time",new Vector4(.05f*t,t,2*t,3*t));
            cam.Render();NagiFrame.Read(rt,tex);
            if(file!=null)File.WriteAllBytes(Dir+"Pairs/"+file+".jpg",tex.EncodeToJPG(95));
            return tex.GetPixels32();
        }
        void Motion(int id,string name,float dt,params string[] materials){
            bool sky=materials.Length==0;
            Aim(id);
            cam.clearFlags=sky?CameraClearFlags.Skybox:CameraClearFlags.SolidColor;
            if(sky)cam.transform.rotation=Quaternion.Euler(-17f,6f,0);
            foreach(var r in all)r.forceRenderingOff=sky||!materials.Contains(r.sharedMaterial.name);
            var a=Read(2,name+"-A");
            var b=Read(2+dt,name+"-B");
            var c=Read(2);
            int changed=0,silhouette=0,repeat=0,area=0;
            bool Lit(Color32 p)=>p.r+p.g+p.b>48;
            for(int i=0;i<a.Length;i++){
                if(Lit(a[i]))area++;
                if(Lit(a[i])!=Lit(b[i]))silhouette++;
                if(Gap(a[i],b[i])>15)changed++;
                if(Gap(a[i],c[i])>15)repeat++;
            }
            Check(area>1000&&changed>(sky?5000:250),name+" over "+dt+" s, "+changed+" changed pixels, initial coverage "+area);
            if(!sky)Check(silhouette>100,name+" silhouette moved, "+silhouette+" pixels");
            Check(repeat==0,name+" rewind, residual pixels "+repeat);
        }
        try{
            Motion(22,"Clouds",12);
            // Only the skybox is visible here. Keep the solar disc, the
            // painted upper vapour trail and the horizon out of cloud drift.
            var skyAim=cam.transform.rotation;
            float angle=cam.fieldOfView;
            var sun=new Vector3(.48294f,.41572f,.77067f).normalized;
            cam.transform.rotation=Quaternion.LookRotation(sun);
            cam.fieldOfView=4;
            Vector2 SunCentre(Color32[] frame){
                int n=0;double sx=0,sy=0;
                for(int i=0;i<frame.Length;i++){
                    var p=frame[i];
                    if(p.r<253||p.g<253||p.b<253)continue;
                    sx+=i%W+.5;sy+=i/W+.5;n++;
                }
                if(n<10000)throw new Exception("Solar disc not visible in controlled view");
                return new Vector2((float)(sx/n),(float)(sy/n));
            }
            float worstSun=0;
            foreach(var t in new[]{0f,14f,28f,56f,84f,112f,150f,392f,720f}){
                worstSun=Mathf.Max(worstSun,Vector2.Distance(SunCentre(Read(t)),new Vector2(W/2,H/2)));
            }
            Check(worstSun<1f,"Solar disc centre in 9 samples over 720 seconds, max offset "+worstSun.ToString("F3")+" px");
            cam.transform.rotation=Quaternion.Euler(-34f,32f,0);
            cam.fieldOfView=5f;
            var high=Read(0);
            var mid=Read(7);
            int upperChanges=0;
            for(int i=0;i<high.Length;i++)if(Gap(high[i],mid[i])>3)upperChanges++;
            Check(upperChanges==0,"High vapour trail at maximum crossfade, changed pixels "+upperChanges);
            cam.fieldOfView=angle;
            foreach(int yaw in new[]{0,90,180,270}){
                cam.transform.rotation=Quaternion.Euler(0,yaw,0);
                var left=Read(0);var right=Read(7);int differences=0;
                for(int i=W*(H/2-4);i<W*(H/2+4);i++)if(Gap(left[i],right[i])>3)differences++;
                Check(differences==0,"Fixed horizon at "+yaw+" degrees, changed pixels "+differences);
            }
            cam.transform.rotation=skyAim;
            foreach(float t in new[]{14f,28f,56f,112f,560f}){
                var before=Read(t-1f/60);var at=Read(t);var after=Read(t+1f/60);
                int spikes=0,maxGap=0;
                for(int i=0;i<at.Length;i++){
                    int gap=Math.Max(Gap(before[i],at[i]),Gap(at[i],after[i]));
                    maxGap=Math.Max(maxGap,gap);if(gap>24)spikes++;
                }
                Check(spikes==0,"Cloud phase wrap "+t+" seconds, adjacent frame RGB sum above 24 at "+spikes+" pixels, maximum "+maxGap);
            }
            // Keep the camera rigidly attached to the trawler. The camera
            // rotates around the hull pivot instead of tracking screen pixels.
            // This separates moving black strokes from real depth conflicts.
            var anchor=new Vector3(-6.72f,-1.156f,-25.139f);
            var azimuth=Quaternion.Euler(0,-5,0);
            var localEye=marks[15].Position-anchor;
            var view=Quaternion.LookRotation(Spot.To3(marks[15].aim)-marks[15].Position);
            cam.fieldOfView=Camera.HorizontalToVerticalFieldOfView(marks[15].angle*1.31f,cam.aspect);
            foreach(var r in all)r.forceRenderingOff=r.sharedMaterial.name!="Trawler" && r.sharedMaterial.name!="Minato";
            cam.clearFlags=CameraClearFlags.SolidColor;
            int unstablePrint=0,registered=0,inkMin=255,inkMax=0;
            Color32[] original=null;
            for(int j=0;j<48;j++){
                float t=8+j/60f;
                float lift=.064f*Mathf.Sin(t*1.434f+1.29f)+.021f*Mathf.Sin(t*2.133f-.73f);
                float pitch=.019f*Mathf.Sin(1.426f*t-.27f)+.006f*Mathf.Sin(t*2.133f+.5f);
                float roll=.043f*Mathf.Sin(1.789f*t+.03f)+.011f*Mathf.Cos(1.434f*t);
                float yaw=.0094f*Mathf.Sin(.519f*t);
                var q=Quaternion.AngleAxis(-yaw*Mathf.Rad2Deg,Vector3.up)*
                    Quaternion.AngleAxis(pitch*Mathf.Rad2Deg,Vector3.forward)*Quaternion.AngleAxis(roll*Mathf.Rad2Deg,Vector3.right);
                var pos=anchor+new Vector3(.039f*Mathf.Sin(.773f*t),lift,.077f*Mathf.Sin(.631f*t-1.99f));
                cam.transform.SetPositionAndRotation(pos+q*localEye,q*view);
                var img=Read(t);
                if(original==null){original=img;continue;}
                for(int x=-22;x<=22;x++)for(int y=-4;y<=4;y++){
                    var p=cam.WorldToScreenPoint(pos+q*azimuth*new Vector3(.995f+.023f*x,.952f+.022f*y,.855f));
                    if(p.x<0||p.y<0||p.x>=W||p.y>=H||p.z<0)continue;
                    int k=(int)p.y*W+(int)p.x;
                    registered++;
                    inkMin=Math.Min(inkMin,original[k].g);
                    inkMax=Math.Max(inkMax,original[k].g);
                    if(Gap(img[k],original[k])>48)unstablePrint++;
                }
            }
            Check(registered==19035&&inkMax-inkMin>65&&unstablePrint==0,"Trawler name, rigid camera, ink range "+inkMin+" to "+inkMax+", "+registered+" samples with "+unstablePrint+" RGB differences above 48");
            Motion(10,"Canopy",1.24f,"Camphor","Komorebi","Sprig");
            Motion(11,"Hydrangea",1.31f,"Foliage");
            Motion(12,"Cosmos",1.31f,"Foliage");
            foreach(var r in all)r.forceRenderingOff=false;
            cam.clearFlags=CameraClearFlags.Skybox;
            // Reproject a grid on the left-hand enamel panel, well inside
            // its boundary, so moving scenery cannot count as a flash.
            Aim(14);
            var mark=marks[13];
            var points=new List<Vector3>();
            for(int k=0;k<21;k++)for(int j=0;j<13;j++)
                points.Add(new Vector3(7.7735f,1.265f+.033f*k,3.121f+.021f*j));
            var reference=new Color32[points.Count];
            var seen=new int[points.Count];
            int worst=0,unstable=0,total=0;
            string detail="";
            for(int j=0;j<=30;j++){
                float u=j/30f;
                var eye=mark.Position+Vector3.Lerp(new Vector3(-.103f,.034f,.007f),new Vector3(.164f,.011f,-.076f),u);
                var aim=Spot.To3(mark.aim)+Vector3.Lerp(new Vector3(-.149f,-.066f,-.27f),new Vector3(.442f,.084f,.176f),u);
                cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(aim-eye));
                var frame=Read(8,j%15==0?"Cab-"+j.ToString("D2"):null);
                for(int i=0;i<points.Count;i++){
                    var q=cam.WorldToScreenPoint(points[i]);
                    int x=(int)q.x,y=(int)q.y;
                    if(q.z<=0||x<0||y<0||x>=W||y>=H)continue;
                    var value=frame[y*W+x];
                    // The top edge first enters view part way through the pan.
                    // A point needs a visible reference before it can be compared.
                    if(seen[i]++==0)reference[i]=value;
                    else {
                        total++;
                        int gap=Gap(reference[i],value);
                        worst=Math.Max(gap,worst);
                        if(gap>42){
                            if(unstable<6)detail+=" pose "+j+" at "+points[i].ToString("F3")+" "+reference[i]+" -> "+value;
                            unstable++;
                        }
                    }
                }
            }
            Check(seen.Min()>=5&&total>=points.Count*25,"31 cab poses, "+total+" registered comparisons on "+points.Count+" panel points, minimum views "+seen.Min());
            if(unstable>0)log.Add(detail);
            Check(unstable==0,"No flashes over the panel interior, RGB gap > 42 at "+unstable+" samples, max "+worst);
        }finally{
            foreach(var r in all)r.forceRenderingOff=false;
            cam.RemoveCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
            cam.RemoveCommandBuffer(CameraEvent.BeforeSkybox,hold);
            hold.Dispose();cam.targetTexture=null;rt.Release();
            Object.DestroyImmediate(cam.gameObject);Object.DestroyImmediate(rt);Object.DestroyImmediate(tex);
        }
        log.Add("Failed checks: "+failed);
        File.WriteAllLines(Dir+"Breeze.txt",log);
        Debug.Log("NAGI Breeze / "+count+" checks / failed "+failed);
        if(failed>0)throw new Exception("Inspect QA/Line/Breeze.txt");
    }
}
