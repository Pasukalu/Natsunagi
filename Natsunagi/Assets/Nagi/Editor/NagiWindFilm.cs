using System;
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEditor;

// Fixed observer, no time uniforms or motion synthesized by the recorder.
public static class NagiWindFilm {
    public static void Run()=>NagiTour.WindFilm();
}
public static partial class NagiTour {
    const int WindFrames=26*Rate;
    static string[] windTimes;
    static float windStart;
    static string WindPath=>Environment.GetEnvironmentVariable("NAGI_WIND_FRAMES")??"../Work/WindFilm";
    public static void WindFilm(){
        Directory.CreateDirectory(WindPath);
        Directory.CreateDirectory("../QA/Cloud");
        SessionState.SetBool(Key+".Wind",true);
        Begin(false);
    }
    static void ShootWind(){
        if(frame<0){frame++;return;}
        if(frame==0){
            windTimes=new string[WindFrames+1];
            windTimes[0]="frame,unityFrame,seconds,heading,dusk,night";
            windStart=Time.timeSinceLevelLoad;
        }
        bool station=frame<5*Rate;
        float heading=station?-18.5f:1.0f;
        lens.transform.SetPositionAndRotation(station?V(4.929f,1.59f,-5.424f):V(4.10f,1.62f,21.59f),
            Quaternion.Euler(station?-17.5f:-15.5f,heading,0));
        lens.fieldOfView=station?54:47;
        if(frame==12*Rate)Press("Panel · 夕照");
        if(frame==19*Rate)Press("Panel · 星夜");
        float elapsed=Time.timeSinceLevelLoad-windStart;
        float dusk=RenderSettings.skybox.GetFloat("_Sunset"),night=RenderSettings.skybox.GetFloat("_Twilight");
        if(Mathf.Abs(elapsed-frame/(float)Rate)>.002f||skips!=0)throw new Exception("Nonconsecutive capture");
        if((frame<12*Rate&&dusk+night>.001f)||(frame>=14*Rate&&frame<19*Rate&&dusk<.999f)||
           (frame>=21*Rate&&night<.999f))throw new Exception("Unexpected sky state at "+frame);
        windTimes[frame+1]=string.Format(CultureInfo.InvariantCulture,"{0},{1},{2:F6},{3:F1},{4:F5},{5:F5}",
            frame,Time.frameCount,elapsed,heading,dusk,night);
        Capture(Path.Combine(WindPath,frame.ToString("D4")+".jpg"));
        if(++frame<WindFrames)return;
        File.WriteAllLines("../QA/Cloud/Wind.csv",windTimes);
        Debug.Log("NAGI Wind: "+frame+" consecutive frames, 30 Hz. Fixed station and pier shots, clear, dusk, night.");
        Finish(0);
    }
}
