// Editor-only capture. The scene is opened as delivered. No game objects are saved.
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using VRC.SDKBase;
using VRC.SDK3.ClientSim;
using VRC.Udon;
using Object=UnityEngine.Object;

[InitializeOnLoad]
public static partial class NagiTour
{
    const string Key="Natsunagi.Tour";
    const string Frames="../Work/Frames";
    const int Rate=30, Width=1920, Height=1080;
    const int End=3465, Switch=2211;
    static Spot View(int id)=>plan.camera.Single(s=>int.Parse(s.n.Split(' ')[0])==id);
    static Camera lens;
    static RenderTexture target;
    static Texture2D pixels;
    static int frame=-24, lastFrame=-1, skips;
    static double start;
    static bool twilight;
    static float blend;
    static IslandPlan plan;
    static NagiTour(){
        if(Application.isBatchMode)EditorApplication.playModeStateChanged+=Mode;
    }
    public static void Run()=>Begin(false);
    public static void CheckMirror()=>Begin(true);
    static void Begin(bool mirrorOnly){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch capture only");
        Directory.CreateDirectory(Frames);
        Directory.CreateDirectory("../QA");
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        SessionState.SetBool(Key+".Mirror",mirrorOnly);
        SessionState.SetBool(Key,true);
        SessionState.SetInt(Key+".Exit",40);
        EditorApplication.EnterPlaymode();
    }
    static void Mode(PlayModeStateChange s){
        if(!SessionState.GetBool(Key,false))return;
        if(s==PlayModeStateChange.EnteredPlayMode){
            start=EditorApplication.timeSinceStartup;
            EditorApplication.update+=Tick;
        }
        if(s==PlayModeStateChange.EnteredEditMode){
            SessionState.SetBool(Key,false);
            var end=EditorApplication.timeSinceStartup;
            EditorApplication.update+=WhenSettled;
            void WhenSettled(){
                if(EditorApplication.isUpdating||EditorApplication.timeSinceStartup-end<2.0)return;
                EditorApplication.update-=WhenSettled;
                EditorApplication.Exit(SessionState.GetInt(Key+".Exit",40));
            }
        }
    }
    static void Setup(){
        plan=IslandAssets.LoadPlan();
        lens=new GameObject("Nagi Tour").AddComponent<Camera>();
        lens.enabled=false;
        lens.stereoTargetEye=StereoTargetEyeMask.None;
        lens.allowMSAA=true; lens.allowHDR=false;
        lens.clearFlags=CameraClearFlags.Skybox;
        lens.renderingPath=RenderingPath.Forward;
        lens.nearClipPlane=.032f; lens.farClipPlane=880;
        lens.useOcclusionCulling=true;
        lens.cullingMask=LayerMask.GetMask("Default","Water","Interactive","Environment","Pickup");
        lens.aspect=(float)Width/Height;
        target=new RenderTexture(Width,Height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(target,4);
        lens.targetTexture=target;
        pixels=new Texture2D(Width,Height,TextureFormat.RGB24,false,false);
        Time.captureFramerate=Rate;
        Debug.Log("NAGI Tour entered live ClientSim");
    }
    static void Capture(string path){
        var old=RenderTexture.active;
        try{
            lens.Render();
            NagiFrame.Read(target,pixels);
            File.WriteAllBytes(path,pixels.EncodeToJPG(97));
        }finally{RenderTexture.active=old;}
    }
    static void Press(string needle){
        Object.FindObjectsOfType<UdonBehaviour>().Single(o=>o.name.Contains(needle)).Interact();
    }
    static void Track(int n,int begin,int end,Vector3 from,Vector3 to,Vector3 focusA,Vector3 focusB,float fov){
        if(frame<begin||frame>=end)return;
        float q=(float)(frame-begin)/(end-begin-1);
        // Keep a little velocity at both sides of a cut.
        float t=Mathf.Lerp(q,Mathf.SmoothStep(0f,1f,q),.48f);
        var shot=View(n);
        lens.transform.position=shot.Position+Vector3.Lerp(from,to,t);
        lens.transform.LookAt(Spot.To3(shot.aim)+Vector3.Lerp(focusA,focusB,t));
        lens.fieldOfView=Camera.HorizontalToVerticalFieldOfView(fov,lens.aspect);
    }
    static Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
    static Rigidbody cup;
    static Vector3 startCup;
    static Quaternion angleCup;
    static float peak;
    static void TeaShot(int k){
        if(k==0){
            cup=GameObject.Find("Hold Sora").GetComponent<Rigidbody>();
            startCup=cup.position;angleCup=cup.rotation;
            cup.GetComponent<ClientSimPickupHelper>().Pickup(Networking.LocalPlayer,VRC_Pickup.PickupHand.Right,null);
            cup.isKinematic=true;
        }
        float lift=Mathf.SmoothStep(0,1,(k-10)/24f)*(1f-Mathf.SmoothStep(0,1,(k-71)/26f));
        float sway=lift*Mathf.Sin((k-34)*.127f);
        Vector3 delta=V(.077f*lift+.052f*sway,.139f*lift,-.041f*lift);
        cup.position=startCup+delta;
        cup.rotation=angleCup*Quaternion.Euler(lift*7f,0,12f*sway);
        Physics.SyncTransforms();
        var v=cup.transform.Find("Liquid").GetComponent<MeshRenderer>().sharedMaterial.GetVector("_Motion");
        peak=Mathf.Max(peak,new Vector2(v.x,v.y).magnitude);
        var p=startCup+V(0,.039f,0);
        lens.transform.position=p+V(.128f-k*.00058f,.198f,-.248f)+delta*.67f;
        lens.transform.LookAt(p+delta*.94f);
        lens.fieldOfView=Camera.HorizontalToVerticalFieldOfView(53,16f/9f);
        if(k==104){
            cup.GetComponent<ClientSimPickupHelper>().Drop(Networking.LocalPlayer);
            cup.isKinematic=false;
            Debug.Log("NAGI Tour measured tea wave "+peak);
            if(peak<.15f)throw new Exception("Liquid did not react during live shot");
        }
    }
    static void Slide(int id,int cut,Vector3 from,Vector3 to,float scale=1){
        Vector3 bias=Vector3.zero;
        float fov=View(id).angle*1.31f*scale;
        Track(id,cut*105,cut*105+105,from,to,from*.13f,to*.13f,fov);
    }
    static void Compose(){
        // One uninterrupted ClientSim session. The editor moves the camera
        // and drives the cup rigidbody. Udon supplies all world reactions.
        int k=frame%105;
        int cut=frame/105;
        var zero=Vector3.zero;
        switch(cut){
            case 0: Track(1,0,105,V(-.11f,.02f,-.25f),V(-.317f,-.01f,1.18f),V(-.132f,-.11f,0),V(.22f,.04f,1.78f),86);break;
            case 1: Slide(37,1,V(-.036f,.045f,.339f),V(.018f,-.087f,-1.34f));break;
            case 2: Slide(2,2,V(.38f,-.15f,-.14f),V(-.85f,.075f,.087f));break;
            case 3: Slide(4,3,V(.13f,.039f,-.21f),V(-.39f,-.087f,.494f));break;
            case 4: TeaShot(k);break;
            case 5:
                Slide(27,5,V(-.072f,.039f,-.068f),V(.026f,.027f,-.049f),1.13f);
                if(k==31)Press("Page forward");break;
            case 6:
                Slide(75,6,V(-.22f,.113f,.062f),V(.093f,-.048f,-.141f),.92f);
                if(k==18)Press("Pet Mugi");break;
            case 7:
                Slide(64,7,V(.017f,.121f,-.071f),V(.116f,-.065f,.007f),1.06f);
                if(k==51)Press("Stamp 1");break;
            case 8:
                Slide(65,8,V(-.026f,.063f,-.052f),V(.011f,.032f,-.018f),1.08f);
                if(k==39)Press("Stamp 2");break;
            case 9: Slide(41,9,V(-.11f,.052f,-.23f),V(.044f,-.004f,1.493f));break;
            case 10:
                Slide(43,10,V(-.191f,-.073f,-.14f),V(.091f,.029f,.022f));
                if(k==25)Press("Wish bell");break;
            case 11: Slide(50,11,V(.042f,-.12f,.11f),V(-.219f,.114f,-1.372f));break;
            case 12: Slide(46,12,V(.17f,.046f,.164f),V(-1.593f,-.035f,-.194f));break;
            case 13: Slide(47,13,V(-.63f,.011f,-.063f),V(.241f,.042f,.19f),.955f);break;
            case 14: Slide(56,14,V(.298f,.033f,-.025f),V(-1.677f,-.127f,.218f));break;
            case 15: if(k==8)Press("Feed koi");Slide(60,15,V(-.16f,.022f,-.335f),V(-.307f,-.29f,.204f),1.036f);break;
            case 16: Slide(57,16,V(.258f,.063f,.208f),V(-.817f,-.114f,.271f),.955f);break;
            case 17: Slide(102,17,V(-.361f,.113f,-.23f),V(.178f,-.03f,-.204f));break;
            case 18:
                Slide(72,18,V(.167f,-.015f,.432f),V(-.41f,.082f,-.025f),1.017f);
                if(k==17)Press("Panel · 夕照");break;
            case 19: Slide(103,19,V(-.351f,.072f,.037f),V(-1.218f,.034f,-.218f));break;
            case 20: Slide(31,20,V(-.171f,.021f,-1.276f),V(.136f,.013f,.851f));break;
            case 21: Slide(9,21,V(.138f,.013f,.846f),V(.211f,.114f,1.95f));break;
            case 22: Slide(45,22,V(.018f,.095f,-.051f),V(-.335f,-.106f,.217f));break;
            case 23:
                Slide(125,23,V(.06f,.12f,-.13f),V(.005f,.02f,-.025f));
                if(k==45)Press("Summer fireworks");
                break;
            case 24: case 25:
                Track(130,2520,2730,V(.3f,.09f,-.21f),V(-.09f,.27f,1.21f),zero,V(0,3,0),85);break;
            case 26: case 27:
                Track(128,2730,2940,V(.05f,.08f,.16f),V(-1.42f,.11f,.34f),zero,V(-2,1,0),83);break;
            case 28: case 29:
                Track(127,2940,3150,V(.35f,.16f,.13f),V(-.94f,.04f,-.19f),zero,V(3,0,0),73);break;
            case 30: case 31:
                Track(129,3150,3360,V(-.33f,.12f,.15f),V(.63f,.17f,-.49f),zero,V(1,-2,0),86);break;
            case 32: if(k==35)Press("Lamp -4.606");Slide(10,32,V(-.017f,.015f,-.148f),V(-.197f,-.115f,.113f));break;
        }
        if(frame==Switch)Press("Panel · 星夜");
        float v=RenderSettings.skybox.GetFloat("_Twilight");
        float dusk=RenderSettings.skybox.GetFloat("_Sunset");
        if(frame<Switch && v>.001f || frame>Switch+65 && v<.999f || v<blend-.001f ||
            (cut==20 && dusk<.99f))throw new Exception("Unexpected live sky state "+v+" "+dusk);
        if(v>.03f && v<.97f)twilight=true;
        blend=v;
    }

    static void Tick(){
        try{
            if(EditorApplication.timeSinceStartup-start>740)throw new TimeoutException("Tour stalled");
            if(!EditorApplication.isPlaying||!ClientSimMain.HasInstance()||Networking.LocalPlayer==null||!Networking.IsNetworkSettled)return;
            if(!lens)Setup();
            if(lastFrame==Time.frameCount)return;
            if(frame>0 && Time.frameCount>lastFrame+1)skips+=Time.frameCount-lastFrame-1;
            lastFrame=Time.frameCount;
            if(SessionState.GetBool(Key+".Wind",false)){ShootWind();return;}
            if(SessionState.GetBool(Key+".LiveShow",false)){ShootLiveShow();return;}
            if(SessionState.GetBool(Key+".Coast",false)){ShootCoast();return;}
            if(frame==-16){
                var head=Networking.LocalPlayer.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
                lens.transform.SetPositionAndRotation(head.position,head.rotation);
                lens.fieldOfView=58;
                Capture("../QA/Arrival.jpg");
                Debug.Log("NAGI Tour player head "+head.position+" "+head.rotation.eulerAngles);
                lens.transform.position=V(1.18f,1.482f,-3.28f);
                lens.transform.LookAt(plan.mirror.Position);
                lens.fieldOfView=65;
                Capture("../QA/MirrorOff.jpg");
                Press("Panel · 镜子");
            }
            if(frame==-8){
                Capture("../QA/Mirror.jpg");
                Press("Panel · 镜子");
            }
            if(frame==-1){
                Capture("../QA/MirrorRestored.jpg");
                Debug.Log("NAGI Tour mirror snapshots ready");
                if(SessionState.GetBool(Key+".Mirror",false)){Finish(0);return;}
            }
            if(frame>=0){
                Compose();
                Capture(Frames+"/"+frame.ToString("D4")+".jpg");
                if(frame%150==0)Debug.Log("NAGI Tour frame "+frame+" sky "+blend);
            }
            frame++;
            if(frame>=End){
                if(!twilight)throw new Exception("Udon transition was not observed");
                Debug.Log("NAGI Tour completed "+frame+" frames, skipped "+skips+", sky "+blend);
                Finish(0);
            }
        }catch(Exception e){Debug.LogException(e);Finish(41);}
    }
    static void Finish(int code){
        SessionState.SetBool(Key+".Wind",false);
        EndLiveShow();
        SessionState.SetBool(Key+".Coast",false);
        EditorApplication.update-=Tick;
        Time.captureFramerate=0;
        foreach(var m in Resources.FindObjectsOfTypeAll<Material>()){
            if(m && m.shader && m.shader.name.StartsWith("Natsunagi/") && m.HasProperty("_Twilight"))
                m.SetFloat("_Twilight",0);
        }
        if(lens){ lens.targetTexture=null; Object.DestroyImmediate(lens.gameObject); }
        if(target){ target.Release(); Object.DestroyImmediate(target); }
        if(pixels)Object.DestroyImmediate(pixels);
        SessionState.SetInt(Key+".Exit",code);
        EditorApplication.ExitPlaymode();
    }
}
public static class NagiMirrorCheck
{
    public static void Run()=>NagiTour.CheckMirror();
}
