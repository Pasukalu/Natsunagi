using System;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;
public static class NagiMinami{
 public static void Run(){
  EditorSceneManager.OpenScene(IslandAssets.SceneFile);
  string folder="../QA/"+(Environment.GetEnvironmentVariable("NAGI_PASS")??"Visit")+"/";
  Directory.CreateDirectory(folder);
  var cam=new GameObject("Quayside inspection").AddComponent<Camera>();
  cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;cam.farClipPlane=820;cam.nearClipPlane=.035f;cam.useOcclusionCulling=false;
  cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
  var hold=new CommandBuffer{name="Pause waves"};
  hold.SetGlobalVector("_Time",new Vector4(.4f,8f,16f,24f));
  foreach(var e in new[]{CameraEvent.BeforeForwardOpaque,CameraEvent.BeforeSkybox,CameraEvent.BeforeForwardAlpha})cam.AddCommandBuffer(e,hold);
  var rt=new RenderTexture(960,576,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
  NagiFrame.Create(rt,4);cam.targetTexture=rt;cam.aspect=5f/3;
  var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);
  Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
  void See(string n,Vector3 p,Vector3 q,float angle){
   cam.fieldOfView=angle;cam.transform.SetPositionAndRotation(p,Quaternion.LookRotation(q-p));
   cam.Render();NagiFrame.Read(rt,tex);
   if(n!="")File.WriteAllBytes(folder+n+".jpg",tex.EncodeToJPG(96));
  }
  See("Canal",V(4.05f,1.29f,-12.8f),V(4.6f,.12f,-8.88f),47);
  See("Cover",V(4.605f,.786f,-10.533f),V(4.586f,.01f,-10.037f),49);
  See("Ring",V(.285f,-.024f,-28.145f),V(-.205f,-1.145f,-29.135f),52);
  See("Harbor",V(-6.81f,1.46f,-21.609f),V(-5.92f,1.473f,-19.389f),53);
  See("Pier",V(-14.26f,1.44f,-20.679f),V(-14.33f,3.1f,-27.5f),54);
  See("Deck",V(-14.27f,3.76f,-29.75f),V(-14.64f,3.194f,-26.887f),60);
  See("Room",V(-4.025f,1.171f,-3.438f),V(-6.26f,1.054f,-3.58f),63);
  See("Futon",V(-5.274f,1.207f,-2.339f),V(-5.836f,.698f,-5.266f),53);
  See("Garden",V(-13.332f,1.35f,-13.117f),V(-13.46f,1.388f,-9.911f),56);
  See("Stores",V(2.24f,1.37f,-12.65f),V(-1.58f,1.399f,-14.699f),61);
  See("Dye",V(.559f,1.576f,-15.698f),V(-1.625f,1.26f,-17.92f),57);
  See("Ships",V(-4.6f,1.56f,-15.85f),V(-6.337f,1.237f,-18.223f),60);
  See("Chandler",V(-5.13f,1.49f,-12.36f),V(-6.45f,1.29f,-15.34f),62);
  See("Waymark",V(-8.14f,1.56f,-13.37f),V(-8.3f,1.137f,-14.537f),46);
  See("Signal",V(5.958f,1.65f,1.957f),V(6.582f,2.1f,3.927f),45);
  See("Mailbox",V(3.885f,1.377f,4.723f),V(2.363f,.9f,4.262f),62);
  See("Carriage",V(9.12f,1.641f,-2.843f),V(8.045f,1.3f,-4.062f),74);
  See("Bowl",V(-.051f,1.62f,-17.4f),V(-.741f,1.365f,-18.54f),55);
  See("Model",V(-6.715f,1.535f,-17.43f),V(-7.361f,1.376f,-18.55f),43);
  Vector3 cap=V(-9.866f,.174f,-22.773f);
  var prev=new int[960*576];var last=new int[prev.Length];int changes=0;
  for(int k=0;k<43;k++){
   var p=cap+Quaternion.Euler(0,(k-21)*.079f,0)*V(.822f,.227f,-.06f);
   See(k==21?"Roller":"",p,cap,20);
   var c=tex.GetPixels32();
   for(int j=0;j<576;j++)for(int i=0;i<960;i++){
    if((i-480)*(i-480)+(j-288)*(j-288)>86*86)continue;
    int a=j*960+i,b=(c[a].r+c[a].g*2+c[a].b)/4,d=b-prev[a];
    if(k>1&&last[a]*d<0&&Math.Min(Math.Abs(last[a]),Math.Abs(d))>=8)changes++;
    last[a]=d;prev[a]=b;
   }
  }
  var msg="Roller cap, 43-frame orbit / opposite luma changes >=8 = "+changes;
  Debug.Log("NAGI "+msg);File.WriteAllText(folder+"Roller.txt",msg);
  cam.targetTexture=null;rt.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);cam.RemoveAllCommandBuffers();hold.Dispose();Object.DestroyImmediate(cam.gameObject);
 }
}
