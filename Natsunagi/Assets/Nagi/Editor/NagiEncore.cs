#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.Collections.Generic;
using UnityEngine;
using VRC.Udon;
using Object=UnityEngine.Object;

public static class NagiEncore { public static void Run()=>NagiStroll.Begin("Encore"); }
public static partial class NagiStroll
{
    // Draw the actual animated material twice into a fixed, isolated view.
    // Compare the occupied pixels, so a changing sky or highlight cannot
    // pass as a moving boat. Temporary layer assignment is scoped to Render.
    static bool[] Silhouette(GameObject actor,Vector3 eye,Vector3 aim,float fov){
        int layer=actor.layer;
        var previousTarget=RenderTexture.active;
        var cam=new GameObject("Motion sample").AddComponent<Camera>();
        cam.enabled=false;cam.allowHDR=false;cam.allowMSAA=false;cam.useOcclusionCulling=false;
        cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(aim-eye));
        cam.nearClipPlane=.03f;cam.farClipPlane=240f;cam.aspect=16f/9f;
        cam.stereoTargetEye=StereoTargetEyeMask.None;
        cam.fieldOfView=fov;cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=Color.black;
        var rt=RenderTexture.GetTemporary(1280,720,24,RenderTextureFormat.ARGB32);
        var tex=new Texture2D(1280,720,TextureFormat.RGB24,false);
        try{
            actor.layer=30;cam.cullingMask=1<<30;
            cam.targetTexture=rt;cam.Render();
            RenderTexture.active=rt;
            tex.ReadPixels(new Rect(0,0,1280,720),0,0,false);
            var rgb=tex.GetPixels32();
            var lit=new bool[rgb.Length];
            for(int j=0;j<lit.Length;j++)lit[j]=rgb[j].r+rgb[j].g+rgb[j].b>54;
            return lit;
        }finally{
            actor.layer=layer;
            cam.targetTexture=null;RenderTexture.active=previousTarget;
            RenderTexture.ReleaseTemporary(rt);Object.DestroyImmediate(tex);
            Object.DestroyImmediate(cam.gameObject);
        }
    }
    static void ChangedPixels(string name,bool[] a,bool[] b){
        int areaA=0,areaB=0,diff=0;
        for(int k=0;k<a.Length;k++){
            if(a[k])areaA++;
            if(b[k])areaB++;
            if(a[k]!=b[k])diff++;
        }
        Require(Mathf.Min(areaA,areaB)>24&&diff>Mathf.Max(20,(areaA+areaB)/20),
            name+" silhouette changed at "+diff+" pixels (coverage "+areaA+" -> "+areaB+")");
    }
    static IEnumerable<int> Encore(){
        foreach(var f in Walk("Post and tea",1,0))yield return f;
        foreach(var f in Walk("Spawn to pier",1,5))yield return f;
        Vector3 eye=V(4.12f,1.43f,21.6f),water=V(3,3,58),cloud=V(4,13,49);
        var gulls=Find("10 Horizon/Gulls");
        var sails=Find("10 Horizon/Sails");
        var flock=Silhouette(gulls,eye,cloud,64);
        var boats=Silhouette(sails,eye,water,50);
        Detail("10 Sea before",eye,cloud,55);
        for(int i=0;i<78;i++)yield return 0;
        ChangedPixels("Moving gulls",flock,Silhouette(gulls,eye,cloud,64));
        ChangedPixels("Moving sails",boats,Silhouette(sails,eye,water,50));
        Detail("11 Sea later",eye,cloud,55);
        foreach(var f in To(4.192f,19.468f))yield return f;
        var sky=RenderSettings.skybox;
        var sea=Find("10 Horizon/Sea").GetComponent<MeshRenderer>().sharedMaterial;
        var host=Find("34 Summer night").transform;
        var fireworks=host.Find("Hanabi").gameObject;
        var light=host.Find("Festival light").gameObject;
        var spark=fireworks.GetComponent<MeshRenderer>().sharedMaterial;
        var audio=host.Find("Festival audio").GetComponent<AudioSource>();
        var switchPos=Hit("Summer fireworks");
        Require(!fireworks.activeSelf&&!light.activeSelf&&sea.GetFloat("_Hanabi")<0&&
                sky.GetFloat("_Twilight")<.01f,"No festival effects on entry");
        for(int i=0;i<9;i++){Aim(switchPos);yield return 0;}
        Snapshot("FestivalCase");
        foreach(var f in PointClick(switchPos))yield return f;
        Require(fireworks.activeSelf&&light.activeSelf&&spark.GetFloat("_Hanabi")>0,"Press red switch at the end of the pier");
        for(int i=0;i<60;i++)yield return 0;
        Require(sky.GetFloat("_Twilight")>.99f&&sea.GetFloat("_Twilight")>.99f,"Sky and water have faded to night before first display");
        Require(spark.GetVector("_Shell0").w==plan.shells[0].angle&&
                spark.GetVector("_Shell0")==sea.GetVector("_Shell0"),"First starburst and reflection have the same origin and clock");
        foreach(var f in PointClick(switchPos))yield return f;
        Require(!fireworks.activeSelf&&!light.activeSelf&&sea.GetFloat("_Hanabi")<0,"Second press stops the show");
        for(int i=0;i<45;i++)yield return 0;
        Require(sky.GetFloat("_Twilight")<.001f,"Daylight restored after stop");
        foreach(var f in PointClick(switchPos))yield return f;
        Require(audio.isPlaying&&!audio.mute&&audio.spatialBlend==0&&audio.volume>.7f,"Independent local fireworks playback started");
        var pcm=new float[1024]; float peak=0; int audible=0;
        int burst=0,shot=0;
        float lastTime=0f;
        float[] moments={3.47f,6.85f,12.64f,16.23f,26.68f,37.19f,48.15f,63.29f,86.32f,105.04f,116.48f,117.92f};
        int clockSamples=0;
        for(int k=0;k<Mathf.CeilToInt(plan.festival.width*30)+180&&fireworks.activeSelf;k++){
            float t=spark.GetFloat("_Hanabi");
            if(t<lastTime-.0001f||Mathf.Abs(t-sea.GetFloat("_Hanabi"))>.0001f)
                throw new Exception("Firework clock out of sync");
            lastTime=t;clockSamples++;
            audio.GetOutputData(pcm,0);
            float level=0;
            foreach(float sample in pcm)level=Mathf.Max(level,Mathf.Abs(sample));
            if(level>.003f)audible++;
            peak=Mathf.Max(peak,level);
            if(burst<plan.shells.Length&&t>=plan.shells[burst].angle){
                int slot=burst%4;
                var point=NagiFestival.Burst(plan.shells[burst]);
                var colour=NagiFestival.Hue(plan.shells[burst]);
                Require(spark.GetVector("_Shell"+slot)==point && sea.GetVector("_Shell"+slot)==point&&
                    spark.GetVector("_Hue"+slot)==colour&&sea.GetVector("_Hue"+slot)==colour,
                    "Shell "+(burst+1)+" over water at "+point.w.ToString("F2")+" s");
                burst++;
            }
            Aim(V(4,t<30f?15f:18f,86));
            if(shot<moments.Length&&t>=moments[shot]){RingView("Night"+(shot+1),t<30f?49f:55f);shot++;}
            yield return 0;
        }
        Require(audible>8&&peak>.025f,"Festival output above 0.003 in "+audible+" samples, peak "+peak);
        Require(!audio.isPlaying,"No fireworks audio after automatic stop");
        Require(burst==plan.shells.Length&&shot==moments.Length&&lastTime>plan.festival.width-.2f&&clockSamples>plan.festival.width*28,
            "Complete show with "+burst+" bursts, "+clockSamples+" matching sky and water samples");
        for(int i=0;i<55;i++)yield return 0;
        Require(!fireworks.activeSelf&&!light.activeSelf&&sea.GetFloat("_Hanabi")<0&&sky.GetFloat("_Twilight")<.001f,
            "Automatic stop clears the reflection, the status lamp and the extra draw, returning to the previous time of day");
    }
}
#endif
