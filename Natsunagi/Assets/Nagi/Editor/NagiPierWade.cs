#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using VRC.SDKBase;

public static class NagiPierWade {
    public static void Run()=>NagiStroll.Begin("PierWade");
}

public static partial class NagiStroll {
    // A real keyboard walk along the buoy line. The observer is attached
    // to the tracked head and looks at the same pier as the comparison.
    // Neither the game time nor a player transform is written by this shot.
    static IEnumerable<int> PierContinuity(){
        foreach(var f in Walk("Post and tea",1,0))yield return f;
        foreach(var f in Walk("Spawn to pier",1,5))yield return f;
        foreach(var f in To(4.212f,19.465f))yield return f;
        foreach(var f in To(4.941f,20.888f))yield return f;
        var route=plan.lagoons[0].points;
        foreach(var f in To(route[0][0],route[0][2]))yield return f;
        foreach(var f in To(route[1][0],route[1][2]))yield return f;
        foreach(var f in To(11.78f,21.44f))yield return f;
        Require(player.IsPlayerGrounded() && Mathf.Abs(player.GetPosition().y+1.677f)<.08f,"W key walk from spawn to the sand by the pier");

        const int frames=480, fps=60;
        const string dir="../Work/PierWade/";
        Directory.CreateDirectory(dir);
        Time.captureFramerate=fps;
        // A/D keeps the body facing the jetty on both legs. Flipping the
        // body 180 degrees would swing ClientSim's 10 cm eye offset in one tick.
        Log("Pier pass uses virtual A/D. Observer at tracked eye, looking at the stair foot.");
        for(int j=0;j<12;j++){Aim(player.GetPosition()+V(-5f,1.65f,0));yield return 0;}
        var camera=new GameObject("Head mounted pier observer").AddComponent<Camera>();
        camera.enabled=false;
        camera.allowMSAA=true;camera.allowHDR=false;
        camera.cullingMask=LayerMask.GetMask("Default","Water","Interactive","Environment","Pickup");
        camera.clearFlags=CameraClearFlags.Skybox;camera.useOcclusionCulling=true;
        camera.renderingPath=RenderingPath.Forward;camera.stereoTargetEye=StereoTargetEyeMask.None;
        camera.fieldOfView=42;camera.aspect=16f/9f;
        camera.nearClipPlane=.03f;camera.farClipPlane=880;
        var rt=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        var image=new Texture2D(1920,1080,TextureFormat.RGB24,false,false);
        NagiFrame.Create(rt,4);camera.targetTexture=rt;
        var ledger=new string[frames+1];
        ledger[0]="frame,unityFrame,seconds,footX,footY,footZ,eyeX,eyeY,eyeZ,lateralKey";
        float minZ=100,maxZ=-100,biggest=0;
        double time=Time.timeSinceLevelLoadAsDouble;
        int frame0=Time.frameCount;
        var foot=player.GetPosition();
        var eye=player.GetTrackingData(VRCPlayerApi.TrackingDataType.Head).position;
        int interruptions=0;float travel=0;
        try{
            for(int j=0;j<frames;j++){
                var p=player.GetPosition();
                var h=player.GetTrackingData(VRCPlayerApi.TrackingDataType.Head).position;
                double dt=Time.timeSinceLevelLoadAsDouble-time;
                if(Math.Abs(dt-j/(double)fps)>.001||Time.frameCount!=frame0+j)interruptions++;
                minZ=Mathf.Min(minZ,p.z);maxZ=Mathf.Max(maxZ,p.z);
                biggest=Mathf.Max(biggest,Vector3.Distance(eye,h));travel+=Vector3.Distance(p,foot);
                foot=p;eye=h;
                var aim=V(6.2f,-1.39f,17.36f);
                camera.transform.SetPositionAndRotation(h,Quaternion.LookRotation(aim-h));
                camera.Render();NagiFrame.Read(rt,image);
                File.WriteAllBytes(dir+j.ToString("D4")+".jpg",image.EncodeToJPG(96));
                ledger[j+1]=string.Format(CultureInfo.InvariantCulture,
                   "{0},{1},{2:F7},{3:F5},{4:F5},{5:F5},{6:F5},{7:F5},{8:F5},{9}",
                   j,Time.frameCount,dt,p.x,p.y,p.z,h.x,h.y,h.z,sidestep);
                // Short rests between the forward and return walks.
                int direction=(j>=22&&j<115)||(j>=248&&j<342)?1:
                              (j>=133&&j<228)||(j>=362&&j<454)?-1:0;
                bool step=direction>0?p.z<23.58f:direction<0&&p.z>21.45f;
                Aim(p+V(-5f,1.65f,0));
                sidestep=step?direction:0;
                yield return 0;
            }
        }finally{
            sidestep=0;Move(false);camera.targetTexture=null;rt.Release();
            UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(image);
            UnityEngine.Object.DestroyImmediate(camera.gameObject);
        }
        File.WriteAllLines("../QA/SeaGlass/PierWade.csv",ledger);
        Require(interruptions==0,"480 consecutive Unity frames at 60 Hz, one take with no shader time overrides, timing gaps "+interruptions);
        Require(travel>7.5f&&maxZ-minZ>1.95f,"Two return walks on the sand, distance "+travel.ToString("F2")+" m");
        Require(biggest<.075f,"Tracked head maximum step "+biggest.ToString("F4")+" m");
        Require(player.IsPlayerGrounded()&&Mathf.Abs(foot.y+1.677f)<.08f,"Still grounded at end of capture");
        Time.captureFramerate=30;
        foreach(var f in To(route[1][0],route[1][2]))yield return f;
        foreach(var f in To(route[0][0],route[0][2]))yield return f;
        Require(player.IsPlayerGrounded()&&player.GetPosition().y>-.1f,"Climbed back to the pier on foot");
    }
}
#endif
