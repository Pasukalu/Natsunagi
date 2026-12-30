using UnityEngine;
using UnityEditor.SceneManagement;
using System.IO;
using System.Linq;
using static IslandAssets;
public static class NagiModelSurvey {
    public static void Run(){
        EditorSceneManager.OpenScene(SceneFile);
        var plan=LoadPlan();
        var cam=new GameObject("Survey Camera").AddComponent<Camera>();
        cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;cam.farClipPlane=820;
        cam.nearClipPlane=.024f;cam.useOcclusionCulling=false;cam.stereoTargetEye=StereoTargetEyeMask.None;
        const int w=360,h=216;
        var rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,4);cam.targetTexture=rt;cam.aspect=(float)w/h;
        var frame=new Texture2D(w,h,TextureFormat.RGB24,false,false);
        var page=new Texture2D(w*4,h*3,TextureFormat.RGB24,false,false);
        var dest="../QA/"+(System.Environment.GetEnvironmentVariable("NAGI_SURVEY")??"Survey")+"/";
        Directory.CreateDirectory(dest);
        int j=0;
        foreach(int id in new[]{1,2,3,4,5,6,11,14,15,21,23,28,
                7,8,13,16,25,30,36,37,38,39,41,43,
                46,47,48,51,55,56,57,58,60,64,69,70,
                71,72,74,75,76,100,102,104,122,124,136,139}){
            var s=plan.camera.Single(k=>int.Parse(k.n.Split(' ')[0])==id);
            cam.fieldOfView=s.angle;cam.transform.SetPositionAndRotation(s.Position,Quaternion.LookRotation(Spot.To3(s.aim)-s.Position));
            cam.Render();NagiFrame.Read(rt,frame);
            page.SetPixels32(j%4*w,(2-j%12/4)*h,w,h,frame.GetPixels32());
            if(++j%12==0)File.WriteAllBytes(dest+"Survey"+(j/12)+".jpg",page.EncodeToJPG(94));
        }
        cam.targetTexture=null;rt.Release();Object.DestroyImmediate(cam.gameObject);
        Object.DestroyImmediate(page);Object.DestroyImmediate(frame);Object.DestroyImmediate(rt);
        Debug.Log("NAGI Inspected "+j+" cameras");
    }
}
