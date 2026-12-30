using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor.SceneManagement;
using Object=UnityEngine.Object;

// Offline mirror-input fixture. No changes to the world scene. The same
// clipped, upside-down stand-in is passed to both per-eye texture slots.
public static class NagiWaterline {
    public static void Run(){
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var dir="../QA/Waterline/"+Environment.GetEnvironmentVariable("NAGI_PASS")+"/";
        Directory.CreateDirectory(dir);
        var source=Resources.FindObjectsOfTypeAll<MeshRenderer>().Single(r=>r.name=="Tide portrait"&&r.gameObject.scene.IsValid());
        var mat=new Material(source.sharedMaterial);
        if(UnityEditor.ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Water shader error");
        var quad=new GameObject("Test waterline");
        quad.transform.SetPositionAndRotation(source.transform.position,source.transform.rotation);
        quad.transform.localScale=source.transform.lossyScale;
        quad.AddComponent<MeshFilter>().sharedMesh=source.GetComponent<MeshFilter>().sharedMesh;
        var display=quad.AddComponent<MeshRenderer>();display.sharedMaterial=mat;
        display.shadowCastingMode=ShadowCastingMode.Off;
        var mats=Object.FindObjectsOfType<MeshRenderer>(true).Select(r=>r.sharedMaterial).Concat(new[]{RenderSettings.skybox}).Where(m=>m&&m.HasProperty("_Twilight")).Distinct().ToArray();
        var rig=new GameObject("Local camera proxy");
        var ghost=new GameObject("Reflected upper body");
        const int mirrorLayer=30;
        void Part(PrimitiveType kind,float x,float y,float z,float w,float h,float d,string col,bool reflect=true){
            var item=GameObject.CreatePrimitive(kind);
            item.transform.SetParent(rig.transform,false);item.transform.localPosition=new Vector3(x,y,z);
            item.transform.localScale=new Vector3(w,h,d);
            ColorUtility.TryParseHtmlString("#"+col,out var color);
            item.GetComponent<Renderer>().sharedMaterial=new Material(Shader.Find("Unlit/Color")){color=color};
            item.GetComponent<Renderer>().shadowCastingMode=ShadowCastingMode.Off;
            if(reflect){
                var copy=Object.Instantiate(item,ghost.transform,false);
                copy.layer=mirrorLayer;
            }
        }
        Part(PrimitiveType.Sphere,0,1.38f,0,.347f,.364f,.342f,"edeefa");
        Part(PrimitiveType.Capsule,0,1.02f,0,.38f,.255f,.244f,"41455b");
        Part(PrimitiveType.Capsule,.072f,1.08f,.145f,.34f,.376f,.157f,"d5eaff");
        Part(PrimitiveType.Sphere,0,.795f,0,.477f,.32f,.345f,"333757");
        for(int j=-1;j<=1;j+=2){
            Part(PrimitiveType.Cylinder,j*.096f,.635f,0,.13f,.135f,.13f,"f1d8d1");
            Part(PrimitiveType.Cylinder,j*.096f,.25f,0,.124f,.25f,.124f,"fff3dd",false);
            Part(PrimitiveType.Capsule,j*.232f,.985f,0,.106f,.236f,.1f,"585871");
            Part(PrimitiveType.Capsule,j*.23f,.719f,0,.086f,.108f,.084f,"efc8bb");
        }
        var cam=new GameObject("Waterline proof").AddComponent<Camera>();
        cam.enabled=false;cam.allowHDR=false;cam.allowMSAA=true;cam.useOcclusionCulling=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.nearClipPlane=.026f;cam.farClipPlane=850;
        cam.renderingPath=RenderingPath.Forward;cam.aspect=16f/9;
        var hold=new CommandBuffer{name="Waterline time"};
        foreach(var ev in new[]{CameraEvent.BeforeForwardOpaque,CameraEvent.BeforeSkybox,CameraEvent.BeforeForwardAlpha})cam.AddCommandBuffer(ev,hold);
        var tex=new Texture2D(960,540,TextureFormat.RGB24,false,false);
        var rt=new RenderTexture(960,540,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,4);
        var mirror=new RenderTexture(960,540,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(mirror,1);
        void Save(string key){
            cam.Render();NagiFrame.Read(rt,tex);
            File.WriteAllBytes(dir+key+".png",tex.EncodeToPNG());
        }
        foreach(string area in new[]{"East","South"}){
            var feet=area=="East"?new Vector3(13.93f,-1.677f,19.91f):new Vector3(3.32f,-1.677f,-30.3f);
            rig.transform.position=feet;
            ghost.transform.position=feet+Vector3.up;ghost.transform.localScale=new Vector3(1,-1,1);
            foreach(string view in new[]{"Night","Day","Low","Overhead","Left","Right","OffAxis"}){
                bool low=view=="Low",high=view=="Overhead";
                float eyeOffset=view=="Left"?-.032f:view=="Right"?.032f:0f;
                float twilight=view=="Day"?0:1;
                foreach(var m in mats){
                    m.SetFloat("_Twilight",twilight);
                    if(m.HasProperty("_Sunset"))m.SetFloat("_Sunset",0);
                }
                cam.fieldOfView=low?46:54;
                var aim=feet+Vector3.up*(low?.53f:.548f);
                var pos=feet+new Vector3(.61f+eyeOffset,high?3.3f:low?.86f:2.08f,high?.635f:2.68f);
                cam.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(aim-pos));
                hold.Clear();hold.SetGlobalVector("_Time",new Vector4(.4f,8,16,24));
                hold.SetGlobalVector("_UdonNagiVisitor",new Vector4(feet.x,feet.z,0,view=="OffAxis"?0:1));
                display.enabled=false;
                cam.targetTexture=mirror;cam.cullingMask=1<<mirrorLayer;
                cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Color.clear;
                cam.Render();
                mat.SetTexture("_ReflectionTex0",mirror);mat.SetTexture("_ReflectionTex1",mirror);
                cam.cullingMask=~(1<<mirrorLayer);cam.targetTexture=rt;cam.clearFlags=CameraClearFlags.Skybox;
                Save(area+view+"Off");display.enabled=true;Save(area+view);
            }
        }
        cam.RemoveAllCommandBuffers();hold.Dispose();cam.targetTexture=null;
        Object.DestroyImmediate(quad);Object.DestroyImmediate(rig);Object.DestroyImmediate(ghost);
        Object.DestroyImmediate(cam.gameObject);Object.DestroyImmediate(tex);rt.Release();mirror.Release();
        foreach(var m in mats)if(m)m.SetFloat("_Twilight",0);
        Object.DestroyImmediate(mat);
        Debug.Log("NAGI Waterline tests completed "+dir);
    }
}