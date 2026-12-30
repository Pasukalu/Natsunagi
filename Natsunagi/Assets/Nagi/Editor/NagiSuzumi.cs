using System;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Small fixed-time direct-to-texture probes for the eight changed sites.
public static class NagiSuzumi {
    public static void Run(){
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var folder="../QA/"+(Environment.GetEnvironmentVariable("NAGI_PASS")??"Shops")+"/";
        Directory.CreateDirectory(folder);
        var cam=new GameObject("Inspection").AddComponent<Camera>();
        cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;cam.farClipPlane=880;cam.nearClipPlane=.03f;cam.useOcclusionCulling=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        var hold=new CommandBuffer{name="Fixed light"};
        hold.SetGlobalVector("_Time",new Vector4(.4f,8,16,24));
        cam.AddCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeSkybox,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeForwardAlpha,hold);
        var rt=new RenderTexture(1000,600,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,4);cam.targetTexture=rt;cam.aspect=5f/3;
        var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);
        void Photo(string name,Vector3 p,Vector3 q,float fov){
            cam.fieldOfView=fov;
            cam.transform.SetPositionAndRotation(p,Quaternion.LookRotation(q-p));
            cam.Render();NagiFrame.Read(rt,tex);
            File.WriteAllBytes(folder+name+".jpg",tex.EncodeToJPG(95));
        }
        Photo("Aisle",new Vector3(-.092f,1.185f,-12.811f),new Vector3(-1.008f,.77f,-14.75f),43);
        Photo("Dye",new Vector3(-1.91f,1.14f,-12.19f),new Vector3(-2.05f,.87f,-14.58f),43);
        Photo("Shop",new Vector3(.784f,1.56f,-13.84f),new Vector3(.461f,1.354f,-11.46f),53);
        Photo("Ice",new Vector3(.368f,1.493f,-12.499f),new Vector3(.3f,1.283f,-11.553f),47);
        Photo("Glass",new Vector3(.91f,1.347f,-11.973f),new Vector3(.812f,1.152f,-11.603f),50);
        Photo("Citrus",new Vector3(-.342f,.699f,-12.433f),new Vector3(-.621f,.155f,-11.928f),41);
        Photo("Ceramics",new Vector3(-4.206f,1.254f,-13.523f),new Vector3(-4.49f,1.034f,-11.688f),60);
        Photo("Kiln",new Vector3(-4.165f,1.116f,-12.382f),new Vector3(-4.09f,.873f,-11.756f),42);
        Photo("Basin",new Vector3(-14.392f,1.222f,-13.405f),new Vector3(-15.55f,.609f,-12.934f),46);
        Photo("Outlet",new Vector3(-15.616f,1.021f,-17.15f),new Vector3(-15.047f,.434f,-17.63f),45);
        Photo("Stream",new Vector3(-14.41f,.934f,-17.956f),new Vector3(-15.03f,.411f,-17.589f),43);
        Photo("Bay",new Vector3(-13.475f,1.481f,-12.711f),new Vector3(-96f,8.89f,29f),29);
        Photo("Capes",new Vector3(4.294f,1.53f,23.1f),new Vector3(-78.23f,5f,68.13f),22);
        Photo("Beacon",new Vector3(4.2f,2.4f,23.2f),new Vector3(-31,7.35f,75),20);
        Photo("Street",new Vector3(-2.233f,1.648f,-13.229f),new Vector3(.82f,1.77f,-11.711f),58);
        string report="48 frames / 0.5 mm lateral steps / 4x MSAA / 1000x600 / fixed lighting / two successive opposite changes >14\n";
        void Sample(string site, Vector3 pos,Vector3 aim, float fov) {
            cam.fieldOfView=fov;cam.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(aim-pos));
            var first=new int[rt.width*rt.height];var last=new int[first.Length];var freq=new int[first.Length];
            int[] counts=new int[15];
            for(int k=0;k<48;k++){
                cam.transform.position=pos+cam.transform.right*((k-24)*.0005f);
                cam.Render();NagiFrame.Read(rt,tex);
                var c=tex.GetPixels32();
                for(int i=0;i<c.Length;i++){
                    int a=(c[i].r+2*c[i].g+c[i].b)/4,delta=a-last[i];
                    if(k>1&&delta*first[i]<0&&Math.Min(Math.Abs(delta),Math.Abs(first[i]))>14)
                        { counts[(2-i/200000)*5+(i%1000)/200]++;freq[i]++; }
                    first[i]=delta;last[i]=a;
                }
            }
            int total=0;foreach(var n in counts)total+=n;
            int many=0,peak=0; foreach(int u in freq){ if(u>=4)many++;peak=Math.Max(peak,u);}
            report+=site+" "+string.Join(" ",counts)+" total "+total+" four or more="+many+" peak="+peak+"\n";
        }
        if(Environment.GetEnvironmentVariable("NAGI_FAST")!="1"){
            Sample("Dye",new Vector3(-1.91f,1.14f,-12.19f),new Vector3(-2.05f,.87f,-14.58f),43);
            Sample("Siding",new Vector3(-1.993f,.939f,-12.746f),new Vector3(-2.336f,.525f,-15.047f),20);
            Sample("Aisle",new Vector3(-.092f,1.185f,-12.811f),new Vector3(-1.008f,.77f,-14.75f),43);
            Sample("Parfait",new Vector3(.91f,1.347f,-11.973f),new Vector3(.812f,1.152f,-11.603f),50);
            File.WriteAllText(folder+"Movement.txt",report);Debug.Log("NAGI "+report);
        }
        cam.targetTexture=null;rt.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);
        cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(cam.gameObject);
        Debug.Log("NAGI Inspection finished "+folder);
    }
}
