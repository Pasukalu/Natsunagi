#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System.Collections.Generic;
using UnityEngine;

public static class NagiMinamiWade { public static void Run()=>NagiStroll.Begin("MinamiWade"); }
public static partial class NagiStroll {
    // Same ClientSim hand and keyboard as the full traversal, without changing positions directly.
    static IEnumerable<int> EnterShop(string door,string target){
        Vector3 p=Hit(door),q=Hit(target);
        var panel=Find("Craft "+door).transform;
        Vector3 shut=panel.position;
        foreach(var f in To(p.x,-13.21f))yield return f;
        foreach(var f in To(p.x,-16.025f))yield return f;
        Require(Vector3.Distance(panel.position,shut)>1.22f && player.IsPlayerGrounded(),"Auto open and walk into "+door);
        foreach(var f in To(q.x,-16.97f))yield return f;
        var part=Find("Craft "+target).transform;
        var startRotation=part.localRotation;
        var startPosition=part.localPosition;
        if(target=="Helm"){
            var model=Find("Craft Model boat").transform;
            var keel=model.localRotation;
            foreach(var f in PointClick(q))yield return f;
            for(int i=0;i<10;i++)yield return 0;
            Require(Quaternion.Angle(part.localRotation,startRotation)>140 && Quaternion.Angle(model.localRotation,keel)>124,"Steer wheel and model boat");
            foreach(var f in PointClick(q))yield return f;
            for(int i=0;i<10;i++)yield return 0;
            Require(Quaternion.Angle(part.localRotation,startRotation)<.1f&&Quaternion.Angle(model.localRotation,keel)<.1f,"Return wheel and boat");
        }else{
            for(int tint=1;tint<=3;tint++){
                foreach(var f in PointClick(q))yield return f;
                Require(startPosition.y-part.localPosition.y>.52f,"Immerse cloth "+tint);
                for(int i=0;i<42;i++)yield return 0;
                Require(Find("Craft Scarf "+tint)&&Vector3.Distance(part.localPosition,startPosition)<.005f,"Lift dyed cloth "+tint);
            }
        }
        foreach(var f in To(p.x,-16.04f))yield return f;
        foreach(var f in To(p.x,-13.56f))yield return f;
        foreach(var f in PointClick(p))yield return f;
        Require(Vector3.Distance(panel.position,shut)<.01f,"Walk out and close "+door);
    }
    static IEnumerable<int> PushLimit(string name,Vector3 dir,float extent,float floor){
        var from=player.GetPosition();
        for(int i=0;i<80;i++){
            Aim(from+dir*5+Vector3.up*1.62f);Move(true);yield return 0;
        }
        Move(false);for(int i=0;i<8;i++)yield return 0;
        var end=player.GetPosition();
        float gap=extent-Vector3.Dot(dir,end);
        Require(gap>=.05f&&gap<.65f&&Mathf.Abs(end.y-floor)<.14f&&player.IsPlayerGrounded(),name+" stopped on floor "+end.ToString("F3"));
    }
    static IEnumerable<int> MinamiRoute(){
        foreach(var f in Walk("Post and tea",1,0))yield return f;
        foreach(var f in Walk("Platform to the port",0,2))yield return f;
        foreach(var f in EnterShop("Indigo door","Indigo bath"))yield return f;
        foreach(var f in To(-1.824f,-13.21f))yield return f;
        var shade=Find("Craft Noren").transform;
        foreach(var f in PointClick(Hit("Noren")))yield return f;
        Require(shade.localScale.y<.22f,"Raise shade");
        foreach(var f in PointClick(Hit("Noren")))yield return f;
        Require(shade.localScale.y>.98f,"Lower shade");
        foreach(var f in EnterShop("Marine door","Helm"))yield return f;
        foreach(var f in Walk("Kazemachi alley",3,4))yield return f;
        foreach(var f in Walk("Garden stepping stones",1,3))yield return f;
        foreach(var f in To(-13.67f,-11.81f))yield return f;
        foreach(var f in PickShopItem("Hanami dango"))yield return f;
        foreach(var f in Walk("Garden stepping stones",3,1))yield return f;
        foreach(var f in Walk("Pond to south quay"))yield return f;
        foreach(var f in To(-14.323f,-20.97f))yield return f;
        foreach(var f in To(-14.323f,-28.56f))yield return f;
        var bell=Find("Craft Pier bell").transform;var rest=bell.localRotation;
        foreach(var f in PointClick(Hit("Pier bell"),1,true,3))yield return f;
        Button(0);float peak=0;
        for(int i=0;i<38;i++){peak=Mathf.Max(peak,Quaternion.Angle(rest,bell.localRotation));yield return 0;}
        Require(peak>10&&Quaternion.Angle(rest,bell.localRotation)<.5f,"Ring the pier bell and settle");
        foreach(var f in PushLimit("Lookout",Vector3.back,30.107f,2.24f))yield return f;
        foreach(var f in To(-14.323f,-20.97f))yield return f;
        foreach(var f in To(-10.342f,-20.857f))yield return f;
        foreach(var f in To(-7.71f,-21.34f))yield return f;
        foreach(var f in To(-7.71f,-25.14f))yield return f;
        foreach(var f in PushLimit("Maru stern",Vector3.back,26.05f,-.545f))yield return f;
        foreach(var f in To(-7.71f,-21.34f))yield return f;
        foreach(var f in Walk("Landing and bench",2,0))yield return f;
        foreach(var f in To(5.611f,-22.367f))yield return f;
        foreach(var f in To(5.611f,-27.56f))yield return f;
        foreach(var f in To(2.427f,-30.207f))yield return f;
        foreach(var f in PushLimit("South cove",Vector3.back,33.294f,-1.677f))yield return f;
        foreach(var f in PushLimit("Southwest corner",Vector3.left,1.742f,-1.677f))yield return f;
        foreach(var f in To(2.427f,-30.207f))yield return f;
        foreach(var f in To(5.611f,-27.56f))yield return f;
        foreach(var f in To(5.611f,-22.367f))yield return f;
        foreach(var f in Walk("Platform to the port",4,0))yield return f;
        foreach(var f in Walk("Spawn to pier",0,5))yield return f;
        foreach(var f in To(4.212f,19.465f))yield return f;
        foreach(var f in To(4.941f,20.888f))yield return f;
        foreach(var f in To(6.423f,20.837f))yield return f;
        foreach(var f in To(11.616f,20.837f))yield return f;
        foreach(var f in To(14.251f,19.747f))yield return f;
        foreach(var f in PushLimit("East lagoon",Vector3.right,17.301f,-1.677f))yield return f;
        foreach(var f in PushLimit("Northeast corner",Vector3.forward,24.623f,-1.677f))yield return f;
    }
}
#endif
