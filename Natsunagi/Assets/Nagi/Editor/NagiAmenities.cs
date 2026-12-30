using System;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UdonSharpEditor;
using VRC.SDK3.Components;
using VRC.SDKBase;
using static IslandAssets;

public static partial class NagiAssemble
{
    static Transform Child(string label,Transform parent){
        var t=Group(label).transform;
        if(t.childCount==0)throw new InvalidOperationException("Missing mesh group "+label);
        t.SetParent(parent,true);
        return t;
    }
    static AudioClip Clip(string name)=>AssetDatabase.LoadAssetAtPath<AudioClip>(Art+name+".wav");
    static NagiDrink Refreshment(GameObject obj,Spot s,VRCPickup pickup,VRCObjectSync sync,BoxCollider target){
        var u=obj.AddUdonSharpComponent<NagiDrink>();
        u.pose=sync;u.pickup=pickup;
        var water=obj.transform.Find("Liquid");
        u.gesture=s.n.StartsWith("Hold Pillow")?1:s.n=="Hold Goldfish fan"?2:0;
        u.kind=water?1:s.n.EndsWith(" float")?2:(s.n=="Hold Summer letter"||u.gesture!=0)?0:3;
        bool dango=s.n=="Hold Hanami dango";
        bool parfait=s.n=="Hold Strawberry parfait"||dango;
        bool shop=parfait||s.n=="Hold Island mikan"||s.n=="Hold Shirokuma"||
            s.n=="Hold Seigaiha"||s.n=="Hold Hagi"||s.n=="Hold Ruri"||
            s.n=="Hold Aoba"||s.n=="Hold Shino"||s.n=="Hold Asagi";
        if(shop){
            u.kind=parfait?4:s.n=="Hold Shirokuma"?5:0;
            // These three items can be passed between players. Only the panel resets them.
            u.returnDelay=(s.n=="Hold Island mikan"||s.n=="Hold Strawberry parfait"||s.n=="Hold Shirokuma")?0f:.065f;
            u.rack=obj.transform.position;u.upright=obj.transform.rotation;
            pickup.proximity=s.n=="Hold Island mikan"?2.3f:2.02f;
            if(parfait&&!dango){
                var garnish=Block(obj,new Vector3(.168f,.079f,.12f));
                garnish.center=new Vector3(.006f,.162f,0);u.canHit=garnish;
            }
        }
        if(u.gesture!=0){
            bool pillow=u.gesture==1;
            u.body=obj.GetComponent<Rigidbody>();
            u.body.mass=pillow?.42f:.071f;
            u.body.drag=.67f;u.body.angularDrag=2.6f;
            pickup.proximity=2.62f;
            pickup.UseText=pillow?"捏捏枕头 · Squeeze":"扇风 · Wave";
            u.feedback=Sound(pillow?"Cotton":"Uchiwa",obj.transform,.43f,false,s.Position,true);
            var pivot=s.Position+Vector3.up*(pillow?0f:-.227f);
            u.fabric=Node(pillow?"Loft":"Handle",obj.transform,pivot,s.Rotation).transform;
            foreach(var renderer in obj.GetComponentsInChildren<MeshRenderer>())
                renderer.transform.SetParent(u.fabric,true);
            if(!pillow){
                u.slips=ColorFor("Chit");
                var grip=Node("Bamboo grip",obj.transform,pivot,s.Rotation).transform;
                grip.localPosition=new Vector3(.073f,-.205f,.0f);
                grip.localRotation=Quaternion.Euler(6,0,-80);
                pickup.ExactGrip=grip;pickup.orientation=VRC_Pickup.PickupOrientation.Grip;
            }
        }
        if(s.n=="Hold Summer letter"){
            u.slot=Node(plan.slot.n,Group("39 Small gestures").transform,plan.slot.Position,plan.slot.Rotation).transform;
            u.feedback=Sound("Paper",u.slot,.41f,false,plan.slot.Position,true);
            u.postmark=Clip("Stamp");
            pickup.UseText="靠近红邮筒寄信 · Post at red box";
        }
        u.portions=u.kind==3?-2:4;
        u.scaleMarks=Array.Empty<GameObject>();
        if(u.kind!=0){
            u.feedback=Sound("Sip",obj.transform,.52f,false,s.Position,true);
            u.sip=u.feedback.clip;u.refill=Clip("Pour");u.pop=Clip("Tab");u.roll=Clip("Vend");
            pickup.UseText="喝一口 · Sip  4/4";
            pickup.proximity=1.85f;
        }
        if(parfait){
            u.scaleMarks=Enumerable.Range(1,4).Select(k=>Child((dango?"Float Dango ":"Float Parfait ")+k,obj.transform).gameObject).ToArray();
            foreach(var part in u.scaleMarks){
                var children=part.GetComponentsInChildren<MeshRenderer>();
                var bounds=children[0].bounds;
                foreach(var m in children)bounds.Encapsulate(m.bounds);
                var pivot=bounds.center;
                if(!dango)pivot.y=bounds.min.y;
                var delta=pivot-part.transform.position;
                part.transform.position=pivot;
                foreach(var m in children)m.transform.position-=delta;
            }
            pickup.UseText="吃一口 · Taste  4/4";pickup.proximity=2.02f;
        }
        if(u.kind==5){
            u.portions=-3;u.canHit=target;target.enabled=false;pickup.pickupable=false;
            u.nectar=Node("Shaved ice filling",obj.transform,s.Position+Vector3.up*.006f,s.Rotation).transform;
            pickup.UseText="吃一口 · Scoop  4/4";pickup.proximity=2.02f;
        }
        if(water){
            u.tea=water.GetComponent<MeshRenderer>().sharedMaterial;
            u.steam=obj.transform.Find("Vapour").gameObject;
        }else if(u.kind==2){
            string name=s.n.Split(' ')[1];
            u.nectar=Child("Juice "+name,obj.transform);
            u.topping=Child("Float "+name,obj.transform);
        }else if(u.kind==3){
            string name=s.n.Substring(5);
            u.shell=Node("Can",obj.transform,s.Position,s.Rotation).transform;
            foreach(var renderer in obj.GetComponentsInChildren<MeshRenderer>())
                renderer.transform.SetParent(u.shell,true);
            u.ring=Child("Tab "+name,u.shell);
            u.opening=Child("Opened "+name,u.shell).gameObject;
            u.scaleMarks=Enumerable.Range(0,4).Select(k=>Child("Mark "+name+" "+k,u.shell).gameObject).ToArray();
            u.opening.SetActive(false);
            u.shell.gameObject.SetActive(false);
            u.canHit=target;
            target.enabled=false;
            pickup.pickupable=false;
            pickup.proximity=2.35f;
            pickup.UseText="拉开拉环 · Open";
        }
        Layer(obj,13);
        BakeUdon(u);
        return u;
    }
    static void IceMaker(){
        var wheel=Group("Kori wheel").transform;
        var obj=Node("Kakigori",Group("39 Small gestures").transform,wheel.position,wheel.rotation);
        wheel.SetParent(obj.transform,true);
        obj.layer=8;
        // Separate shallow volumes keep the centre of the bowl easy to pick up
        // from a standing viewpoint. Both dispatch to one networked crank.
        var touch=Block(obj,new Vector3(.224f,.412f,.409f),true);
        touch.center=new Vector3(.043f,0,0);
        var press=Block(obj,new Vector3(.447f,.282f,.276f),true);
        press.center=new Vector3(-.282f,-.052f,0);
        var spindle=Block(obj,new Vector3(.184f,.135f,.11f),true);
        spindle.center=new Vector3(-.282f,.133f,0);
        var ice=obj.AddUdonSharpComponent<NagiKori>();
        ice.wheel=wheel;
        ice.bowl=Group("Hold Shirokuma").GetComponent<VRCPickup>();
        ice.serving=ice.bowl.GetComponent<NagiDrink>();
        ice.spindle=Child("Kori spindle",obj.transform);
        ice.block=Child("Kori block",obj.transform);
        ice.snow=Child("Float Kori snow",ice.serving.nectar);

        var tray=Block(obj,new Vector3(.20f,.14f,.19f),true);
        tray.center=obj.transform.InverseTransformPoint(ice.bowl.transform.position);
        ice.serving.emptyDish=tray;
        ice.serving.nectar.gameObject.SetActive(false);
        BakeUdon(ice.serving);
        ice.sauces=Enumerable.Range(0,3).Select(i=>Child("Float Syrup "+i,ice.serving.nectar).gameObject).ToArray();
        ice.sauces[1].SetActive(false);ice.sauces[2].SetActive(false);
        Layer(ice.bowl.gameObject,13);
        ice.flakes=Child("Kori flakes",obj.transform);
        ice.streams=new[]{ice.flakes,Child("Kori flurry A",obj.transform),Child("Kori flurry B",obj.transform)};
        foreach(var stream in ice.streams)stream.gameObject.SetActive(false);
        ice.grinding=Sound("Kakigori",obj.transform,.32f,false,wheel.position,true);
        ice.grinding.name="Grinding ice";
        var use=BakeUdon(ice);
        use.proximity=2.55f;use.interactText="把碗放在托盘附近再刨冰 · Place bowl by tray";
    }
    static GameObject AimTarget(Spot s,Transform hub){
        var o=Node(s.n,hub,s.Position,s.Rotation);
        o.layer=8;
        Block(o,Spot.To3(s.d),true);
        return o;
    }
    static void RoomControls(){
        var hub=Group("39 Small gestures").transform;
        var controls=new NagiComfort[4];
        foreach(var s in plan.comfort){
            int k=s.index;
            var row=AimTarget(s,hub).AddUdonSharpComponent<NagiComfort>();
            row.mode=k;row.partner=controls[k];
            row.surfaces=Array.Empty<Material>();
            if(!row.partner){
                controls[k]=row;
                if(k==0||k==1)row.surfaces=new[]{ColorFor(k==0?"TeaSash":"WestSash")};
                if(k==2)row.surfaces=colors.Values.Where(m=>m.HasProperty("_BedLight")).ToArray();
                if(k==3)row.surfaces=new[]{ColorFor("Carp"),ColorFor("Pool")};
                var at=k==3?new Vector3(-13.25f,.3f,-16.25f):s.Position;
                row.sound=Sound(k==3?"KoiDrop":k==2?"Porcelain":"Slider",Group("16 Shore sounds").transform,
                    k==3?.58f:k==2?.26f:.34f,false,at,true);
            }
            var u=BakeUdon(row);
            u.interactText=s.label;u.proximity=k==1?3.18f:k==2?2.85f:2.5f;
        }
    }
    static void Amenities(){
        var root=Group("27 At the counter").transform;
        var shore=Group("31 Tide pools").AddUdonSharpComponent<NagiShore>();
        shore.sea=ColorFor("Sea");
        shore.floatEntries=Group("13 Stations").GetComponentsInChildren<VRC.SDK3.Components.VRCStation>()
            .Where(x=>x.transform.position.y<-.5f).Select(x=>x.stationEnterPlayerLocation).ToArray();
        if(shore.floatEntries.Length!=4)throw new InvalidOperationException("Missing float seat");
        WaterLight(shore);
        shore.splash=Sound("Wade",Group("16 Shore sounds").transform,.343f,false,Vector3.zero,false);
        shore.footfalls=new[]{"Wade","Wade2","Wade3","Wade4","Wade5","Wade6"}.Select(Clip).ToArray();
        BakeUdon(shore);
        var fan=root.gameObject.AddUdonSharpComponent<NagiFan>();
        fan.motor=Child("Fan cage",root);
        fan.blades=Child("Fan rotor",fan.motor);
        fan.keys=Enumerable.Range(0,4).Select(j=>Child("Fan key "+j,root)).ToArray();
        fan.wind=Sound("Fan",fan.motor,0f,false,fan.motor.position,true);
        CloseEffect(fan.wind,1.45f,5.5f,84);
        fan.wind.loop=true;
        fan.click=Sound("Porcelain",root,.64f,false,fan.motor.position,true);
        CloseEffect(fan.click,1.25f,4.75f,76);
        BakeUdon(fan);
        foreach(var s in plan.fanKeys.Concat(plan.selections)){
            var obj=AimTarget(s,root);
            var choice=obj.AddUdonSharpComponent<NagiChoice>();
            if(s.n.StartsWith("Select ")){
                string name=new[]{"Ramune","Cherry","Lemon","Coffee"}[s.index];
                choice.can=Group("Hold "+name).GetComponent<NagiDrink>();
            }else{
                choice.fan=fan;
                choice.speed=s.index;
            }
            var u=BakeUdon(choice);
            u.interactText=s.label;u.proximity=2.25f;
        }
        var viewer=plan.scopes.Single();
        var scope=AimTarget(viewer,root).AddUdonSharpComponent<NagiViewer>();
        scope.head=Child("Brass optics",root);
        scope.screen=Child("Optical screen",root).gameObject;
        scope.screen.SetActive(false);
        scope.click=Sound("Porcelain",root,.48f,false,viewer.Position,true);
        var cam=Node("Finder lens",root,scope.head.position+Vector3.up*.265f,Quaternion.identity).AddComponent<Camera>();
        cam.enabled=false;
        cam.stereoTargetEye=StereoTargetEyeMask.None;
        cam.aspect=1.5f;cam.fieldOfView=14.7f;
        cam.allowHDR=false;cam.allowMSAA=true;
        cam.renderingPath=RenderingPath.Forward;
        cam.clearFlags=CameraClearFlags.Skybox;
        cam.targetTexture=ViewTarget();
        cam.nearClipPlane=10.2f;cam.farClipPlane=800;
        cam.cullingMask=(1<<0)|(1<<11);
        cam.useOcclusionCulling=false;
        scope.lens=cam;
        var lens=BakeUdon(scope);
        lens.interactText=viewer.label;lens.proximity=2.14f;
        var s0=plan.wipers.Single();
        var wipe=AimTarget(s0,root).AddUdonSharpComponent<NagiWiper>();
        wipe.leftArm=Child("Wiper arm 0",root);
        wipe.rightArm=Child("Wiper arm 1",root);
        wipe.leftBlade=Child("Wiper blade 0",wipe.leftArm);
        wipe.rightBlade=Child("Wiper blade 1",wipe.rightArm);
        wipe.motor=Sound("Wiper",root,.265f,false,s0.Position,true);
        var switcher=BakeUdon(wipe);switcher.interactText=s0.label;switcher.proximity=2.01f;
    }
}
