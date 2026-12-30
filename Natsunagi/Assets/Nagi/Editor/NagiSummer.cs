#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using VRC.SDK3.Components;

public static class NagiSummer { public static void Run()=>NagiStroll.Begin("Summer"); }
public static class NagiMail { public static void Run()=>NagiStroll.Begin("Mail"); }
public static class NagiFeed { public static void Run()=>NagiStroll.Begin("Feed"); }
public static partial class NagiStroll {
    static void Still(string title,Vector3 a,Vector3 b,float f=53f){
        NagiWalkProbe.Shot(title,a,Quaternion.LookRotation(b-a),f,"Summer/Play");
    }
    static Material PaintOf(string path)=>Find(path).GetComponent<MeshRenderer>().sharedMaterial;
    static IEnumerable<int> Summer(){
        var tea=PaintOf("35 TeaSash/TeaSash");
        var bed=PaintOf("35 WestSash/WestSash");
        var glow=PaintOf("04 Sleeping alcove/Glow");
        foreach(var f in Walk("Post and tea",1,2))yield return f;
        foreach(var f in To(-.601f,.794f))yield return f;
        var near=V(-.752f,.749f,.87f);
        Still("01 Hem",near,V(-1.83f,.585f,1.82f),36);
        Roll(1,V(-.123f,1.438f,-1.292f),V(-3.52f,1.203f,1.603f),51,V(-.314f,-.16f,.143f),V(-.2f,.04f,0));
        foreach(var f in PointClick(Hit("TeaSash pull 1")))yield return f;
        for(int j=0;j<26;j++)yield return 0;
        Require(tea.GetFloat("_Draw")>.999f&&bed.GetFloat("_Draw")==0,"Tea curtains slide closed without moving the bedroom pair");
        Still("02 Tea closed",V(.117f,1.299f,-1.863f),V(-3.191f,1.24f,.494f),55);
        foreach(var f in PointClick(Hit("TeaSash pull 1")))yield return f;
        for(int j=0;j<25;j++)yield return 0;
        Require(tea.GetFloat("_Draw")==0,"Tea curtains reopen from the same cord");
        foreach(var f in Walk("Post and tea",2,1))yield return f;
        foreach(var f in Walk("Quiet room",0,3))yield return f;
        foreach(var f in To(-5.395f,-3.452f))yield return f;
        var eye=V(-4.425f,1.319f,-2.363f);
        var aim=V(-5.996f,1.006f,-4.322f);
        foreach(var f in To(-6.064f,-3.576f))yield return f;
        Roll(10,V(-4.67f,1.24f,-2.171f),V(-6.936f,1.16f,-3.831f),51,V(-.216f,-.058f,.117f),V(0,.097f,-.08f));
        foreach(var f in PointClick(Hit("WestSash pull -1")))yield return f;
        for(int j=0;j<24;j++)yield return 0;
        Require(bed.GetFloat("_Draw")>.999f&&tea.GetFloat("_Draw")==0,"Draw the bedroom curtains from the bed");
        Still("03 Privacy",eye,aim);
        foreach(var f in PointClick(Hit("WestSash pull 1")))yield return f;
        for(int j=0;j<26;j++)yield return 0;
        Require(bed.GetFloat("_Draw")==0,"Reopen the same curtain using its other pull");
        foreach(var i in new[]{0,1,2}){
            foreach(var f in PointClick(Hit(i==1?"Lamp -7.15":"Lamp -4.606")))yield return f;
            float v=glow.GetFloat("_BedLight");
            Require(Mathf.Abs(v-new[]{.29f,0f,1f}[i])<.01f,"Lamp brightness "+v+" from either bedside");
            if(i==1)Still("04 Lamps out",eye,aim);
        }
        foreach(var f in To(-5.366f,-3.62f))yield return f;
        var fan=Find("Hold Goldfish fan").GetComponent<VRCPickup>();
        Vector3 hook=fan.transform.position;
        foreach(var f in PointClick(hook))yield return f;
        Require(fan.IsHeld,"Pick up goldfish fan from wall");
        Transform handle=fan.transform.Find("Handle");
        Follow(7,fan.transform,V(0,.012f,0),V(-4.618f,1.827f,-3.216f),53,V(-.222f,.079f,.161f));
        for(int j=0;j<23;j++){Aim(V(-5.836f,1.61f,-5.11f));yield return 0;}
        Button(1);float peak=0;
        for(int j=0;j<32;j++){
            if(j==5)Button(0);
            peak=Mathf.Max(peak,Quaternion.Angle(Quaternion.identity,handle.localRotation));
            if(j==10)SnapshotSummer("05 Uchiwa");
            yield return 0;
        }
        Require(peak>24 && Quaternion.Angle(Quaternion.identity,handle.localRotation)<.01f,"Fan pivots about bamboo grip and stops, peak "+peak.ToString("F1"));
        if(filming)for(int j=0;j<18;j++)yield return 0;
        foreach(var f in UseHeld(2))yield return f;
        Require(!fan.IsHeld&&Vector3.Distance(fan.transform.position,hook)<.025f,"Fan returns to wall peg");
        foreach(string n in new[]{"Plum","Tide"}){
            float x=n=="Tide"?-6.77f:-5.399f;
            foreach(var f in To(x,-3.554f))yield return f;
            var pillow=Find("Hold Pillow "+n).GetComponent<VRCPickup>();
            var cotton=pillow.GetComponentInChildren<MeshRenderer>().transform.parent;
            var body=pillow.GetComponent<Rigidbody>();
            Vector3 startAt=pillow.transform.position;
            foreach(var f in PointClick(startAt,1,false,32))yield return f;
            Require(pillow.IsHeld&&Mathf.Abs(cotton.localScale.y-1)<.01f,n+" long lift without accidental squeeze");
            if(n=="Plum")Follow(8,pillow.transform,Vector3.zero,V(-6.771f,1.323f,-3.425f),47,V(.073f,.249f,-.23f));
            for(int j=0;j<34;j++){Aim(startAt+Vector3.up*Mathf.SmoothStep(0,.84f,j/24f));yield return 0;}
            float rise=pillow.transform.position.y-startAt.y;
            Require(rise>.15f,n+" held pillow rises "+rise.ToString("F3")+" m");
            Button(1);float small=1;
            for(int j=0;j<31;j++){
                if(j==5)Button(0);
                small=Mathf.Min(small,cotton.localScale.y);
                if(j==8)SnapshotSummer("06 Squeeze "+n);
                yield return 0;
            }
            Require(small<.82f&&Mathf.Abs(cotton.localScale.y-1)<.002f,n+" compresses to "+small.ToString("P0")+" and recovers");
            for(int j=0;j<25;j++){
                if(j==11&&n=="Plum")Follow(9,pillow.transform,Vector3.zero,V(-6.641f,1.374f,-3.138f),49,V(.14f,-.297f,.068f));
                Aim(V(x,.59f,-4.73f));yield return 0;}
            foreach(var f in UseHeld(2,2))yield return f;
            bool fell=!body.isKinematic&&body.useGravity;
            for(int j=0;j<105;j++)yield return 0;
            float final=pillow.transform.position.y;
            Log(n+" drop final "+pillow.transform.position.ToString("F3")+" gravity observed "+fell+" kinematic "+body.isKinematic);
            Require(!pillow.IsHeld&&fell&&body.isKinematic&&final>.297f&&final<.79f,n+" falls under gravity and rests on bedding");
        }
        Still("07 After play",eye,aim);
        foreach(var f in To(-5.398f,-3.45f))yield return f;
        foreach(var f in Walk("Quiet room",3,0))yield return f;
        foreach(var f in Walk("Mirror"))yield return f;
        foreach(var f in PointClick(Hit("Panel · 归位 · Return loose props")))yield return f;
        foreach(var s in plan.pickups.Where(p=>p.n.StartsWith("Hold Pillow")))
            Require(Vector3.Distance(Find(s.n).transform.position,s.Position)<.018f,"Panel puts "+s.n+" back on its own bed");
        if(filming){
            foreach(var f in PointClick(Hit("Panel · 星夜 · Night")))yield return f;
            for(int j=0;j<45;j++)yield return 0;
            foreach(var f in Walk("Mirror",2,0))yield return f;
            foreach(var f in Walk("Quiet room",0,3))yield return f;
            foreach(var f in To(-5.377f,-3.683f))yield return f;
            Roll(11,V(-4.459f,1.3f,-2.236f),V(-6.076f,1.04f,-4.396f),53,V(-.21f,-.133f,-.154f),V(-.06f,-.121f,-.059f));
            foreach(var f in PointClick(Hit("Lamp -4.606")))yield return f;
            for(int j=0;j<35;j++)yield return 0;
            Require(Mathf.Abs(glow.GetFloat("_BedLight")-.29f)<.01f&&glow.GetFloat("_Twilight")>.98f,"Dim bedside lamps at night");
        }
    }
    static void SnapshotSummer(string title){
        var eye=player.GetTrackingData(VRC.SDKBase.VRCPlayerApi.TrackingDataType.Head);
        NagiWalkProbe.Shot(title,eye.position,eye.rotation,68,"Summer/Play");
    }
    static IEnumerable<int> SendLetter(){
        foreach(var f in Walk("Post and tea",1,2))yield return f;
        Roll(0,V(-.876f,.674f,1.034f),V(-1.923f,.645f,1.858f),40,V(-.426f,.287f,-.346f),V(-.131f,.249f,0));
        foreach(var f in To(.43f,1.7f))yield return f;
        foreach(var f in To(-4.41f,1.693f))yield return f;
        foreach(var f in To(-5.991f,.456f))yield return f;
        var letter=Find("Hold Summer letter").GetComponent<VRCPickup>();
        Vector3 origin=letter.transform.position;
        foreach(var f in PointClick(origin))yield return f;
        foreach(var f in UseHeld())yield return f;
        Require(letter.IsHeld,"Taking the envelope and using it indoors does not send it");
        foreach(var f in To(-4.41f,1.696f))yield return f;
        foreach(var f in To(.43f,1.693f))yield return f;
        foreach(var f in To(.947f,3.907f))yield return f;
        foreach(var f in To(1.357f,4.993f))yield return f;
        foreach(var f in To(3.484f,5.023f))yield return f;
        var slot=Find("Posting slot").transform;
        Roll(2,slot.TransformPoint(V(.503f,.267f,-.708f)),slot.position,42,slot.TransformDirection(V(-.212f,-.116f,.083f)),Vector3.zero);
        for(int j=0;j<15;j++){Aim(slot.position);yield return 0;}
        Require(letter.IsHeld,"Carry the envelope from Mugi to the street");
        Button(1);float best=10f;
        for(int j=0;j<58;j++){
            if(j==5)Button(0);
            var p=slot.InverseTransformPoint(letter.transform.position);
            best=Mathf.Min(best,p.magnitude);
            if(j==20)Still("11 Mailbox",slot.TransformPoint(V(.447f,.267f,-.591f)),slot.position,38f);
            yield return 0;
        }
        Require(!letter.IsHeld&&best<.058f,"Envelope slides through the red slot, centre error "+best.ToString("F3")+" m");
        Require(Vector3.Distance(origin,letter.transform.position)<.019f,"Next letter available on the counter");
    }
    static IEnumerable<int> FeedKoi(){
        foreach(var f in Walk("Post and tea",1,0))yield return f;
        foreach(var f in Walk("Platform to the port",0,2))yield return f;
        Roll(3,V(-13.153f,1.296f,-14.536f),V(-15.84f,1.964f,-11.942f),54,V(-.637f,.35f,.179f),V(.038f,.29f,0));
        foreach(var f in Walk("Kazemachi alley",0,4))yield return f;
        foreach(var f in Walk("Garden stepping stones",0,1))yield return f;
        foreach(var f in Walk("Pond to south quay",0,3))yield return f;
        foreach(var f in To(-11.178f,-16.182f))yield return f;
        Material carp=PaintOf("22 Shione garden/Carp"),pool=PaintOf("22 Shione garden/Pool");
        Require(carp.GetFloat("_Feast")<0,"Koi patrol freely on arrival");
        Roll(4,V(-11.561f,1.513f,-15.296f),V(-12.784f,.651f,-16.194f),44,V(-.492f,.094f,-.023f),V(-.668f,-.265f,.071f));
        foreach(var f in PointClick(Hit("Feed koi"),1,false,2))yield return f;
        var p=V(-12.116f,1.254f,-15.686f);var focus=V(-13.588f,.17f,-16.16f);
        for(int i=0;i<3;i++){Aim(V(-14f,.11f,-15.1f));yield return 0;}
        Still("08 Sprinkle",p,focus,48f);
        float age=carp.GetFloat("_Feast");
        Require(age>.46f&&Mathf.Abs(age-pool.GetFloat("_Feast"))<.01f,"Food and ripples share a clock at "+age+" s");
        foreach(var f in PointClick(Hit("Feed koi")))yield return f;
        Require(carp.GetFloat("_Feast")>age+.605f,"Repeat clicks cannot stack food");
        Aim(V(-14f,.11f,-15.1f));
        for(int i=0;i<361;i++){
            if(i==58)Roll(5,V(-12.994f,1.307f,-15.478f),V(-13.559f,.149f,-16.209f),55,V(-.319f,-.166f,.03f),V(-.016f,0,.037f));
            if(i==68)Still("09 Shoal",V(-13.226f,1.21f,-15.974f),focus,51f);
            if(i==109)Still("10 Scales",V(-13.128f,.817f,-15.92f),V(-13.514f,.174f,-16.196f),48f);
            yield return 0;
        }
        Require(carp.GetFloat("_Feast")<0&&pool.GetFloat("_Feast")<0,"Shoal and ripples return to idle");
        foreach(var f in Walk("Pond to south quay",2,0))yield return f;
        foreach(var f in Walk("Garden stepping stones",1,3))yield return f;
        foreach(var f in To(-13.38f,-11.756f))yield return f;
        foreach(var label in new[]{"Sencha","Genmai"}){
            var cup=Find("Hold "+label).GetComponent<VRCPickup>();
            var liquid=cup.transform.Find("Liquid").GetComponent<MeshRenderer>().sharedMaterial;
            var home=cup.transform.position;
            foreach(var f in PointClick(home))yield return f;
            Require(cup.IsHeld,label+" picked up at the veranda");
            float peak=0;
            for(int j=0;j<33;j++){
                if(j==6&&label=="Sencha")Follow(6,cup.transform,V(0,.064f,0),V(.296f,.304f,-.224f),35,V(-.119f,.084f,-.071f));
                Aim(home+V(.16f*Mathf.Sin(j*.16f),.59f,0));
                var wave=liquid.GetVector("_Motion");peak=Mathf.Max(peak,new Vector2(wave.x,wave.y).magnitude);
                yield return 0;
            }
            Require(peak>.044f,label+" slosh peak "+peak.ToString("F3"));
            foreach(var f in UseHeld())yield return f;
            Require(Mathf.Abs(liquid.GetFloat("_Fill")-.75f)<.001f,label+" sip, 3/4 remains");
            if(label=="Sencha")SnapshotSummer("12 Sencha");
            foreach(var f in Hang(cup))yield return f;
        }
    }
}

#endif
