#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using VRC.SDK3.Components;

public static class NagiTasting { public static void Run()=>NagiStroll.Begin("Tasting"); }
public static partial class NagiStroll
{
    static IEnumerable<int> PickShopItem(string name){
        var p=Find("Hold "+name).GetComponent<VRCPickup>();
        var origin=p.transform.position;var q=p.transform.rotation;
        foreach(var f in PointClick(Hit(p.name),1,false,10))yield return f;
        Require(p.IsHeld,"Lift "+p.name+" at "+origin.ToString("F3"));
        for(int i=0;i<14;i++){Aim(origin+Vector3.up*.386f+Vector3.right*.21f);yield return 0;}
        Require(Vector3.Distance(origin,p.transform.position)>.078f,"Change pose of "+name);
        if(name=="Strawberry parfait"||name=="Hanami dango"){
            Require(Read(p.gameObject,"portions")==4,"No bite on pickup");
            foreach(int n in new[]{3,2,1,0,4}){
                bool easing=false;
                foreach(var f in UseHeld()){
                    var part=p.transform.Find((name=="Hanami dango"?"Float Dango ":"Float Parfait ")+(n==4?1:n+1));
                    easing|=part.localScale.y>.012f&&part.localScale.y<.99f;
                    yield return f;
                }
                Require(easing,"Visible bite transition "+name+" "+n);
                int shown=0;
                for(int k=1;k<=4;k++){
                    var layer=p.transform.Find((name=="Hanami dango"?"Float Dango ":"Float Parfait ")+k);
                    if(layer && layer.gameObject.activeInHierarchy)shown++;
                }
                Require(p.IsHeld&&Read(p.gameObject,"portions")==n&&shown==n,"Eat / refill "+name+", "+shown+" portions visible, expected "+n);
            }
        }
        if(name=="Shirokuma"){
            var fill=p.transform.Find("Shaved ice filling");
            Require(Read(p.gameObject,"portions")==4&&fill.gameObject.activeSelf,"Full shaved ice on pickup");
            var maker=Find("Kakigori");int flavor=Read(maker,"recipe");
            for(int n=4;n>=1;n--){
                if(n==4){
                    maker.GetComponent<VRC.Udon.UdonBehaviour>().Interact();
                    Require(p.IsHeld&&Read(maker,"recipe")==flavor,"Machine ignores held bowl");
                }
                int left=n-1;
                bool easing=false;
                foreach(var f in UseHeld()){
                    float y=fill.localScale.y;
                    easing|=y>left*.25f+.003f&&y<n*.25f-.003f;
                    yield return f;
                }
                Require(easing,"Visible shaved ice transition "+left);
                Require(p.IsHeld&&Read(p.gameObject,"portions")==left&&fill.gameObject.activeSelf==(left>0)&&
                    Mathf.Abs(fill.localScale.y-left*.25f)<.002f,"Scoop until "+left+"/4 left in the bowl");
            }
            for(int j=0;j<3;j++){
                foreach(var f in UseHeld())yield return f;
                Require(p.IsHeld&&Read(p.gameObject,"portions")==0&&!fill.gameObject.activeSelf&&Read(maker,"recipe")==flavor,"Empty bowl cannot refill by clicking "+j);
            }
        }
        foreach(var f in UseHeld(2,8))yield return f;
        Require(!p.IsHeld,"Release "+name);
        if(name=="Strawberry parfait"||name=="Shirokuma"||name=="Island mikan"){
            var at=p.transform.position;var angle=p.transform.rotation;
            for(int i=0;i<162;i++)yield return 0;
            Require(p.pickupable&&Vector3.Distance(origin,at)>.075f&&Vector3.Distance(p.transform.position,at)<.003f&&Quaternion.Angle(p.transform.rotation,angle)<.2f,"Share at release pose for over five seconds "+name);
        }
        if(name=="Hanami dango"){
            for(int i=0;i<185 && Vector3.Distance(origin,p.transform.position)>.005f;i++)yield return 0;
            Require(Vector3.Distance(origin,p.transform.position)<.006f&&Quaternion.Angle(q,p.transform.rotation)<.25f,"Automatic return to tray "+name);
        }
    }
    static IEnumerable<int> Taste(){
        foreach(var f in Walk("Post and tea",1,0))yield return f;
        foreach(var f in Walk("Platform to the port",0,2))yield return f;
        foreach(var f in Walk("Kazemachi alley",0,1))yield return f;
        foreach(var f in To(.835f,-12.52f))yield return f;
        foreach(var f in PickShopItem("Strawberry parfait"))yield return f;
        var glass=Find("Hold Strawberry parfait").GetComponent<VRCPickup>();
        foreach(var f in PointClick(Hit(glass.name),1,false,5))yield return f;
        Require(glass.IsHeld,"Pick parfait up where shared");
        foreach(var f in UseHeld())yield return f;
        foreach(var f in UseHeld(2,8))yield return f;
        Require(!glass.IsHeld&&Read(glass.gameObject,"portions")==3,"Share partially eaten parfait");
        glass.GetComponent<VRC.Udon.UdonBehaviour>().SendCustomEvent("PutBack");
        foreach(var f in To(.14f,-12.438f))yield return f;
        var crank=Find("Kakigori");var bowl=Find("Hold Shirokuma").GetComponent<VRCPickup>();
        var rack=bowl.transform.position;var upright=bowl.transform.rotation;
        var machine=crank.GetComponent<VRC.Udon.UdonBehaviour>();
        var dish=bowl.GetComponent<VRC.Udon.UdonBehaviour>();
        var wheel=Find("Kori wheel").transform;
        var shaft=Find("Kori spindle").transform;var top=shaft.position;
        var block=Find("Kori block").transform;
        Vector3 camera=V(.285f,1.354f,-12.696f),center=V(.013f,1.315f,-11.538f);
        // Optional QA recording. Capture each simulated frame, including the
        // original pointing and button presses. No camera is saved to the world.
        bool film=Environment.GetEnvironmentVariable("NAGI_PASS")=="Film";
        int frame=0;
        void Film(int serving){
            if(!film)return;
            Vector3 at=serving==2?V(.48f,1.45f,-12.558f):serving==3?V(.059f,1.246f,-12.426f):camera;
            Vector3 aim=serving==3?V(-.061f,1.18f,-11.505f):center;
            NagiWalkProbe.Shot("Frame"+(frame++).ToString("D4"),at,Quaternion.LookRotation(aim-at),
                serving==3?28:serving==2?46:44,"Shiosai/Crank");
        }
        Require(!bowl.pickupable&&!bowl.GetComponent<BoxCollider>().enabled&&!bowl.transform.Find("Shaved ice filling").gameObject.activeSelf,"Empty bowl waits for machine");
        Detail("Ice00Initial",camera,center,43);
        for(int i=1;i<=3;i++){
            if(i>1){
                // Prepare an empty bowl between independent recipes via the panel's reset event.
                dish.SendCustomEvent("PutBack");
                for(int a=0;a<9;a++)yield return 0;
            }
            var q=wheel.rotation;
            Vector3 aim=i==1?wheel.position:i==2?block.position+Vector3.up*.05f:top+Vector3.up*.2f;
            if(film)Debug.Log("NAGI Ice film "+i+" first frame "+frame);
            foreach(var f in PointClick(aim)){Film(i);yield return f;}
            bool spin=false;bool ice=false;bool pressed=false;
            float lowest=999f,highest=-999f;
            bool grinding=false;
            for(int k=0;k<900;k++){
                pressed|=shaft.position.y<top.y-.03f&&block.localScale.y<.76f;
                spin|=Quaternion.Angle(q,wheel.rotation)>5f;
                var stream=Find("Kori flakes");
                grinding|=crank.GetComponentInChildren<AudioSource>().isPlaying;
                if(stream && Find("Kori flurry A")&& Find("Kori flurry B")){
                    ice=true;
                    lowest=Mathf.Min(lowest,stream.transform.position.y);
                    highest=Mathf.Max(highest,stream.transform.position.y);
                    if(i==1&&(k==2||k==18||k==32))
                        Detail("Ice01Cut"+k,camera,center,43);
                }
                if(bowl.pickupable&&k>5)break;
                Film(i);
                yield return 0;
            }
            if(film){for(int j=0;j<19;j++){Film(i);yield return 0;}}
            Detail("Ice0"+(i+1)+"Ready",camera,center,43);
            Require(grinding && highest-lowest>.029f && !Find("Kori flakes") && !Find("Kori flurry A") && !Find("Kori flurry B"),
                    "Three distinct falling streams with sound, vertical travel "+(highest-lowest).ToString("F3")+" m, then stop");
            Require(pressed&&Vector3.Distance(top,shaft.position)<.0005f&&block.localScale.y>.999f&&spin&&ice&&bowl.pickupable&&Read(crank,"recipe")==i%3&&Find("Float Syrup "+(i%3))&&Quaternion.Angle(q,wheel.rotation)<.15f,
                "Turn wheel, press ice, shave, reset spindle and finish bowl "+i+" (motion="+spin+", flakes="+ice+", recipe="+Read(crank,"recipe")+")");
        }
        foreach(var f in PointClick(wheel.position))yield return f;
        Require(bowl.pickupable&&Read(crank,"recipe")==0&&Read(bowl.gameObject,"portions")==4&&!Find("Kori flakes")&&!crank.GetComponentInChildren<AudioSource>().isPlaying,"A full bowl does not change flavor or run the motor");
        foreach(var f in PickShopItem("Shirokuma"))yield return f;
        var far=bowl.transform.position;
        Require(Read(bowl.gameObject,"portions")==0 && bowl.pickupable,"Shared empty bowl remains movable");
        machine.Interact();
        for(int k=0;k<15;k++)yield return 0;
        Require(Read(crank,"recipe")==0&&bowl.pickupable&&!Find("Kori flakes")&&Vector3.Distance(far,bowl.transform.position)<.002f,"Machine cannot recall a distant bowl");
        foreach(var f in PointClick(Hit(bowl.name),1,false,6))yield return f;
        Require(bowl.IsHeld,"Regrab shared empty dish");
        foreach(var f in UseHeld(2,8))yield return f;
        // Reproducible boundary placements for the actual compiled machine.
        void Place(Vector3 d){
            var body=bowl.GetComponent<Rigidbody>();
            body.position=rack+d;body.rotation=Quaternion.Euler(0,32,0)*upright;
            Physics.SyncTransforms();
        }
        foreach(var d in new[]{Vector3.right*.19f,Vector3.up*.16f}){
            Place(d);yield return 0;
            machine.Interact();for(int k=0;k<7;k++)yield return 0;
            Require(bowl.pickupable&&Read(crank,"recipe")==0&&Vector3.Distance(rack+d,bowl.transform.position)<.002f,"Outside tray rejected "+d);
        }
        for(int pass=0;pass<4;pass++){
            int remaining=pass==0?0:4-pass;
            if(pass>0){
                foreach(var f in PointClick(Hit(bowl.name),1,false,6))yield return f;
                Require(bowl.IsHeld,"Regrab for partial top-up "+pass);
                for(int k=0;k<pass;k++)foreach(var f in UseHeld())yield return f;
                foreach(var f in UseHeld(2,8))yield return f;
                Require(Read(bowl.gameObject,"portions")==remaining&&bowl.pickupable,"Drop preserves scoops "+remaining);
            }
            var delta=new[]{new Vector3(-.113f,.014f,-.081f),new Vector3(.036f,.035f,-.041f),new Vector3(-.075f,-.009f,-.046f),new Vector3(-.145f,.008f,0)}[pass];
            Place(delta);yield return 0;
            var pos=bowl.transform.position;var rot=bowl.transform.rotation;
            machine.Interact();
            bool fixedPose=true,flow=false,grows=false;
            var snow=bowl.transform.Find("Shaved ice filling/Float Kori snow");
            float last=remaining*.25f;
            for(int k=0;k<125;k++){
                yield return 0;
                fixedPose&=Vector3.Distance(pos,bowl.transform.position)<.001f&&Quaternion.Angle(rot,bowl.transform.rotation)<.1f;
                flow|=Find("Kori flakes")!=null;
                float level=snow.localScale.y;
                fixedPose&=level>=last-.002f;
                grows|=level>remaining*.25f+.01f&&level<.99f;
                last=level;
                if(bowl.pickupable&&k>5)break;
            }
            Require(fixedPose&&flow&&grows&&Read(crank,"recipe")==1&&bowl.pickupable&&Read(bowl.gameObject,"portions")==4&&Find("Float Syrup 1"),"Stationary fill from "+remaining+" scoops without rotating or changing existing syrup");
            machine.Interact();yield return 0;
            Require(bowl.pickupable&&Read(crank,"recipe")==1&&!Find("Kori flakes"),"Ignore repeated click when full "+pass);
        }
        dish.SendCustomEvent("PutBack");for(int k=0;k<10;k++)yield return 0;
        machine.Interact();for(int k=0;k<11;k++)yield return 0;
        dish.SendCustomEvent("PutBack");for(int k=0;k<9;k++)yield return 0;
        Require(!bowl.pickupable&&!Find("Kori flakes")&&Read(bowl.gameObject,"portions")==-3,"Reset cancels active batch");
        foreach(var f in To(-.615f,-12.675f))yield return f;
        foreach(var f in PickShopItem("Island mikan"))yield return f;
        var fruit=Find("Hold Island mikan");
        foreach(var f in PointClick(Hit(fruit.name),1,false,6))yield return f;
        Require(fruit.GetComponent<VRCPickup>().IsHeld,"Regrab shared mikan");
        foreach(var f in UseHeld(2,8))yield return f;
        fruit.GetComponent<VRC.Udon.UdonBehaviour>().SendCustomEvent("PutBack");
        foreach(string key in new[]{"Asagi","Shino","Ruri","Hagi","Aoba","Seigaiha"}){
            var p=Find("Hold "+key);
            foreach(var f in To(p.transform.position.x,-12.682f))yield return f;
            foreach(var f in PickShopItem(key))yield return f;
        }
        for(int i=0;i<166;i++)yield return 0;
        foreach(var spot in plan.pickups.Where(x=>x.p[2]<-11.1 && x.p[2]>-12.4))
            Require(Vector3.Distance(Find(spot.n).transform.position,spot.Position)<.005f,"Back in place "+spot.n);
    }
}
#endif
