using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;
using UdonSharpEditor;
using VRC.Udon;
using VRC.Core;
using VRC.SDK3.Components;
using VRC.SDKBase;
using VRC.SDKBase.Editor;
using VRC.SDKBase.Network;
using VRC.Editor;
using static IslandAssets;
using Object=UnityEngine.Object;

public static partial class NagiAssemble
{
    const string PrefabDir="Packages/com.vrchat.worlds/Samples/UdonExampleScene/Prefabs/";
    public static GameObject Template(string s,Transform parent)
    {
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDir+s+".prefab");
        if(prefab==null)throw new FileNotFoundException(s);
        var obj=Object.Instantiate(prefab,parent);
        obj.name=prefab.name;
        return obj;
    }
    static BoxCollider Block(GameObject obj,Vector3 size,bool trigger=false)
    {
        var box=obj.AddComponent<BoxCollider>();
        box.size=size;box.isTrigger=trigger;return box;
    }
    static void Layer(GameObject obj,int layer)
    {
        foreach(var t in obj.GetComponentsInChildren<Transform>(true))t.gameObject.layer=layer;
    }
    static void Walking()
    {
        var root=Group("12 Collision");
        foreach(var s in plan.solid)
        {
            var obj=Node(s.n,root.transform,s.Position,s.Rotation);
            Block(obj,Spot.To3(s.d));
            obj.layer=11;
        }
        var seats=Group("13 Stations");
        int k=0;
        foreach(var s in plan.seats)
        {
            var chair=Template("VRCChair/VRCChair3",seats.transform);
            chair.name="Seat "+(++k).ToString("00");
            var deco=chair.transform.Find("VRC_chair_udon");
            if(deco)Object.DestroyImmediate(deco.gameObject);
            chair.transform.SetPositionAndRotation(s.Position,s.Rotation);
            var station=chair.GetComponent<VRC.SDK3.Components.VRCStation>();
            station.seated=true;station.disableStationExit=false;
            // Seat roots remain on the clickable rim. The seated avatar is
            // rooted at foot level. Start with a 1.5 m eye height before Udon loads.
            bool onRing=s.n.EndsWith("Float");
            station.stationEnterPlayerLocation.localPosition=onRing?new Vector3(0,-.399f,.342f):Vector3.zero;
            station.stationExitPlayerLocation.position=Spot.To3(s.exit);
            var hit=chair.GetComponent<BoxCollider>();hit.isTrigger=true;
            hit.center=new Vector3(0,.098f,.011f);hit.size=new Vector3(s.width,.252f,.492f);
            var udon=chair.GetComponent<UdonBehaviour>();
            udon.interactText=s.n;udon.proximity=1.75f;
            Layer(chair,8);
        }
    }
    static NagiDrink[] Items()
    {
        var items=new List<NagiDrink>();
        var root=Group("14 Keepsakes");
        foreach(var s in plan.pickups)
        {
            var obj=Group(s.n);
            obj.transform.SetParent(root.transform,true);
            Layer(obj,13);
            var target=Block(obj,Spot.To3(s.d));
            var rb=obj.AddComponent<Rigidbody>();rb.mass=.21f;rb.drag=.18f;rb.angularDrag=1.23f;
            // VRCObjectSync handles smoothing. Native interpolation can overwrite an
            // instantaneous transform change during a pool reset in ClientSim.
            rb.interpolation=RigidbodyInterpolation.None;
            rb.isKinematic=true;rb.useGravity=false;
            rb.collisionDetectionMode=CollisionDetectionMode.ContinuousSpeculative;
            var p=obj.AddComponent<VRCPickup>();
            p.pickupable=true;p.DisallowTheft=true;p.proximity=1.44f;
            p.AutoHold=VRC_Pickup.AutoHoldMode.Yes;
            p.allowManipulationWhenEquipped=true;
            p.InteractionText=s.label;p.orientation=VRC_Pickup.PickupOrientation.Any;
            p.ThrowVelocityBoostScale=0f;
            var sync=obj.AddComponent<VRCObjectSync>();
            sync.AllowCollisionOwnershipTransfer=false;
            sync.ForceKinematicOnRemote=true;
            var tea=obj.transform.Find("Liquid");
            if(tea){
                // Make the outside of the loop a real hold/collision target.
                if(s.n=="Hold Umi"||s.n=="Hold Sora"){
                    var handle=Block(obj,new Vector3(.046f,.068f,.018f));
                    handle.center=new Vector3(.075f,.004f,0);
                }
                rb.mass=.265f;
                rb.centerOfMass=new Vector3(.004f,-.022f,0);
                var flow=tea.gameObject.AddUdonSharpComponent<NagiTea>();
                flow.surface=tea.GetComponent<MeshRenderer>().sharedMaterial;
                BakeUdon(flow);
            }
            items.Add(Refreshment(obj,s,p,sync,target));
        }
        return items.ToArray();
    }
    static GameObject Mirror(Transform parent,Spot spot,string name)
    {
        var m=Template("VRCMirror",parent);
        m.name=name;
        m.transform.SetPositionAndRotation(spot.Position,spot.Rotation);
        m.transform.localScale=new Vector3(spot.d[0],spot.d[1],1);
        Object.DestroyImmediate(m.GetComponent<BoxCollider>());
        var mirror=m.GetComponent<VRCMirrorReflection>();
        mirror.m_DisablePixelLights=true;mirror.TurnOffMirrorOcclusion=true;
        mirror.m_ReflectLayers=(1<<0)|(1<<9)|(1<<13)|(1<<17)|(1<<18)|(1<<11)|(1<<10);
        var so=new SerializedObject(mirror);
        // SDK 3.10.7 has fixed 256, 512 and 1024 only. Auto follows the eye
        // or display resolution, including the client's Unlimited option.
        so.FindProperty("mirrorResolution").intValue=0;
        so.FindProperty("maximumAntialiasing").intValue=8;
        so.ApplyModifiedPropertiesWithoutUndo();
        if(!m.GetComponent<MeshRenderer>().sharedMaterial)throw new Exception("VRChat mirror material missing");
        m.SetActive(false);
        return m;
    }
    static AudioSource Sound(string name,Transform parent,float volume,bool loop,Vector3 pos,bool spatial)
    {
        var obj=Node(name,parent,pos,Quaternion.identity);
        var a=obj.AddComponent<AudioSource>();
        a.clip=AssetDatabase.LoadAssetAtPath<AudioClip>(Art+name+".wav");
        if(!a.clip)throw new FileNotFoundException(name);
        a.playOnAwake=loop;a.loop=loop;a.volume=volume;a.spatialBlend=spatial?1:0;
        a.dopplerLevel=0;a.rolloffMode=AudioRolloffMode.Logarithmic;a.minDistance=1.6f;a.maxDistance=12f;
        var sp=obj.AddComponent<VRCSpatialAudioSource>();
        sp.EnableSpatialization=spatial;sp.Gain=0;sp.Near=1.5f;sp.Far=12f;
        if(name=="Furin"||name=="GlassTap"){
            bool ambient=name=="Furin";
            a.minDistance=ambient?3.05f:2.66f;
            a.maxDistance=ambient?23f:19f;
            sp.Near=a.minDistance;sp.Far=a.maxDistance;
            a.priority=ambient?118:77;
        }
        return a;
    }
    // Match Unity attenuation in ClientSim to the SDK near/far field in VRChat.
    static void CloseEffect(AudioSource a,float near,float far,int priority)
    {
        a.minDistance=near;a.maxDistance=far;
        a.rolloffMode=AudioRolloffMode.Linear;a.priority=priority;
        var space=a.GetComponent<VRCSpatialAudioSource>();
        space.Near=near;space.Far=far;space.Gain=0f;
    }
    static UdonBehaviour BakeUdon(UdonSharp.UdonSharpBehaviour u)
    {
        UdonSharpEditorUtility.CopyProxyToUdon(u);
        var b=UdonSharpEditorUtility.GetBackingUdonBehaviour(u);
        if(!b||!b.programSource)throw new InvalidDataException("Udon binding "+u.name);
        EditorUtility.SetDirty(b);EditorUtility.SetDirty(u);
        return b;
    }
    static void Story()
    {
        var root=Group("17 Field notes");
        var rustle=Sound("Paper",root.transform,.33f,false,plan.journal.Position,true);
        NagiJournal main=null;
        foreach(var s in plan.leaves.OrderByDescending(x=>x.index)){
            var obj=Node(s.n,root.transform,s.Position,s.Rotation);
            obj.layer=8;
            Block(obj,Spot.To3(s.d),true);
            var page=obj.AddUdonSharpComponent<NagiJournal>();
            page.book=main;
            page.direction=s.index;
            page.paper=ColorFor("Journal");
            page.rustle=rustle;
            if(!main)main=page;
            var b=BakeUdon(page);
            b.interactText=s.index==1?"下一页 · Next page":"上一页 · Previous page";
            b.proximity=2.35f;
        }
        var clock=Group("18 Station time").AddUdonSharpComponent<NagiClock>();
        clock.hour=Group("Clock Hours").transform;
        clock.minute=Group("Clock Minutes").transform;
        clock.second=Group("Clock Seconds").transform;
        clock.portHour=Group("Clock Port Hours").transform;
        clock.portMinute=Group("Clock Port Minutes").transform;
        clock.portSecond=Group("Clock Port Seconds").transform;
        foreach(var hand in new[]{clock.hour,clock.minute,clock.second,clock.portHour,clock.portMinute,clock.portSecond})
            hand.SetParent(clock.transform,true);
        clock.portHour.localRotation=Quaternion.Euler(0,0,-83);
        clock.portMinute.localRotation=Quaternion.Euler(0,0,-282);
        clock.portSecond.localRotation=Quaternion.Euler(0,0,-31);
        clock.hour.localRotation=Quaternion.Euler(0,-90,-83);
        clock.minute.localRotation=Quaternion.Euler(0,-90,-282);
        clock.second.localRotation=Quaternion.Euler(0,-90,-31);
        BakeUdon(clock);
    }
    static void StampWalk()
    {
        var hub=Group("23 Summer walk").transform;
        var s=plan.passport;
        var obj=Group(s.n);obj.transform.SetParent(hub,true);
        Block(obj,Spot.To3(s.d));
        var rb=obj.AddComponent<Rigidbody>();
        rb.mass=.162f;rb.useGravity=false;rb.isKinematic=true;
        rb.collisionDetectionMode=CollisionDetectionMode.ContinuousSpeculative;
        var pickup=obj.AddComponent<VRCPickup>();
        pickup.proximity=1.82f;pickup.AutoHold=VRC_Pickup.AutoHoldMode.Yes;
        pickup.pickupable=true;pickup.allowManipulationWhenEquipped=true;
        pickup.InteractionText="拿起散步帖 · Local guide";
        pickup.UseText="翻页或盖章 · Turn or stamp";
        pickup.orientation=VRC_Pickup.PickupOrientation.Grip;
        var grip=Node("Right edge",obj.transform,Vector3.zero,Quaternion.identity).transform;
        grip.localPosition=new Vector3(.138f,0,-.085f);
        // ClientSim desktop hand: X(-35) Z(-90) followed by grip Y(35).
        // Cancel the roll and pitch the pages toward the reader.
        grip.localRotation=Quaternion.Euler(73,0,-90);
        pickup.ExactGrip=grip;
        Layer(obj,13);
        var guide=obj.AddUdonSharpComponent<NagiWalkbook>();
        guide.pickup=pickup;guide.body=rb;
        guide.home=s.Position;guide.facing=s.Rotation;
        guide.paper=ColorFor("Passport");
        guide.turn=Sound("Paper",obj.transform,.26f,false,s.Position,true);
        guide.presses=new NagiHanko[4];
        foreach(var place in plan.seals){
            var hit=Node(place.n,hub,place.Position,place.Rotation);
            int idx=place.index;
            hit.layer=8;
            Block(hit,Spot.To3(place.d),true);
            var press=hit.AddUdonSharpComponent<NagiHanko>();
            press.guide=guide;guide.presses[idx]=press;press.index=idx;
            press.handle=Group("Hanko "+(idx+1)).transform;
            press.handle.SetParent(hit.transform,true);
            press.receipt=Group("Seal slip "+(idx+1));
            press.receipt.transform.SetParent(hit.transform,true);press.receipt.SetActive(false);
            press.impact=Sound("Stamp",hit.transform,.48f,false,place.Position,true);
            var b=BakeUdon(press);
            b.interactText="盖章 · "+new[]{"邮局","风铃","小路","汐音"}[idx]+" / 0"+(idx+1);
            b.proximity=2.15f;
        }
        BakeUdon(guide);
    }
    static void Preferences(Light sun,NagiDrink[] items)
    {
        var root=Group("15 Local settings");
        var mirror=Mirror(root.transform,plan.mirror,"Lobby mirror");
        var bedMirror=Mirror(root.transform,plan.roomMirror,"Bedroom mirror");
        var surf=Group("16 Shore sounds");
        var song=Sound("SummerLetters",root.transform,.315f,true,Vector3.zero,false);
        song.priority=58;
        Sound("Foam",surf.transform,.37f,true,Vector3.zero,false);
        Sound("Furin",surf.transform,.56f,true,new Vector3(-.05f,2.21f,2.76f),true);
        var bell=plan.chime;
        if(bell!=null){
            var hit=Node(bell.n,Group("19 Chime garden").transform,bell.Position,bell.Rotation);
            hit.layer=8;
            Block(hit,Spot.To3(bell.d),true);
            var wish=hit.AddUdonSharpComponent<NagiFurin>();
            wish.slips=ColorFor("Chit");
            wish.strike=Sound("GlassTap",surf.transform,.58f,false,bell.Position,true);
            var behaviour=BakeUdon(wish);
            behaviour.interactText="拨动风铃 · Ring the bell";
            behaviour.proximity=2.2f;
        }
        for(int j=0;j<plan.touchBells.Length;j++){
            var s=plan.touchBells[j];
            var hit=AimTarget(s,root.transform);
            var bellTap=hit.AddUdonSharpComponent<NagiFurin>();
            bellTap.slips=ColorFor("Chit");
            bellTap.strike=Sound("GlassTap",surf.transform,.43f,false,s.Position,true);
            bellTap.strike.name="Glass "+s.n;
            bellTap.strike.pitch=.878f+.069f*j;
            var u=BakeUdon(bellTap);
            u.interactText="轻拨玻璃风铃 · Ring";u.proximity=2.57f;
        }
        var kitten=Node("Pet Mugi",Group("25 Mugi").transform,plan.cat.Position,plan.cat.Rotation);
        kitten.layer=8;
        Block(kitten,Spot.To3(plan.cat.d),true);
        var pet=kitten.AddUdonSharpComponent<NagiMugi>();
        pet.coat=ColorFor("Calico");
        pet.purr=Sound("Purr",kitten.transform,.81f,false,plan.cat.Position,true);
        CloseEffect(pet.purr,1.35f,5.15f,68);
        var stroke=BakeUdon(pet);
        stroke.proximity=1.81f;stroke.interactText="摸摸小麦 · Pet Mugi";
        var feedback=Sound("Porcelain",root.transform,.23f,false,Vector3.zero,false);
        var panel=Child(plan.remote.n,root.transform);
        var handle=Block(panel.gameObject,Spot.To3(plan.remote.d));
        handle.center=new Vector3(0,.187f,0);
        var body=panel.gameObject.AddComponent<Rigidbody>();
        body.isKinematic=true;body.useGravity=false;
        body.collisionDetectionMode=CollisionDetectionMode.ContinuousSpeculative;
        var pickup=panel.gameObject.AddComponent<VRCPickup>();
        pickup.proximity=2.25f;pickup.pickupable=true;
        pickup.AutoHold=VRC_Pickup.AutoHoldMode.Yes;
        pickup.orientation=VRC_Pickup.PickupOrientation.Grip;
        pickup.allowManipulationWhenEquipped=true;
        pickup.InteractionText="移动面板 · Grab handle";
        pickup.UseText="放下悬停 · Place";
        var grip=Node("Brass handle",panel,Vector3.zero,Quaternion.identity).transform;
        grip.localPosition=new Vector3(.079f,.218f,0f);
        grip.localRotation=Quaternion.Euler(-19,0,-90);
        pickup.ExactGrip=grip;
        var remote=panel.gameObject.AddUdonSharpComponent<NagiRemote>();
        remote.pickup=pickup;remote.body=body;remote.grip=grip;
        remote.lobbyMirror=mirror;
        remote.roomMirror=bedMirror;
        remote.lobbyLabel=Child("Lobby label",panel).gameObject;
        remote.roomLabel=Child("Room label",panel).gameObject;
        remote.roomLabel.SetActive(false);
        remote.home=plan.remote.Position;remote.dock=plan.remote.Rotation;
        remote.bedside=new Vector3(-4.825f,1.108f,-1.875f);
        foreach(string led in new[]{"LED0","LED1","LED2","LED4","LED5","LED6"}){
            var lamp=Child(led,panel).gameObject;
            lamp.SetActive(led=="LED4"||led=="LED1"||led=="LED6");
        }
        remote.lamp=Group("LED2");
        Layer(panel.gameObject,13);
        BakeUdon(remote);
        foreach(var s in plan.docks){
            var recall=AimTarget(s,root.transform).AddUdonSharpComponent<NagiDock>();
            recall.remote=remote;recall.bedroom=s.index==1;recall.click=feedback;
            var b=BakeUdon(recall);
            b.interactText="召回面板 · Recall";b.proximity=2.72f;
        }
        var main=new NagiSwitch[7];
        var titles=new[]{"星夜 / Night","海浪 / Waves","镜子 / HD mirror","归位 / Return loose props","晴空 / Day","夕照 / Sunset","音乐 / Music"};
        foreach(var s in plan.buttons.OrderBy(x=>x.index)){
            var hit=Node("Panel · "+titles[s.index].Replace(" / "," · "),panel,s.Position,s.Rotation);
            hit.layer=8;Block(hit,Spot.To3(s.d),true);
            var u=hit.AddUdonSharpComponent<NagiSwitch>();
            u.mode=s.index;u.state=s.index==1||s.index==4||s.index==6;
            if(s.index==6)u.song=song;
            u.clickSound=feedback;
            main[s.index]=u;
            u.target=s.index==1?surf:null;
            u.keyLight=s.index==0?sun:null;
            u.objects=s.index==3?items:Array.Empty<NagiDrink>();
            u.paint=s.index==0?colors.Values.ToArray():Array.Empty<Material>();
            u.timekeeper=main[0];
            u.remote=remote;
            u.lamps=s.index==0?new[]{Group("LED0"),Group("LED4"),Group("LED5")}:
                s.index==1?new[]{Group("LED1")}:s.index==6?new[]{Group("LED6")}:Array.Empty<GameObject>();
            var b=BakeUdon(u);
            b.interactText=titles[s.index];b.proximity=2.45f;
        }
        Festival(main[0]);
    }
    static Light Lighting()
    {
        RenderSettings.skybox=ColorFor("Sky");RenderSettings.fog=false;
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=new Color(.694f,.834f,.932f);
        RenderSettings.ambientEquatorColor=new Color(.774f,.838f,.811f);
        RenderSettings.ambientGroundColor=new Color(.494f,.393f,.305f);
        RenderSettings.ambientIntensity=.78f;
        RenderSettings.reflectionIntensity=.82f;
        RenderSettings.defaultReflectionResolution=128;
        var light=Group("11 Sun for avatars").AddComponent<Light>();
        light.type=LightType.Directional;light.color=new Color(1,.963f,.906f);
        light.intensity=1.02f;light.shadows=LightShadows.Soft;
        light.shadowStrength=.84f;
        light.shadowResolution=LightShadowResolution.High;
        light.shadowBias=.022f;
        light.shadowNormalBias=.27f;
        light.shadowNearPlane=.14f;
        light.transform.rotation=Quaternion.LookRotation(new Vector3(-.51f,-.437f,-.81f));
        light.transform.position=new Vector3(2,7,5);
        light.renderMode=LightRenderMode.ForcePixel;
        RenderSettings.sun=light;
        return light;
    }
    static void Spawn()
    {
        var obj=Template("VRCWorld",null);
        obj.transform.SetPositionAndRotation(plan.spawn.Position,plan.spawn.Rotation);
        var d=obj.GetComponent<VRCSceneDescriptor>();
        d.spawns=new[]{obj.transform};
        d.RespawnHeightY=-2.5f;d.spawnRadius=0;d.autoSpatializeAudioSources=false;
        d.capacity=12;
        d.ObjectBehaviourAtRespawnHeight=VRC_SceneDescriptor.RespawnHeightBehaviour.Respawn;
        d.DynamicMaterials=colors.Values.ToList();
        d.gravity=new Vector3(0,-9.81f,0);
        var pm=obj.GetComponent<PipelineManager>();
        if(!pm)pm=obj.AddComponent<PipelineManager>();
        pm.blueprintId="";
        INetworkIDContainer target=d;
        NetworkIDAssignment.ConfigureNetworkIDs(target,out List<NetworkIDAssignment.SetErrorLocation> errors,NetworkIDAssignment.SetError.IncompatibleTypes);
        if(errors.Count>0)throw new InvalidDataException("Conflicting SDK network IDs");
        EditorUtility.SetDirty(d);
        Debug.Log("NAGI Assigned "+target.NetworkIDCollection.Count+" SDK network IDs");
    }
    [MenuItem("Natsunagi/Assemble from baked model")]
    public static void Run()
    {
        if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        if(!UpdateLayers.AreLayersSetup())UpdateLayers.SetupEditorLayers();
        if(!UpdateLayers.IsCollisionLayerMatrixSetup())UpdateLayers.SetupCollisionLayerMatrix();
        UdonSharp.Compiler.UdonSharpCompilerV1.CompileSync();
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Model();
        Walking();
        var sun=Lighting();
        Story();
        StampWalk();
        var pickups=Items();
        IceMaker();
        Workshops();
        Amenities();
        RoomControls();
        Preferences(sun,pickups);
        Spawn();
        // Append the new participant only after IDs for the existing world are assigned.
        Cinema();
        var descriptor=Object.FindObjectOfType<VRCSceneDescriptor>();
        INetworkIDContainer network=descriptor;
        NetworkIDAssignment.ConfigureNetworkIDs(network,out List<NetworkIDAssignment.SetErrorLocation> issue,NetworkIDAssignment.SetError.IncompatibleTypes);
        if(issue.Count!=0)throw new InvalidDataException("Cinema network registration");
        EditorUtility.SetDirty(descriptor);
        Debug.Log("NAGI Cinema network count "+network.NetworkIDCollection.Count);
        AssetDatabase.SaveAssets();
        if(!EditorSceneManager.SaveScene(scene,SceneFile))throw new Exception("Could not save scene");
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(SceneFile,true)};
        AssetDatabase.SaveAssets();
        Debug.Log("NAGI Saved "+SceneFile);
        // Read back in a fresh editor process so that a re-bake cannot reuse old GPU buffers.
    }
}
