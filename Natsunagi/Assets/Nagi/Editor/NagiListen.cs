#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using Unity.Collections;

// Use the same virtual mouse and walk as the other Stroll checks.
// AudioRenderer captures the Unity output after distance and volume attenuation.
public static class NagiListen {public static void Run()=>NagiStroll.Begin("Listen");}
public static partial class NagiStroll {
    static IEnumerable<int> ListenAtCounter(){
        foreach(var f in Walk("Mirror"))yield return f;
        foreach(var f in PointClick(Hit("Panel · 海浪 · Waves")))yield return f;
        foreach(var f in PointClick(Hit("Panel · 音乐 · Music")))yield return f;
        foreach(var f in Walk("Mirror",2,0))yield return f;
        foreach(var f in Walk("Post and tea",1,2))yield return f;
        foreach(var f in To(.43f,1.7f))yield return f;
        foreach(var f in To(-4.41f,1.693f))yield return f;
        foreach(var f in To(-5.45f,.625f))yield return f;
        var wind=Find("Fan").GetComponent<AudioSource>();
        var cat=Find("Pet Mugi/Purr").GetComponent<AudioSource>();
        var fan=Find("27 At the counter");
        var coat=Find("25 Mugi/Calico").GetComponent<Renderer>().sharedMaterial;
        var music=Find("15 Local settings/SummerLetters").GetComponent<AudioSource>();
        Require(!Find("16 Shore sounds")&&!music.isPlaying&&!wind.isPlaying&&!cat.isPlaying,"At the counter, ambient and music off, idle props quiet");
        Require(wind.loop && !cat.loop && wind.clip.name=="Fan"&&cat.clip.name=="Purr"&&wind.spatialBlend==1f&&cat.spatialBlend==1f,"Two independent positional clips");
        Require(AudioSettings.speakerMode==AudioSpeakerMode.Stereo,"Stereo output "+AudioSettings.outputSampleRate);
        string dir="../QA/Listening";
        Directory.CreateDirectory(dir);
        var listener=UnityEngine.Object.FindObjectsOfType<AudioListener>().Single(l=>l.isActiveAndEnabled);
        var mix=new List<float>();
        var marks=new List<string>{"region,frame,sample"};
        int frameNo=0;
        void Record(){
            var count=AudioRenderer.GetSampleCountForCaptureFrame();
            using(var data=new NativeArray<float>(count*2,Allocator.Temp)){
                AudioRenderer.Render(data);mix.AddRange(data.ToArray());
            }
            frameNo++;
        }
        void Mark(string tag){marks.Add(tag+","+frameNo+","+mix.Count/2);}
        float Level(int start){
            double energy=0;
            for(int i=start;i<mix.Count;i++)energy+=mix[i]*mix[i];
            return (float)Math.Sqrt(energy/Math.Max(1,mix.Count-start));
        }
        AudioRenderer.Start();
        try {
            Mark("Rest");
            for(int i=0;i<24;i++){yield return 0; Record();}
            float rest=Level(0);
            Require(rest<.0005f,"Silence before click, RMS "+rest.ToString("F6"));
            Mark("Cat");
            int from=mix.Count;
            foreach(var f in PointClick(Hit("Pet Mugi"))){yield return f;Record();}
            float meow=Level(from);float d=Vector3.Distance(listener.transform.position,cat.transform.position);
            Require(cat.isPlaying && coat.GetVector("_Stroke").x>.04f && meow>.002f,"Click cat, head lifts, meow "+meow.ToString("F5")+" at "+d.ToString("F2")+" m");
            Mark("Purr");
            from=mix.Count;
            for(int i=0;i<72;i++){yield return 0;Record();}
            float rumble=Level(from);
            Require(rumble>.001f&&cat.isPlaying,"Purring after meow, RMS "+rumble.ToString("F5"));
            for(int i=0;i<38;i++){yield return 0;Record();}
            Require(!cat.isPlaying,"Purr ends cleanly");
            Mark("Walk");
            foreach(var f in To(-6.6f,.46f)){yield return f;Record();}
            float lastGain=0f,lastRate=0f,lastRms=0f;
            foreach(int k in new[]{1,2,3,0}){
                Mark("Switch"+k);
                foreach(var f in PointClick(Hit("Wind "+k))){yield return f;Record();}
                Require(Read(fan,"setting")==k,"Button "+k+" selected with mouse");
                for(int i=0;i<(k==0?69:13);i++){yield return 0;Record();}
                Mark("Motor"+k);
                from=mix.Count;
                for(int i=0;i<(k==0?18:64);i++){yield return 0;Record();}
                float level=Level(from);
                if(k!=0){
                    Require(wind.isPlaying && wind.volume>lastGain && wind.pitch>lastRate && level>.002f && level>lastRms,
                        "Continuous speed "+k+" pitch="+wind.pitch.ToString("F3")+" gain="+wind.volume.ToString("F3")+" RMS="+level.ToString("F6")+" distance="+Vector3.Distance(listener.transform.position,wind.transform.position).ToString("F2")+" m");
                    lastGain=wind.volume;lastRate=wind.pitch;lastRms=level;
                }else Require(!wind.isPlaying&&wind.volume<.0001f&&level<.0005f,"Motor stopped, RMS="+level.ToString("F6"));
            }
            Require(mix.Max(x=>Mathf.Abs(x))<.99f,"No clipped peaks in Unity output");
        }finally{
            AudioRenderer.Stop();
            Mark("End");
            File.WriteAllLines(dir+"/Regions.csv",marks);
            using(var stream=new BinaryWriter(File.Create(dir+"/Output.f32"))){
                foreach(var sample in mix)stream.Write(sample);
            }
        }
    }
}
#endif
