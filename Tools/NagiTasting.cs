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
        if(name=="Strawberry parfait"){
            Require(Read(p.gameObject,"portions")==4,"No bite on pickup");
            foreach(int n in new[]{3,2,1,0,4}){
                foreach(var f in UseHeld())yield return f;
                int shown=0;
                for(int k=1;k<=4;k++){
                    var layer=p.transform.Find("Float Parfait "+k);
                    if(layer && layer.gameObject.activeInHierarchy)shown++;
                }
                Require(p.IsHeld&&Read(p.gameObject,"portions")==n&&shown==n,"Eat / refill, "+shown+" real layers in glass, expected "+n);
            }
        }
        foreach(var f in UseHeld(2,8))yield return f;
        Require(!p.IsHeld,"Release "+name);
        if(name=="Strawberry parfait"||name=="Shirokuma"){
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
        foreach(var f in To(.14f,-12.438f))yield return f;
        var crank=Find("Kakigori");var bowl=Find("Hold Shirokuma").GetComponent<VRCPickup>();
        var wheel=Find("Kori wheel").transform;
        for(int i=1;i<=3;i++){
            var q=wheel.rotation;
            foreach(var f in PointClick(Hit("Kakigori")))yield return f;
            bool spin=false;bool ice=false;
            for(int k=0;k<900;k++){
                spin|=Quaternion.Angle(q,wheel.rotation)>5f;
                ice|=Find("Kori flakes")!=null;
                if(bowl.pickupable&&k>5)break;
                yield return 0;
            }
            Require(spin&&ice&&bowl.pickupable&&Read(crank,"recipe")==i%3&&Find("Float Syrup "+(i%3))&&Quaternion.Angle(q,wheel.rotation)<.15f,
                "Turn wheel, shave and finish bowl "+i+" (motion="+spin+", flakes="+ice+", recipe="+Read(crank,"recipe")+")");
        }
        foreach(var f in PickShopItem("Shirokuma"))yield return f;
        foreach(var f in To(-.615f,-12.675f))yield return f;
        foreach(var f in PickShopItem("Island mikan"))yield return f;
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
