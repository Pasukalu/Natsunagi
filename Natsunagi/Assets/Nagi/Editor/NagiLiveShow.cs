using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using Unity.Collections;

public static class NagiLiveShow {
    public static void Run()=>NagiTour.LiveShow();
}
public static partial class NagiTour {
    const string ShowDir="../Work/ReefLiveShow";
    static BinaryWriter output;
    static bool offlineAudio;
    static int sampleCount;
    static float maxLevel;
    public static void LiveShow(){
        Directory.CreateDirectory(ShowDir);
        SessionState.SetBool(Key+".LiveShow",true);
        Begin(false);
    }
    static void EndLiveShow(){
        SessionState.SetBool(Key+".LiveShow",false);
        if(offlineAudio){AudioRenderer.Stop();offlineAudio=false;}
        if(output!=null){output.Dispose();output=null;}
    }
    static void ShootLiveShow(){
        if(frame==-22){Press("Panel · 海浪");Press("Panel · 音乐");}
        if(frame<0){frame++;return;}
        if(frame==0){
            if(AudioSettings.speakerMode!=AudioSpeakerMode.Stereo)throw new Exception("Expected stereo");
            output=new BinaryWriter(File.Create(ShowDir+"/Mix.f32"));
            AudioRenderer.Start();offlineAudio=true;
        }
        if(frame==15){
            if(GameObject.Find("16 Shore sounds")!=null || GameObject.Find("15 Local settings/SummerLetters").GetComponent<AudioSource>().isPlaying)
                throw new Exception("Ambience and music should be off");
            Press("Summer fireworks");
            Debug.Log("NAGI live festival trigger with music and shore muted");
        }
        var s=View(129);
        lens.transform.position=s.Position;
        lens.transform.LookAt(Spot.To3(s.aim));
        lens.fieldOfView=Camera.HorizontalToVerticalFieldOfView(88f,lens.aspect);
        Capture(ShowDir+"/"+frame.ToString("D4")+".jpg");
        int count=AudioRenderer.GetSampleCountForCaptureFrame();
        using(var block=new NativeArray<float>(count*2,Allocator.Temp)){
            AudioRenderer.Render(block);
            for(int i=0;i<block.Length;i++){float v=block[i];output.Write(v);maxLevel=Mathf.Max(maxLevel,Mathf.Abs(v));}
        }
        sampleCount+=count;
        int totalFrames=Mathf.RoundToInt((plan.festival.width+1f)*Rate);
        if(++frame<totalFrames)return;
        File.WriteAllLines(ShowDir+"/Mix.txt",new[]{
            "Unity AudioRenderer / ClientSim / local Udon festival. Shore and music switches off. No post-mix.",
            "Frames "+frame+" / skipped "+skips+" / trigger 15 / 30 fps",
            "Stereo sample frames "+sampleCount+" / peak "+maxLevel,
            AudioSettings.outputSampleRate.ToString()});
        Debug.Log("NAGI show captured / frames "+frame+" skips "+skips+" audio "+sampleCount+" peak "+maxLevel);
        Finish(skips==0&&maxLevel>.03f&&maxLevel<1&&Math.Abs(sampleCount-(plan.festival.width+1f)*AudioSettings.outputSampleRate)<2048?0:47);
    }
}
