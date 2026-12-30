using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using VRC.SDK3.Components;
using Object=UnityEngine.Object;
public static class NagiPierProof {
  public static void Run() {
    EditorSceneManager.OpenScene(IslandAssets.SceneFile);
    var dir="../QA/"+(Environment.GetEnvironmentVariable("NAGI_PASS")??"After")+"/";
    Directory.CreateDirectory(dir);
    var m=Resources.FindObjectsOfTypeAll<VRCMirrorReflection>().First(a=>a.gameObject.scene.IsValid());
    var so=new SerializedObject(m);var prop=so.GetIterator();
    while(prop.NextVisible(true)){
      if(prop.propertyType==SerializedPropertyType.Enum)
        Debug.Log("NAGI "+prop.name+" "+string.Join(",",prop.enumNames));
    }
    foreach(var f in m.GetType().GetFields().Where(f=>f.FieldType.IsEnum))Debug.Log("NAGI "+f.Name+" "+string.Join(" ",Enum.GetValues(f.FieldType).Cast<object>().Select(a=>a+"="+Convert.ToInt32(a))));
    Debug.Log("NAGI GFX "+SystemInfo.graphicsDeviceName+" "+SystemInfo.graphicsDeviceType+" "+QualitySettings.shadows);
    var lens=new GameObject("Walkthrough").AddComponent<Camera>();
    lens.enabled=false;lens.nearClipPlane=.03f;lens.farClipPlane=840;lens.allowHDR=false;lens.allowMSAA=true;
    lens.useOcclusionCulling=false;lens.stereoTargetEye=StereoTargetEyeMask.None;lens.renderingPath=RenderingPath.Forward;
    var rt=new RenderTexture(1104,660,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
    NagiFrame.Create(rt,4);lens.targetTexture=rt;
    var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);
    void Shot(string name,Vector3 p,Vector3 dest,float angle){
      lens.fieldOfView=angle;
      lens.transform.SetPositionAndRotation(p,Quaternion.LookRotation(dest-p));
      lens.Render();NagiFrame.Read(rt,tex);File.WriteAllBytes(dir+name+".jpg",tex.EncodeToJPG(95));
    }
    Shot("Moor",new Vector3(-8.56f,1.14f,-21.948f),new Vector3(-10.026f,.205f,-22.816f),57);
    Shot("Eye",new Vector3(-9.108f,.654f,-21.67f),new Vector3(-9.77f,.16f,-22.202f),47);
    Shot("Stern",new Vector3(-11.429f,.615f,-23.04f),new Vector3(-10.61f,-.34f,-24.446f),44);
    Shot("ForwardRope",new Vector3(-2.55f,1.112f,-21.752f),new Vector3(-3.182f,.319f,-22.937f),55);
    Shot("Fore",new Vector3(-1.269f,1.03f,-21.94f),new Vector3(-1.573f,.138f,-23.686f),61);
    Shot("MoorSide",new Vector3(-11.01f,.526f,-23.357f),new Vector3(-9.849f,.011f,-22.636f),55);
    Shot("West",new Vector3(-6.15f,1.224f,-3.354f),new Vector3(-44,2.14f,-3.9f),56);
    Shot("BedView",new Vector3(-6.421f,1.022f,-3.453f),new Vector3(-46,2.21f,-17.39f),62);
    Shot("Window",new Vector3(-7.725f,1.358f,-3.17f),new Vector3(-60,3.43f,1.2f),45);
    Shot("Round",new Vector3(-13.265f,1.693f,-9.67f),new Vector3(-31f,2.125f,1.137f),57);
    Shot("Tea",new Vector3(-3.34f,1.195f,.63f),new Vector3(-3.31f,2.119f,27f),56);
    Shot("Hills",new Vector3(-15f,1.658f,-11.315f),new Vector3(-62,3.34f,-9.43f),34);
    Shot("Sund",new Vector3(.357f,1.315f,-12.53f),new Vector3(.342f,1.231f,-11.53f),40);
    Shot("Fruit",new Vector3(-.476f,.588f,-12.497f),new Vector3(-.621f,.167f,-11.956f),44);
    Shot("Shelf",new Vector3(-3.76f,.805f,-12.888f),new Vector3(-3.781f,.79f,-11.73f),55);
    Shot("ShelfLow",new Vector3(-3.465f,.41f,-12.699f),new Vector3(-3.37f,.36f,-11.747f),47);
    lens.targetTexture=null;rt.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);
    Debug.Log("NAGI Pier views written "+dir);
  }
}
