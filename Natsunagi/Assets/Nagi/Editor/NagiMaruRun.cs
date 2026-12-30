using System;
using System.Linq;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.Rendering;
using VRC.SDK3.Components;
using Object=UnityEngine.Object;

public static class NagiBrightTest {
    public static void Run(){
        NagiPierCheck.PortraitBindings();
        NagiCheck.Run();
        NagiStroll.Begin("Waterlight");
    }
}
public static class NagiLightTest {public static void Run()=>NagiStroll.Begin("Waterlight");}
public static class NagiMaruRun { public static void Run()=>NagiStroll.Begin("MaruWade"); }
public static partial class NagiStroll {
    static IEnumerable<int> MaruWalk(){
        foreach(var f in Walk("Post and tea",1,0))yield return f;
        foreach(var f in Walk("Platform to the port"))yield return f;
        Vector3[] pts={
            V(1.491f,0,-21.663f),V(1.478f,0,-22.995f),V(1.075f,0,-23.55f),V(.693f,0,-23.854f),
            V(-1.13f,-.778f,-24.039f),V(-1.13f,-.778f,-25.095f),V(-1.13f,-1.677f,-27.69f),V(-.828f,-1.677f,-28.839f)
        };
        IEnumerable<int> CheckWay(Vector3[] path,string prefix){
            foreach(var point in path){
                foreach(var f in To(point.x,point.z))yield return f;
                var p=player.GetPosition();
                Require(Mathf.Abs(p.y-point.y)<.148f && player.IsPlayerGrounded(),prefix+" grounded "+p.ToString("F3"));
            }
        }
        foreach(var f in CheckWay(pts,"Descent"))yield return f;
        Require(Find("Tide portrait")!=null,"Sea avatar capture enabled in shallows");
        Require(Read(Find("31 Tide pools"),"steps")>0,"Footsteps heard in second entrance");
        foreach(var f in CheckWay(pts.Reverse().Skip(1).ToArray(),"Return from cove"))yield return f;
        Vector3[] boat={V(-7.708f,0,-21.34f),V(-7.71f,0,-22.509f),V(-7.712f,-.545f,-24.51f),
            V(-7.725f,-.545f,-25.143f),V(-7.064f,-.545f,-25.136f),V(-8.347f,-.545f,-25.192f)};
        foreach(var f in CheckWay(boat,"Boarding"))yield return f;
        foreach(var f in CheckWay(boat.Reverse().Skip(1).ToArray(),"Disembarking"))yield return f;
        Require(Find("Rain portrait")!=null,"Puddle capture enabled on quay");
        Require(Shader.GetGlobalVector("_UdonNagiSoleA").w>0,"Ground contact updated by local Udon");
        foreach(var f in To(3.815f,-21.346f))yield return f;
        foreach(var f in To(5.601f,-21.528f))yield return f;
        foreach(var f in Wade(plan.lagoons[1]))yield return f;
        foreach(var f in Walk("Platform to the port",4,0))yield return f;
    }
}
public static class NagiPierCheck {
    public static void Run(){
        PortraitBindings(); NagiDistance.Run();
        NagiPierProof.Run();
        ShadowProof();
        NagiCheck.Run();
    }
    public static void PortraitBindings(){ 
        if(!EditorApplication.isPlaying)EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        foreach(var m in Object.FindObjectsOfType<VRCMirrorReflection>(true).Where(o=>o.name.EndsWith(" portrait"))){
            var so=new SerializedObject(m); var p=so.FindProperty("customShader");
            var mat=m.GetComponent<Renderer>().sharedMaterial;
            int mode=m.name=="Tide portrait"?0:m.name=="Rain portrait"?1:2;
            var shader=Shader.Find("Natsunagi/Water Portrait"+(mode==0?"":mode==1?" Paving":" Pond"));
            Debug.Log("NAGI Mirror "+m.name+" custom "+p.type+" active="+m.gameObject.activeSelf+" layers="+m.m_ReflectLayers.value+" shader="+mat.shader.name+" flags="+so.FindProperty("cameraClearFlags").intValue+" size="+so.FindProperty("mirrorResolution").intValue);
            p.objectReferenceValue=shader;
            so.ApplyModifiedPropertiesWithoutUndo();
            mat.shader=shader; mat.SetFloat("_SurfaceDepth",mode==2?4:8);
            mat.SetFloat("_Gate",mode==0?64:mode==1?32:0);
            mat.SetFloat("_Mode",mode);mat.renderQueue=mode==0?2458:mode==1?2466:2989;
            EditorUtility.SetDirty(mat);
            EditorUtility.SetDirty(m);
        }
        AssetDatabase.SaveAssets();EditorSceneManager.SaveScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene());
    }
    public static void ShadowProof(){
        if(!EditorApplication.isPlaying)EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var dir="../QA/"+(Environment.GetEnvironmentVariable("NAGI_PASS")??"After")+"/";
        Directory.CreateDirectory(dir);
        var cam=new GameObject("Moving lens").AddComponent<Camera>();
        cam.enabled=false;cam.nearClipPlane=.03f;cam.farClipPlane=820;cam.allowHDR=false;cam.allowMSAA=false;cam.useOcclusionCulling=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        var hold=new CommandBuffer{name="Stop waves"};
        hold.SetGlobalVector("_Time",new Vector4(.4f,8,16,24));
        cam.AddCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeSkybox,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeForwardAlpha,hold);
        var rt=new RenderTexture(864,540,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,1);cam.targetTexture=rt;
        var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);
        var rig=new GameObject("Stand-in");
        var paint=new Material(Shader.Find("Standard")){color=new Color(.95f,.11f,.04f)};
        void Part(PrimitiveType kind,Vector3 p,Vector3 sz){
            var part=GameObject.CreatePrimitive(kind);
            part.transform.SetParent(rig.transform,false);part.layer=9;
            part.transform.localPosition=p;part.transform.localScale=sz;
            part.GetComponent<Renderer>().sharedMaterial=paint;
        }
        Part(PrimitiveType.Sphere,new Vector3(0,1.639f,0),Vector3.one*.31f);
        Part(PrimitiveType.Capsule,new Vector3(0,1.107f,0),new Vector3(.47f,.414f,.281f));
        for(int j=-1;j<=1;j+=2){
            Part(PrimitiveType.Capsule,new Vector3(j*.294f,1.19f,0),new Vector3(.127f,.326f,.127f));
            Part(PrimitiveType.Capsule,new Vector3(j*.118f,.424f,0),new Vector3(.165f,.428f,.165f));
        }
        void Shoot(string name, Vector3 eye, Vector3 aim,float angle){
            cam.fieldOfView=angle;cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(aim-eye));
            cam.Render();NagiFrame.Read(rt,tex);File.WriteAllBytes(dir+name+".jpg",tex.EncodeToJPG(95));
        }
        void Shadow(Vector3 p,Vector3 eye,string prefix){
            rig.transform.position=p;
            var sun=RenderSettings.sun;
            sun.shadows=LightShadows.None;
            Shoot(prefix+"No",eye,p-new Vector3(.66f,-.108f,1.24f),53);
            sun.shadows=LightShadows.Soft;
            Shoot(prefix+"Yes",eye,p-new Vector3(.66f,-.108f,1.24f),53);
        }
        // A caster at quay height, with only open water below its projected silhouette.
        foreach(var body in rig.GetComponentsInChildren<Renderer>())body.shadowCastingMode=ShadowCastingMode.ShadowsOnly;
        rig.transform.position=new Vector3(23f,.01f,0f);
        Vector3 seaEye=new Vector3(23f,1.63f,0f), seaAim=new Vector3(20.65f,-1.177f,-3.73f);
        RenderSettings.sun.shadows=LightShadows.None;
        Shoot("OffshoreNo",seaEye,seaAim,43);
        RenderSettings.sun.shadows=LightShadows.Soft;
        Shoot("OffshoreYes",seaEye,seaAim,43);
        foreach(var body in rig.GetComponentsInChildren<Renderer>())body.shadowCastingMode=ShadowCastingMode.On;
        Shadow(new Vector3(4.264f,.015f,-4.316f),new Vector3(5.738f,2.205f,-7.587f),"Road");
        Shadow(new Vector3(3.77f,.015f,12.418f),new Vector3(2.491f,2.105f,9.742f),"Pier");
        var all=Resources.FindObjectsOfTypeAll<VRCMirrorReflection>().Where(o=>o.gameObject.scene.IsValid()).ToArray();
        void Surface(string id,string tag,Vector3 anchor,Vector3 eye,Vector3 aim){
            var obj=all.First(o=>o.name==id).gameObject;
            rig.transform.position=anchor;
            obj.SetActive(false);Shoot(tag+"No",eye,aim,48);
            obj.SetActive(true);Shoot(tag+"Yes",eye,aim,48);Shoot(tag+"Yes",eye,aim,48);
            var props=new MaterialPropertyBlock();
            var render=obj.GetComponent<MeshRenderer>();render.GetPropertyBlock(props);
            var map=props.GetTexture("_ReflectionTex0")??render.sharedMaterial.GetTexture("_ReflectionTex0");Debug.Log("NAGI Shader after activation "+render.sharedMaterial.shader.name+" rq "+render.sharedMaterial.renderQueue);
            Debug.Log("NAGI "+tag+" portrait texture "+(map?map.width+" x "+map.height:"client provided")+" normal "+obj.transform.TransformDirection(obj.GetComponent<MeshFilter>().sharedMesh.normals[0]));
            obj.SetActive(false);
        }
        Surface("Tide portrait","Ocean",new Vector3(3.795f,-1.677f,-29.795f),new Vector3(4.033f,.194f,-27.132f),new Vector3(3.795f,-1.236f,-29.795f));
        Surface("Rain portrait","Rain",new Vector3(4.2f,0,-4.24f),new Vector3(4.385f,1.207f,-1.334f),new Vector3(4.2f,.09f,-4.24f));
        Surface("Koi portrait","Garden",new Vector3(-14.248f,.12f,-17.55f),new Vector3(-14.057f,1.57f,-14.227f),new Vector3(-14.15f,.137f,-17.16f));
        rig.SetActive(false);
        cam.targetTexture=null;rt.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);
        Object.DestroyImmediate(rig);Object.DestroyImmediate(paint);Object.DestroyImmediate(cam.gameObject);
        hold.Release();
    }
}


