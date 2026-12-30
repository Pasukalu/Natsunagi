using System;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using Object=UnityEngine.Object;

// Repeatable images of the problem areas at player height. No camera or
// helper object is serialized. The light and clock are identical for A/B.
public static class NagiShiosaiProof
{
    static Vector3 P(float a,float b,float c)=>new Vector3(a,b,c);
    static Camera cam;
    static string dir;
    static Material[] mats;
    static CommandBuffer hold;
    static void TimeAt(float t){
        hold.Clear();
        hold.SetGlobalVector("_Time",new Vector4(t*.05f,t,2*t,3*t));
    }
    static void Light(int state){
        foreach(var m in mats){
            m.SetFloat("_Twilight",state==2?1:0);
            if(m.HasProperty("_Sunset"))m.SetFloat("_Sunset",state==1?1:0);
        }
    }
    static void Target(int w,int h,int aa,Action<Texture2D> draw){
        var target=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(target,aa);
        cam.targetTexture=target;cam.aspect=(float)w/h;
        var tex=new Texture2D(w,h,TextureFormat.RGB24,false,false);
        try{draw(tex);}finally{
            cam.targetTexture=null;target.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(target);
        }
    }
    static void At(Vector3 eye,Vector3 to,float fov){
        cam.ResetProjectionMatrix();cam.fieldOfView=fov;
        cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(to-eye));
    }
    static void Read(Texture2D tex){
        cam.Render();NagiFrame.Read(cam.targetTexture,tex);
    }
    static void Shot(string name,Vector3 eye,Vector3 to,float fov,int w=1440,int h=810,int aa=4){
        Target(w,h,aa,tex=>{
            At(eye,to,fov);Read(tex);
            File.WriteAllBytes(dir+name+".jpg",tex.EncodeToJPG(98));
        });
    }
    static void Details(){
        for(int i=0;i<3;i++){
            Light(i);
            string k=new[]{"Day","Sunset","Night"}[i];
            Shot("Guide"+k,P(4.95f,1.27f,-4.34f),P(3.432f,1.12f,-4.18f),55);
            Shot("Return"+k,P(3.131f,1.56f,-17.7f),P(1.55f,2.062f,-16.96f),48);
            Shot("Eaves"+k,P(5.006f,1.54f,.74f),P(3.548f,2.55f,.62f),44);
            Shot("Hydrangea"+k,P(4.694f,1.14f,.782f),P(3.394f,.765f,.846f),46);
            Shot("Machine"+k,P(.359f,1.361f,-12.646f),P(.211f,1.312f,-11.571f),46);
            Shot("GardenBed"+k,P(-11.279f,1.19f,-10.607f),P(-10.157f,.47f,-9.648f),56);
            Shot("Mugi"+k,P(-5.29f,1.253f,.148f),P(-5.527f,1.097f,-.462f),43);
            Shot("HarbourLight"+k,P(4.356f,1.368f,-27.507f),P(2.362f,3.572f,-25.106f),42);
            Shot("JettyFloat"+k,P(12.389f,.13f,22.442f),P(14.031f,-1.145f,23.537f),53);
            Shot("Bay"+k,P(4.602f,1.482f,12.838f),P(5.41f,1.575f,34.301f),61);
            Shot("Interior"+k,P(.147f,1.29f,-1.836f),P(-3.192f,1.241f,.497f),65);
            Shot("Terrace"+k,P(-14.12f,3.64f,-28.39f),P(.78f,4.81f,-45.45f),48);
            Shot("Cape"+k,P(-14.1f,3.75f,-28.61f),P(-70,4,-32),45);
            Shot("Bedroom"+k,P(-6.46f,1.47f,-3.46f),P(-27,2,-12),58);
            Shot("TeaWindow"+k,P(-3.77f,1.4f,.91f),P(-5.1f,1.73f,17),59);
            Shot("Port"+k,P(4.617f,1.433f,-18.315f),P(3.117f,1.163f,-27.93f),63);
        }
        Light(0);
        Shot("MugiFace",P(-5.322f,1.16f,-.032f),P(-5.387f,1.126f,-.313f),48);
        Shot("MugiSide",P(-6.23f,1.312f,-.124f),P(-5.56f,1.097f,-.46f),43);
        Shot("MugiBack",P(-5.896f,1.981f,-.548f),P(-5.57f,1.05f,-.47f),45);
        Shot("GuideLow",P(4.647f,.966f,-4.825f),P(3.532f,1.091f,-4.13f),58);
        Shot("GuideSide",P(4.922f,1.56f,-5.347f),P(3.537f,1.196f,-4.34f),51);
        Shot("BellGarden",P(-4.311f,1.488f,6.1f),P(-4.46f,2.28f,7.72f),53);
        Shot("Vines",P(3.846f,1.975f,-.318f),P(3.602f,2.544f,.598f),49);
        Shot("Ferns",P(-11.149f,.717f,-9.987f),P(-10.427f,.342f,-9.644f),46);
        Shot("Courtyard",P(-12.262f,1.19f,-17.732f),P(-14.22f,.58f,-15.976f),56);
        Shot("LanternDetail",P(2.031f,1.065f,-27.354f),P(2.362f,3.67f,-25.106f),43);
        Shot("LanternRear",P(1.931f,1.488f,-22.39f),P(2.36f,2.42f,-25.12f),76);
    }
    static void Districts(){
        var desired=new[]{1,5,6,7,8,19,27,28,29,36,37,38,39,42,46,47,48,49,50,51,54,56,58,60,62,64,70,76,101,102};
        foreach(var spot in IslandAssets.LoadPlan().camera){
            int id=int.Parse(spot.n.Split(' ')[0]);
            if(!desired.Contains(id))continue;
            for(int i=0;i<3;i++){
                Light(i);TimeAt(8);
                Shot(id.ToString("D3")+"_"+i,spot.Position,Spot.To3(spot.aim),spot.angle,1024,576);
            }
        }
        Light(0);
    }
    static void Street(){
        Shot("Address",P(1.48f,1.152f,-13.25f),P(.602f,1.41f,-14.904f),57);
        Shot("Dyer",P(.698f,1.62f,-13.097f),P(.506f,1.415f,-14.968f),54);
        Shot("Stamp",P(-4.422f,1.106f,-12.843f),P(-4.432f,1.358f,-14.88f),55);
        Shot("StampHigh",P(-4.89f,1.68f,-13.42f),P(-4.497f,1.32f,-14.88f),58);
        Shot("Labels",P(-3.284f,1.157f,-21.278f),P(-3.874f,1.611f,-19.55f),59,1920,1010);
        Shot("West",P(-4.946f,1.555f,-20.342f),P(-5.121f,1.525f,-19.538f),40,1360,765);
        Shot("East",P(-3.097f,1.425f,-20.347f),P(-2.932f,1.514f,-19.56f),38,1360,765);
        Shot("Cover",P(-.202f,.849f,-14.153f),P(-.717f,.012f,-13.549f),43,1280,800);
        Shot("Path",P(3.736f,1.43f,-11.285f),P(4.586f,0,-10.037f),66);
        Shot("Rug",P(-.056f,1.125f,.133f),P(-2.633f,-.029f,.147f),58);
        Shot("Braid",P(-.122f,.79f,.433f),P(-1.062f,.075f,.201f),44);
        Shot("Flowers",P(4.581f,1.292f,-6.834f),P(2.671f,.532f,-7.29f),42,1120,864);
        Shot("Camphor",P(-5.746f,1.32f,4.731f),P(-7.808f,.644f,5.841f),43);
        Shot("Garden",P(-1.881f,1.617f,3.781f),P(-1.73f,.697f,6.135f),48);
        Shot("Corner",P(4.755f,1.219f,4.226f),P(5.957f,.684f,5.99f),42);
        Shot("Tunnel",P(5.637f,1.22f,-20.146f),P(8.744f,5.712f,-44.32f),11.1f,1350,750);
        Shot("Portal",P(8.522f,1.43f,-34.787f),P(9.003f,4.326f,-44.396f),43);
        Light(2);
        Shot("LabelsNight",P(-4.051f,1.616f,-21.24f),P(-4.052f,1.597f,-19.55f),55);
        Light(0);
    }
    static void Sea(){
        var echo=GameObject.Find("Water reflections/SeaEcho").GetComponent<Renderer>();
        var surface=GameObject.Find("10 Horizon/Sea").GetComponent<Renderer>();
        var clear=GameObject.Find("Water reflections/CleanWater").GetComponent<Renderer>();
        Vector3 a=P(-.997f,-.519f,-28.167f),b=P(.645f,-1.044f,-29.437f);
        Vector3 c=P(.968f,-.432f,-30.056f),d=P(2.818f,-1.636f,-31.916f);
        Shot("Rings",a,b,60,1920,1010);
        Shot("Water",c,d,60,1920,1010);
        Shot("Basin",P(-.675f,-.158f,-28.568f),P(.244f,-1.584f,-29.111f),66);
        Shot("Jetty",P(12.206f,-.388f,22.251f),P(14.386f,-1.36f,23.157f),62);
        Shot("Channel",P(3.828f,.765f,-24.412f),P(2.267f,-1.378f,-30.215f),64);
        Shot("Seaward",P(4.331f,1.461f,16.375f),P(14.963f,-.961f,22.154f),56);
        Shot("Reef",P(4.324f,-.496f,-30.112f),P(3.652f,-1.581f,-30.276f),61);
        echo.enabled=false;
        Shot("RingsNoEcho",a,b,60,1920,1010);
        Shot("WaterNoEcho",c,d,60,1920,1010);
        surface.enabled=false;clear.enabled=false;
        Shot("RingsDry",a,b,60,1920,1010);
        Shot("WaterDry",c,d,60,1920,1010);
        surface.enabled=true;clear.enabled=true;echo.enabled=true;
        Light(1);Shot("Sunset",a,b,60);Light(2);Shot("Night",a,b,60);
        Light(0);
        for(int k=0;k<4;k++){
            TimeAt(10.121f+.033333f*k);
            Shot("Moment"+k,c,d,60,960,540);
        }
        TimeAt(8);
    }
    static void Sweep(){
        var lines=new StringBuilder();
        lines.AppendLine("Fixed shader clock 8 s. D3D11. Each strafe moves 0.5 mm/frame over 48 frames. A reversal requires two opposite successive luma differences both >14/255. All pixels in each crop, including edges.");
        lines.AppendLine("View,MSAA,Total,Pixels,Above3,Peak");
        void Slide(string name,Vector3 eye,Vector3 focus,float fov,int w,int h){
            foreach(int aa in new[]{1,4})Target(w,h,aa,tex=>{
                At(eye,focus,fov);
                int[] last=new int[w*h],prev=new int[w*h],count=new int[w*h];
                for(int k=0;k<48;k++){
                    cam.transform.position=eye+cam.transform.right*((k-24)*.0005f);
                    Read(tex);
                    if(k==24&&aa==4)File.WriteAllBytes(dir+name+".png",tex.EncodeToPNG());
                    var pix=tex.GetPixels32();
                    for(int j=0;j<pix.Length;j++){
                        int value=(pix[j].r+2*pix[j].g+pix[j].b)/4;
                        int diff=value-prev[j];
                        if(k>=2&&diff*last[j]<0&&Math.Min(Math.Abs(diff),Math.Abs(last[j]))>14)count[j]++;
                        prev[j]=value;last[j]=diff;
                    }
                }
                lines.AppendLine($"{name},{aa},{count.Sum()},{count.Count(n=>n>0)},{count.Count(n=>n>3)},{count.Max()}");
            });
        }
        Slide("TunnelCrop",P(5.637f,1.22f,-20.146f),P(8.744f,5.81f,-44.32f),9.3f,560,284);
        Slide("TunnelMid",P(8.18f,1.432f,-32.34f),P(9.003f,5.689f,-44.32f),18.42f,928,450);
        Slide("WestJoint",P(6.57f,1.402f,-22.592f),P(6.575f,6.111f,-44.358f),5.41f,192,342);
        Slide("EastJoint",P(6.57f,1.402f,-22.592f),P(11.439f,6.111f,-44.358f),5.41f,192,342);
        Slide("TowerRoof",P(4.356f,1.368f,-27.507f),P(2.362f,4.175f,-25.106f),15,512,320);
        Slide("TowerTrim",P(2.031f,1.065f,-27.354f),P(2.362f,3.57f,-25.106f),21,400,400);
        Slide("TowerPlinth",P(1.931f,1.181f,-22.39f),P(2.362f,.53f,-25.106f),25,524,256);
        File.WriteAllText(dir+"Tunnel.csv",lines.ToString());
        Debug.Log("NAGI "+lines);
    }
    public static void Run(){
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        dir="../QA/Shiosai/"+(Environment.GetEnvironmentVariable("NAGI_PASS")??"Current")+"/";
        Directory.CreateDirectory(dir);
        cam=new GameObject("Shiosai verification").AddComponent<Camera>();
        cam.enabled=false;cam.allowHDR=false;cam.allowMSAA=true;
        cam.useOcclusionCulling=false;cam.nearClipPlane=.02f;cam.farClipPlane=840;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        hold=new CommandBuffer{name="Freeze wave and wind clocks"};TimeAt(8);
        foreach(var ev in new[]{CameraEvent.BeforeForwardOpaque,CameraEvent.BeforeSkybox,CameraEvent.BeforeForwardAlpha})cam.AddCommandBuffer(ev,hold);
        mats=Object.FindObjectsOfType<MeshRenderer>(true).Select(r=>r.sharedMaterial)
            .Concat(new[]{RenderSettings.skybox}).Where(m=>m&&m.HasProperty("_Twilight")).Distinct().ToArray();
        try{
            Debug.Log("NAGI "+SystemInfo.graphicsDeviceName+" "+SystemInfo.graphicsDeviceType+" "+QualitySettings.shadows);
            string test=Environment.GetEnvironmentVariable("NAGI_DETAIL")??"all";
            Light(0);
            if(test=="inlet"){
                Details();Light(0);
                var koi=mats.Where(m=>m.name=="Carp"||m.name=="Pool").ToArray();
                if(koi.Length!=2)throw new Exception("Missing feeding materials");
                for(int j=0;j<5;j++){
                    float a=4.45f+new[]{-.42f,-.19f,0,.12f,.31f}[j];
                    TimeAt(8+a);
                    foreach(var m in koi)m.SetFloat("_Feast",a);
                    Shot("Nibble"+j,P(-13.54f,1.56f,-16.84f),P(-13.626f,.16f,-16.287f),48,1120,816);
                }
                foreach(var m in koi)m.SetFloat("_Feast",-1);
            }
            if(test=="districts")Districts();
            if(test=="all"||test=="details")Details();
            if(test=="all"||test=="street")Street();
            if(test=="all"||test=="sea")Sea();
            if(test=="all"||test=="sweep")Sweep();
            if(mats.Any(m=>!m.shader.isSupported||ShaderUtil.ShaderHasError(m.shader)))throw new Exception("Material failed shader check");
        }finally{
            Light(0);cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(cam.gameObject);
        }
        Debug.Log("NAGI Shiosai proof complete "+dir);
    }
}
