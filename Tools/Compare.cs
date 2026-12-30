using System;
using System.IO;
using System.Globalization;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;
public static class NagiCompare {
    public static void Run(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        const int W=960,H=864;
        string folder="../Work/Compare/";
        Directory.CreateDirectory(folder);
        var cam=new GameObject("Fixed comparison").AddComponent<Camera>();
        cam.enabled=false;cam.allowMSAA=true;cam.allowHDR=false;cam.nearClipPlane=.03f;cam.farClipPlane=880;
        cam.useOcclusionCulling=false;cam.clearFlags=CameraClearFlags.Skybox;
        cam.stereoTargetEye=StereoTargetEyeMask.None;cam.renderingPath=RenderingPath.Forward;
        cam.aspect=W/(float)H;
        var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(rt,4);cam.targetTexture=rt;
        var tex=new Texture2D(W,H,TextureFormat.RGB24,false,false);
        var hold=new CommandBuffer{name="Locked clock"};
        cam.AddCommandBuffer(CameraEvent.BeforeForwardOpaque,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeSkybox,hold);
        cam.AddCommandBuffer(CameraEvent.BeforeForwardAlpha,hold);
        var views=NagiLine.Views();
        try{
            var invariant=CultureInfo.InvariantCulture;
            var ledger=new string[1081];
            ledger[0]="frame,shot,seconds,cameraX,cameraY,cameraZ,verticalFov";
            int last=-1;
            float previous=0;
            for(int j=0;j<1080;j++){
                // Every shot owns its time origin. The two four-second water
                // takes start on frames 600 and 840, not multiples of 240.
                int shot=j<240?1:j<600?2:j<840?3:4;
                int start=shot==1?0:shot==2?240:shot==3?600:840;
                float rate=shot==2?16f:1f;
                float t=(j-start)*(rate/60f)+(shot==3?2f:0f);
                if(shot==last&&Mathf.Abs(t-previous-rate/60f)>.00002f)
                    throw new InvalidDataException("Discontinuous clock at frame "+j);
                previous=t;last=shot;
                if(j<240){
                    var target=new Vector3(9.003f,1.047f,5.975f);
                    cam.transform.position=target+new Vector3(-.96f*Mathf.Cos(t*1.571f),.218f,-1.82f);
                    cam.transform.LookAt(target);cam.fieldOfView=33;
                }else if(j<600){
                    cam.transform.position=new Vector3(4.05f,1.687f,21.61f);
                    cam.transform.rotation=Quaternion.Euler(-15f,4,0);
                    cam.fieldOfView=51;
                }else{
                    bool bay=j<840;
                    var m=views[bay?16:21];
                    cam.transform.SetPositionAndRotation(m.Position,Quaternion.LookRotation(Spot.To3(m.aim)-m.Position));
                    cam.transform.position+=cam.transform.right*(.15f*Mathf.Sin(t*Mathf.PI*.5f));
                    if(bay)cam.transform.LookAt(new Vector3(6.2f,-1.39f,17.36f));
                    else {float a=t*.117f-1.34f;cam.transform.LookAt(new Vector3(-3+18*Mathf.Cos(a),-.29f,51+13.6f*Mathf.Sin(a)));}
                    cam.fieldOfView=bay?38:29;
                }
                var p=cam.transform.position;
                ledger[j+1]=string.Format(invariant,"{0},{1},{2:F7},{3:F7},{4:F7},{5:F7},{6:F3}",j,shot,t,p.x,p.y,p.z,cam.fieldOfView);
                hold.Clear();hold.SetGlobalVector("_Time",new Vector4(.05f*t,t,t*2,t*3));
                cam.Render();NagiFrame.Read(rt,tex);
                File.WriteAllBytes(folder+j.ToString("D4")+".jpg",tex.EncodeToJPG(97));
            }
            File.WriteAllLines(folder+"timeline.csv",ledger);
            Debug.Log("NAGI 1080 fixed timeline images / signal, clouds, pier, skiffs");
        }finally{cam.RemoveAllCommandBuffers();hold.Dispose();cam.targetTexture=null;rt.Release();
            Object.DestroyImmediate(cam.gameObject);Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);}
    }
}
