using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor.SceneManagement;
using Object=UnityEngine.Object;

public static class NagiShoalView {
    public static void Run(){
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var dir="../QA/"+(System.Environment.GetEnvironmentVariable("NAGI_SILL")??"SillAfter")+"/";
        Directory.CreateDirectory(dir);
        var cam=new GameObject("Shoal survey").AddComponent<Camera>();
        cam.enabled=false;cam.allowHDR=false;cam.allowMSAA=true;cam.useOcclusionCulling=false;
        cam.nearClipPlane=.03f;cam.farClipPlane=820;cam.stereoTargetEye=StereoTargetEyeMask.None;
        cam.renderingPath=RenderingPath.Forward;
        var hold=new CommandBuffer{name="Fixed water clock"};
        foreach(var e in new[]{CameraEvent.BeforeForwardOpaque,CameraEvent.BeforeSkybox,CameraEvent.BeforeForwardAlpha})cam.AddCommandBuffer(e,hold);
        Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
        void View(string label,Vector3 eye,Vector3 goal,float angle,float t=8,bool plan=false){
            hold.Clear();hold.SetGlobalVector("_Time",new Vector4(.05f*t,t,2*t,3*t));
            int w=plan?1024:1440,h=plan?1024:756;
            var rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            NagiFrame.Create(rt,plan?1:4);cam.targetTexture=rt;cam.aspect=(float)w/h;
            var tex=new Texture2D(w,h,TextureFormat.RGB24,false,false);
            cam.orthographic=plan;cam.orthographicSize=4.8f;cam.fieldOfView=angle;
            cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(goal-eye,plan?Vector3.forward:Vector3.up));
            cam.Render();NagiFrame.Read(rt,tex);
            File.WriteAllBytes(dir+label+".png",tex.EncodeToPNG());
            cam.targetTexture=null;rt.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);
        }
        if(System.Environment.GetEnvironmentVariable("NAGI_PORTAL")=="1"){
            View("Portal",V(8.46f,1.62f,-35.65f),V(9.003f,3.42f,-44.35f),53);
            View("Bore",V(9.14f,1.64f,-42.65f),V(9.03f,2.12f,-48.4f),72);
            View("Bank",V(5.38f,1.66f,-30.51f),V(9.003f,3.62f,-44.35f),41);
            View("Sign",V(9.51f,1.71f,-37.45f),V(9.003f,6.45f,-44.35f),19);
            var spawn=IslandAssets.LoadPlan().spawn;
            var start=spawn.Position+Vector3.up*1.46f;
            View("Arrival",start,start+spawn.Rotation*Vector3.forward,65);
            View("Maker",start,V(3.643f,1.49f,-3.843f),23);
            var mats=Resources.FindObjectsOfTypeAll<Material>().Where(m=>m!=null && m.shader.name.StartsWith("Natsunagi/")&&m.HasProperty("_Twilight")&&m.HasProperty("_Sunset")).ToArray();
            for(int j=0;j<3;j++){
                foreach(var m in mats){m.SetFloat("_Sunset",j==1?1:0);m.SetFloat("_Twilight",j==2?1:0);}
                View("Ridge"+j,V(-7.01f,1.46f,-3.66f),V(-36,2.54f,-4.41f),37);
                View("Hill"+j,V(-8.27f,1.54f,-4.22f),V(-48,3.5f,-17.5f),26);
                View("Lamp"+j,V(7.12f,1.47f,4.97f),V(9.037f,2.687f,3.76f),27);
                if(j==2)View("SouthLamp",V(10.516f,1.59f,-10.91f),V(9.037f,2.73f,-9.54f),29);
            }
            foreach(var m in mats){m.SetFloat("_Sunset",0);m.SetFloat("_Twilight",0);}
            cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(cam.gameObject);
            Debug.Log("NAGI Portal views complete");
            return;
        }
        if(System.Environment.GetEnvironmentVariable("NAGI_TIDE")=="1"){
            var mats=Resources.FindObjectsOfTypeAll<Material>().Where(m=>m&&m.shader.name.StartsWith("Natsunagi/")&&m.HasProperty("_Twilight")&&m.HasProperty("_Sunset")).ToArray();
            for(int j=0;j<3;j++){
                foreach(var m in mats){m.SetFloat("_Sunset",j==1?1:0);m.SetFloat("_Twilight",j==2?1:0);}
                View("East"+j,V(10.91f,.068f,20.88f),V(15.52f,-1.12f,20.12f),59);
                View("South"+j,V(5.49f,.109f,-26.90f),V(2.39f,-1.34f,-30.54f),64);
                View("Flowers"+j,V(5.28f,1.17f,-4.81f),V(3.456f,.82f,-5.744f),59);
                View("EastReef"+j,V(13.04f,-.789f,19.43f),V(14.44f,-1.58f,18.38f),54);
                View("SouthReef"+j,V(2.76f,-.708f,-30.43f),V(.86f,-1.52f,-31.22f),52);
            }
            foreach(var m in mats){m.SetFloat("_Sunset",0);m.SetFloat("_Twilight",0);}
            View("EastMap",V(14.21f,4,19.75f),V(14.21f,-2,19.75f),50,8,true);
            View("SouthMap",V(2.43f,4,-30.18f),V(2.43f,-2,-30.18f),50,8,true);
            int visitor=Shader.PropertyToID("_UdonNagiVisitor");
            foreach(bool east in new[]{true,false}){
                var spot=east?V(14.17f,-1.44f,18.67f):V(3.485f,-1.44f,-30.44f);
                var eye=spot+V(.28f,1.63f,-.622f);
                string name=east?"Jetty":"Harbour";
                foreach(int mode in new[]{0,1,2}){
                    Shader.SetGlobalVector(visitor,new Vector4(spot.x,spot.z,mode==2?1:0,mode>0?1:0));
                    View(name+"Fish"+mode,eye,spot,59,8);
                }
                Shader.SetGlobalVector(visitor,Vector4.zero);
                var target=spot+V(.596f,.01f,.27f);
                View(name+"Macro",target+V(.186f,.334f,-.45f),target,43,8);
                var site=east?V(14.04f,-1.56f,22.25f):V(2.0f,-1.56f,-29.9f);
                View(name+"Life",site+V(.27f,.78f,-.67f),site,59,8);
                foreach(var m in mats)m.SetFloat("_Twilight",1);
                Shader.SetGlobalVector(visitor,new Vector4(spot.x,spot.z,0,1));
                View(name+"Spark",eye,spot,74,12);
                Shader.SetGlobalVector(visitor,Vector4.zero);
                foreach(var m in mats)m.SetFloat("_Twilight",0);
            }
            View("FlowersNear",V(4.44f,.737f,-5.39f),V(3.502f,.456f,-5.77f),56);
            cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(cam.gameObject);
            Debug.Log("NAGI Cove views complete "+dir);
            return;
        }
        View("Scents",V(-5.37f,.933f,-4.86f),V(-5.374f,.756f,-5.432f),38);
        View("Pillows",V(-6.03f,1.43f,-3.64f),V(-6.04f,.37f,-4.86f),55);
        View("StationWall",V(3.771f,1.61f,-15.87f),V(1.39f,2.59f,-17.14f),33);
        View("Tunnel",V(8.53f,1.62f,-24f),V(9.003f,6.45f,-44.35f),13);
        View("Cab",V(6.72f,1.32f,4.17f),V(7.86f,1.027f,3.595f),28);
        for(int j=0;j<3;j++)View("Blue"+j,V(13.564f,-.445f,22.468f),V(15.053f,-1.522f,22.73f),60,8+j*1.431f);
        View("Cove",V(.968f,-.432f,-30.056f),V(2.818f,-1.636f,-31.916f),60);
        View("Pier",V(12.206f,-.388f,22.251f),V(14.386f,-1.36f,23.157f),62);
        var beds=Object.FindObjectsOfType<MeshRenderer>().Where(r=>r.sharedMaterial!=null&&r.sharedMaterial.shader.name=="Natsunagi/Seabed").ToArray();
        if(beds.Length==0)throw new System.Exception("Missing seabed");
        foreach(var r in beds)r.gameObject.layer=30;
        cam.cullingMask=1<<30;
        View("SeaFloor",V(14.251f,4,19.747f),V(14.251f,-2,19.747f),50,8,true);
        cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(cam.gameObject);
        Debug.Log("NAGI Shoal views completed "+dir);
    }
}
