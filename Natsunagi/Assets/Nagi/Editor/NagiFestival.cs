using System;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UdonSharpEditor;
using VRC.SDK3.Components;
using static IslandAssets;

public static partial class NagiAssemble
{
    static void Festival(NagiSwitch timekeeper)
    {
        var position=plan.festival;
        var root=Group("34 Summer night").transform;
        var button=AimTarget(position,root).AddUdonSharpComponent<NagiHanabi>();
        button.timekeeper=timekeeper;
        button.sky=ColorFor("Hanabi");
        button.sea=ColorFor("Sea");
        button.sparks=root.Find("Hanabi").gameObject;
        button.sparks.GetComponent<MeshRenderer>().allowOcclusionWhenDynamic=false;
        button.jewel=Child("Festival light",root).gameObject;
        button.sparks.SetActive(false);
        button.jewel.SetActive(false);
        button.bursts=plan.shells.Select(NagiFestival.Burst).ToArray();
        button.colours=plan.shells.Select(NagiFestival.Hue).ToArray();
        button.duration=position.width;
        // Local festival mix, independent of waves, distance and music.
        // The indicator and sky mesh are switched off between shows.
        button.report=Sound("Hanabi",root,.98f,false,Vector3.zero,false);
        button.report.name="Festival audio";
        button.report.priority=48;
        var program=BakeUdon(button);
        program.proximity=2.7f;
        program.interactText="海上花火大会 · 2 分钟 · 开始 / 停止";
    }
}

public static class NagiFestival
{
    public static Vector4 Burst(Spot s)=>new Vector4(s.p[0],s.p[1],s.p[2],s.angle);
    public static Vector4 Hue(Spot s)=>new Vector4(s.d[0],s.d[1],s.d[2],s.width);
    public static void SetPreview(Material m,IslandPlan p,float t)
    {
        m.SetFloat("_Hanabi",t>0?t:-1);
        for(int j=0;j<4;j++){
            Spot shell=t>0?p.shells.Where((s,i)=>i%4==j&&s.angle<=t+1.35f).LastOrDefault():null;
            m.SetVector("_Shell"+j,shell==null?new Vector4(0,0,0,-10):Burst(shell));
            m.SetVector("_Hue"+j,shell==null?Vector4.zero:Hue(shell));
        }
    }
    public static void Run()=>NagiRender.Shoot(1920,1080,"../QA/Final/Fireworks",false,
        LoadPlan().camera.Where(s=>s.moment>0||s.n.StartsWith("125 ")).ToArray());
}
