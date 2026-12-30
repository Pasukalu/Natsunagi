using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using VRC.SDK3.Components;
using VRC.Udon;
using VRC.Core;
using VRC.Editor;
using VRC.SDKBase.Editor;
using VRC.SDKBase.Network;
using VRC.SDKBase;
using VRCStation=VRC.SDK3.Components.VRCStation;
using UdonSharpEditor;
using static IslandAssets;
using Object=UnityEngine.Object;

public static class NagiCheck
{
    static List<string> report=new List<string>(),fail=new List<string>();
    static void Expect(bool pass,string msg)
    {
        if(pass)report.Add("PASS   "+msg);
        else{fail.Add(msg);Debug.LogError("NAGI FAIL "+msg);}
    }
    const int layer=1<<11;
    static string Blocked(Vector3 p,float radius=.19f)
    {
        p.y=p.y<-.6f?-1.677f:p.y>2f&&p.x< -11.5f&&p.z< -26.6f?2.24f:0;
        if(!Physics.Raycast(p+Vector3.up*.3f,Vector3.down,out var hit,.43f,layer,QueryTriggerInteraction.Ignore))
            return "unsupported floor at "+p;
        var a=p+Vector3.up*(.265f+radius);
        var b=p+Vector3.up*(1.78f-radius);
        var col=Physics.OverlapCapsule(a,b,radius,layer,QueryTriggerInteraction.Ignore);
        if(col.Length!=0)return string.Join(", ",col.Select(c=>c.name))+" at "+p;
        return null;
    }
    static void PathTest(Spot path)
    {
        string blocked=null;int samples=0;
        var pts=path.points.Select(a=>new Vector3(a[0],0,a[1])).ToArray();
        for(int i=1;i<pts.Length;i++){
            int count=Mathf.CeilToInt(Vector3.Distance(pts[i-1],pts[i])/.06f);
            for(int k=0;k<=count;k++){
                samples++;
                string msg=Blocked(Vector3.Lerp(pts[i-1],pts[i],k/(float)count));
                if(msg!=null&&blocked==null)blocked=msg;
            }
        }
        Expect(blocked==null,path.n+" • "+samples+" capsule samples "+blocked);
    }
    static T[] All<T>() where T:Component => Object.FindObjectsOfType<T>(true);
    static void CheckTracks()
    {
        // A walk down the middle alone would miss a gap beside a sleeper
        // or near one end of the grade change. Use the actual physics scene.
        void Sweep(string section,int rows,int columns,Func<int,int,Vector3> point){
            int missing=0,steep=0;
            float worst=0;
            Vector3 first=Vector3.zero;
            for(int j=0;j<rows;j++){
                float previous=0;
                for(int k=0;k<columns;k++){
                    var p=point(j,k);
                    if(!Physics.Raycast(p,Vector3.down,out var hit,1.04f,layer,QueryTriggerInteraction.Ignore)
                       ||hit.point.y<-.53f || hit.point.y>.19f || hit.normal.y<.9f){
                        if(++missing==1)first=p;
                        continue;
                    }
                    float rise=Mathf.Abs(hit.point.y-previous);
                    if(k>0){
                        worst=Mathf.Max(worst,rise);
                        if(rise>.23f)steep++;
                    }
                    previous=hit.point.y;
                }
            }
            Expect(missing==0,section+" / "+rows*columns+" ground rays, unsupported "+missing+
                   (missing==0?"":" first at "+first.ToString("F3")));
            Expect(steep==0,section+" / max adjacent step "+worst.ToString("F3")+" m");
        }
        Sweep("Rail bed and both shoulders",57,690,(j,k)=>new Vector3(7.64f+.05f*j,.38f,-9.48f-.05f*k));
        Sweep("Timber crossing and ramp",33,69,(j,k)=>new Vector3(6.74f+.05f*k,.38f,-13.96f+.05f*j));
        Sweep("Crossing return treads",71,59,(j,k)=>new Vector3(7.5f+.025f*k,.38f,-14.91f+.05f*j));
        foreach(string edge in new[]{"Rail sea wall","Buffer sea wall","Tunnel boundary","Rail bridge west"}){
            var box=GameObject.Find("12 Collision/"+edge)?.GetComponent<BoxCollider>();
            Expect(box&&box.enabled&&!box.isTrigger&&box.gameObject.layer==11&&box.bounds.min.y<-.51f&&box.bounds.max.y>2,
                "Rail edge protection / "+edge);
        }
    }
    // Probe each target from nearby standing room, using the first ray hit.
    // Invoking Interact() alone cannot catch colliders hidden behind furniture.
    static bool Reachable(Component item,float range)
    {
        var target=item.GetComponent<Collider>();
        if(!target||!target.enabled)return false;
        int mask=LayerMask.GetMask("Default","Interactive","Environment","Pickup","Water");
        var center=target.bounds.center;
        for(int side=0;side<24;side++){
            var direction=Quaternion.Euler(0,15*side,0)*Vector3.forward;
            for(float distance=.32f;distance<range;distance+=.14f){
                Vector3 p=center+direction*distance;
                if(Blocked(p,.20f)!=null)continue;
                Vector3 eye=new Vector3(p.x,p.y<-.6f?-.077f:p.y>2f&&p.x< -11.5f&&p.z< -26.6f?3.84f:1.6f,p.z);
                if(Physics.Raycast(eye,center-eye,out var hit,range,mask,QueryTriggerInteraction.Collide)
                   && hit.collider==target)return true;
            }
        }
        return false;
    }
    [MenuItem("Natsunagi/Check world")]
    public static void Run()
    {
        if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        report.Clear();fail.Clear();
        Directory.CreateDirectory("../QA");
        EditorSceneManager.OpenScene(SceneFile);
        var src=LoadPlan();
        Physics.SyncTransforms();
        var target=EditorUserBuildSettings.activeBuildTarget;
        report.Add("Natsunagi   /   Scene checks   /   "+target+"   /   "+Application.unityVersion);
        var desc=All<VRCSceneDescriptor>();
        Expect(desc.Length==1 && desc[0].spawns.Length==1 && desc[0].spawns[0],"One descriptor and one spawn");
        Expect(All<PipelineManager>().Length==1&&desc[0].GetComponent<PipelineManager>(),"Single pipeline manager");
        Expect(UpdateLayers.AreLayersSetup()&&UpdateLayers.IsCollisionLayerMatrixSetup(),"SDK layers and collision matrix");
        Expect(Blocked(src.spawn.Position,.31f)==null,"Clear entrance");
        foreach(var p in src.paths)PathTest(p);
        CheckTracks();
        var seats=All<VRCStation>();var items=All<VRCPickup>();var buttons=All<NagiSwitch>();
        var ids=((INetworkIDContainer)desc[0]).NetworkIDCollection;
        Expect(ids.Select(pair=>pair.ID).Distinct().Count()==ids.Count && items.Where(p=>p.GetComponent<VRCObjectSync>()).All(p=>ids.Any(pair=>pair.gameObject==p.gameObject)),"Unique network IDs including all synced pickups");
        File.WriteAllLines("../QA/Network-"+target+".txt",ids.OrderBy(i=>i.ID).Select(i=>i.ID+" "+i.gameObject.name));
        Expect(seats.Length==src.seats.Length && seats.Length>=18&&seats.All(s=>s.stationEnterPlayerLocation&&s.stationExitPlayerLocation&&s.seated&&s.GetComponent<UdonBehaviour>()&&s.GetComponent<Collider>().isTrigger),seats.Length+" SDK seats and interaction triggers");
        var rings=seats.Where(s=>s.transform.position.y<-.5f).ToArray();
        Expect(rings.Length==4&&seats.Length==33&&src.lagoons.Length==2,"Four ring seats in the two sheltered swimming areas");
        foreach(var bay in src.lagoons){
            int tested=0;string reason=null;
            for(int part=0;part<bay.points.Length-1;part++){
                Vector3 a=Spot.To3(bay.points[part]),b=Spot.To3(bay.points[part+1]);
                int count=Mathf.CeilToInt(Vector3.Distance(a,b)/.055f);
                for(int k=0;k<=count;k++){
                    var q=Vector3.Lerp(a,b,k/(float)count);tested++;
                    if(part==0){
                        var local=Quaternion.Inverse(bay.Rotation)*(q-bay.Position);
                        q.y=-1.677f*Mathf.Clamp01(local.z/4.26f);
                    }
                    bool support=Physics.Raycast(q+Vector3.up*.25f,Vector3.down,out var under,.39f,layer,QueryTriggerInteraction.Ignore);
                    bool free=Physics.CheckCapsule(q+Vector3.up*.465f,q+Vector3.up*1.61f,.174f,layer,QueryTriggerInteraction.Ignore)==false;
                    if((!support||!free||Mathf.Abs(q.y-under.point.y)>.114f)&&reason==null)reason=" blocked or unsupported at "+q;
                }
            }
            Expect(reason==null,bay.n+" tide pool • "+tested+" sloped-route samples"+reason);
        }
        foreach(var s in seats){
            var note=Blocked(s.stationExitPlayerLocation.position,.17f);
            Expect(note==null,"Exit "+s.name+" "+note);
            Expect(Reachable(s,s.GetComponent<UdonBehaviour>().proximity),"Standing interaction ray to "+s.name);
        }
        var kitten=All<NagiMugi>().Single();
        var motor=All<NagiFan>().Single();
        var seaSwitch=All<NagiSwitch>().Single(k=>k.mode==1);
        Expect(kitten.purr&&kitten.purr.clip.name=="Purr"&&kitten.purr.transform.IsChildOf(kitten.transform)&&
             !kitten.purr.transform.IsChildOf(seaSwitch.target.transform)&&!kitten.purr.loop&&kitten.purr.volume>.7f&&
             kitten.purr.minDistance>=1.25f&&Reachable(kitten,1.81f),"Pet Mugi has a reachable sound independent of shore ambience");
        Expect(motor.wind&&motor.wind.clip.name=="Fan"&&motor.wind.loop&&!motor.wind.playOnAwake&&
             motor.wind.transform.IsChildOf(motor.motor)&&!motor.wind.transform.IsChildOf(seaSwitch.target.transform)&&
             motor.wind.minDistance>=1.25f&&motor.click,"Desk fan has its own motor loop and switch click");
        var guide=All<NagiWalkbook>().Single();
        var synced=items.Where(p=>p.GetComponent<VRCObjectSync>()).ToArray();
        Expect(guide.paper&&guide.pickup&&guide.pickup.ExactGrip&&guide.pickup.AutoHold==VRC_Pickup.AutoHoldMode.Yes&&
            !guide.GetComponent<VRCObjectSync>()&&guide.presses.Length==4&&guide.presses.All(p=>p.guide==guide && p.handle &&
            !p.receipt.activeSelf && p.impact && p.impact.clip),"Local auto-hold guide, four linked presses and impact samples");
        foreach(var press in guide.presses)
            Expect(Reachable(press,2.15f),press.name+" standing ray");
        var drinks=All<NagiDrink>();
        var cans=drinks.Where(d=>d.kind==3).ToArray();
        Expect(items.Length==26 && synced.Length==24 && drinks.Length==24 &&
            synced.All(p=>p.AutoHold==VRC_Pickup.AutoHoldMode.Yes&&p.GetComponent<Rigidbody>().isKinematic&&
            !p.GetComponent<Rigidbody>().useGravity&&p.GetComponent<Collider>()&&p.GetComponent<NagiDrink>()),
            "Twenty-four synced props with auto-hold and anchored initial poses");
        Expect(cans.Length==4 && cans.All(d=>!d.pickup.pickupable&&!d.canHit.enabled&&d.portions==-2&&
            d.ring&&d.opening&&!d.shell.gameObject.activeSelf&&d.scaleMarks.Length==4),"Four cans initially inside the machine");
        Expect(drinks.Count(d=>d.kind>=1&&d.kind<=3&&d.sip&&d.refill&&d.pop&&d.roll&&d.feedback)==10,"Ten refillable drinks with sip, pour and tab sounds");
        var dessert=drinks.Single(d=>d.name=="Hold Strawberry parfait");
        foreach(var origin in new[]{new Vector3(-15.703f,.223f,-15.163f),new Vector3(-9.16f,.011f,-11.539f),new Vector3(-9.584f,.011f,-14.416f),new Vector3(-12.739f,.011f,-18.519f)}){
            float scale=origin.y>.1f?1.064f:.911f;
            bool solid=true;
            foreach(float level in new[]{.17f,.53f,.71f,.81f,1.05f})
                foreach(var dir in new[]{Vector3.left,Vector3.forward,Vector3.right,Vector3.back}){
                    var start=origin+Vector3.up*level*scale+dir*.56f;
                    solid&=Physics.RaycastAll(start,-dir,.56f,1<<11,QueryTriggerInteraction.Ignore).Any(hit=>hit.collider.name.ToLower().Contains("lantern"));
                }
            Expect(solid,"Five solid stone lantern sections, four directions at "+origin);
        }
        var shaver=All<NagiKori>().Single();
        Expect(dessert.scaleMarks.Length==4&&dessert.scaleMarks.All(t=>t.activeInHierarchy&&t.transform.IsChildOf(dessert.transform))&&
            dessert.sip&&dessert.refill&&dessert.pickup.pickupable&&dessert.portions==4&&drinks.Count(d=>d.returnDelay>0)==7&&
            new[]{"Hold Shirokuma","Hold Strawberry parfait","Hold Island mikan"}.All(label=>drinks.Single(d=>d.name==label).returnDelay==0f),
            "Seven returnable props and three shareable desserts and fruits");
        Expect(shaver.serving&&shaver.serving.kind==5&&shaver.serving.nectar&&shaver.spindle&&shaver.block&&
            !shaver.bowl.pickupable&&!shaver.serving.canHit.enabled&&shaver.serving.emptyDish.enabled&&shaver.serving.portions==-3&&shaver.snow&&shaver.wheel&&shaver.sauces.Length==3&&shaver.sauces.Count(g=>g.activeSelf)==1&&
            shaver.streams.Length==3&&shaver.streams.Distinct().Count()==3&&shaver.streams.All(t=>!t.gameObject.activeSelf)&&shaver.grinding.clip&&Reachable(shaver,2.36f),"Kakigori, wheel reachable and bowl present");
        foreach(var item in items){
            bool served=item==shaver.bowl||(item.GetComponent<NagiDrink>()&&item.GetComponent<NagiDrink>().kind==3);
            if(item==shaver.bowl)shaver.serving.emptyDish.enabled=false;
            if(served){item.GetComponent<Collider>().enabled=true;Physics.SyncTransforms();}
            Expect(Reachable(item,item.proximity),"Standing interaction ray to "+item.name);
            if(item.GetComponent<NagiRemote>())continue;
            if(item.name=="Hold Goldfish fan"){
                Expect(item.ExactGrip&&item.GetComponent<NagiDrink>().gesture==2&&
                    Vector3.Distance(item.transform.position,new Vector3(-4.93f,1.60f,-5.645f))<.062f,"Fan hangs on peg with a separate handle");
                continue;
            }
            var b=item.GetComponent<BoxCollider>().bounds;
            bool support=Physics.Raycast(b.center+Vector3.up*.21f,Vector3.down,out var hit,.62f,layer,QueryTriggerInteraction.Ignore);
            float gap=b.min.y-hit.point.y;
            Expect(support&&gap>-.001f&&gap<.031f,item.name+" on "+(hit.collider?hit.collider.name:"nothing")+" / gap "+gap.ToString("0.000")+" m");
            if(served)item.GetComponent<Collider>().enabled=false;
            if(item==shaver.bowl){shaver.serving.emptyDish.enabled=true;Physics.SyncTransforms();}
        }
        var details=All<NagiComfort>();
        Expect(details.Length==7&&details.Count(d=>!d.partner)==4,"Two curtain pairs, bed dimmer pair and fish feeder");
        foreach(var d in details)Expect(Reachable(d,d.mode==1?3.18f:d.mode==2?2.85f:2.5f)&&(d.partner||d.sound&&d.surfaces.Length>0),"Interaction and bindings for "+d.name);
        Expect(drinks.Count(p=>p.gesture==1&&p.fabric&&p.body&&p.feedback)==2,"Two squeezable, throwable pillows");
        var surfaces=All<VRCMirrorReflection>().Where(m=>m.name.EndsWith(" portrait")).ToArray();
        Expect(surfaces.Length==3 && surfaces.All(m=>!m.gameObject.activeSelf && m.m_ReflectLayers.value==((1<<9)|(1<<18))
             && new SerializedObject(m).FindProperty("cameraClearFlags").intValue==2
             && new SerializedObject(m).FindProperty("mirrorResolution").intValue==1024
             && m.GetComponent<MeshRenderer>().sharedMaterial.shader.name.StartsWith("Natsunagi/Water Portrait")
             && m.GetComponent<MeshRenderer>().sharedMaterial.renderQueue==(m.name=="Tide portrait"?2458:m.name=="Rain portrait"?2466:2989)
             && new SerializedObject(m).FindProperty("customShader").objectReferenceValue==m.GetComponent<MeshRenderer>().sharedMaterial.shader),
            "Sea, puddle and koi reflections use separate water levels and transparent, avatar-only captures");
        Expect(RenderSettings.sun && RenderSettings.sun.shadows==LightShadows.Soft && RenderSettings.sun.shadowStrength>.7f,"Main sun casts realtime avatar shadows");
        var mirrors=All<VRCMirrorReflection>().Except(surfaces).ToArray();
        Expect(mirrors.Length==2&&mirrors.All(m=>!m.gameObject.activeSelf&&
            new SerializedObject(m).FindProperty("mirrorResolution").intValue==0&&
            new SerializedObject(m).FindProperty("maximumAntialiasing").intValue==8),"Two HD mirrors off on entry, Auto resolution and maximum 8x MSAA");
        var remote=All<NagiRemote>().Single();
        Expect(buttons.Length==7&&buttons.All(b=>b.remote==remote&&b.transform.IsChildOf(remote.transform))&&
            remote.roomMirror!=remote.lobbyMirror && !remote.GetComponent<VRCObjectSync>()&&remote.pickup&&
            remote.body.isKinematic&&!remote.body.useGravity&&remote.lobbyLabel.activeSelf&&!remote.roomLabel.activeSelf,
            "One personal portable panel, location-specific labels and all seven keys attached");
        foreach(var d in All<NagiDock>())Expect(d.remote==remote&&Reachable(d,2.72f),d.name+" recall reachable");
        var choices=All<NagiChoice>();
        Expect(choices.Count(c=>c.can)==27&&choices.Count(c=>c.fan)==5&&cans.All(c=>choices.Count(b=>b.can==c)>0),"All drink choices and four fan keys plus cage connected");
        foreach(var c in choices)Expect(Reachable(c,2.25f),c.name+" reachable");
        var finder=All<NagiViewer>().Single();
        Expect(finder.lens&&finder.lens.targetTexture&&!finder.lens.enabled&&!finder.screen.activeSelf&&
             Reachable(finder,2.14f),"Live optical finder reachable, idle on entry");
        var wiper=All<NagiWiper>().Single();
        Expect(wiper.leftBlade&&wiper.rightBlade&&wiper.motor.clip&&Reachable(wiper,2.01f),"Cab rain wiper reachable");
        foreach(var s in buttons){
            var b=UdonSharpEditorUtility.GetBackingUdonBehaviour(s);
            var ray=s.transform.forward;
            bool found=Physics.Raycast(s.transform.position-ray*.77f,ray,out var hit,1f,(1<<8)|layer,QueryTriggerInteraction.Collide);
            Expect(b&&b.programSource&&found&&hit.collider.gameObject==s.gameObject,s.name+" ray and program");
            Expect(b&&Reachable(s,b.proximity),"Standing interaction ray to "+s.name);
        }
        var teas=All<NagiTea>();
        Expect(teas.Length==4 && teas.All(t=>t.surface && t.surface.shader.name=="Natsunagi/Tea"
            && t.GetComponentInParent<VRCPickup>() && t.GetComponent<MeshFilter>().sharedMesh.vertexCount>600)
            && teas.Select(t=>t.surface).Distinct().Count()==4,"Four independent radial surfaces below held cups");
        var turns=All<NagiJournal>();
        Expect(turns.Length==2&&turns.Count(t=>t.book)==1&&turns.All(t=>t.rustle&&t.paper),"Book controls with page material and paper rustle");
        foreach(var t in turns){
            Expect(Reachable(t,2.35f),t.name+" standing ray");
            Vector3 head=new Vector3(-2.63f,1.215f,-.939f);
            bool ok=Physics.Raycast(head,t.transform.position-head,out var hit,1.5f,LayerMask.GetMask("Default","Interactive","Environment","Pickup"),QueryTriggerInteraction.Collide);
            Expect(ok&&hit.collider.gameObject==t.gameObject,t.name+" seated reading ray");
        }
        var bell=All<NagiFurin>().Single(b=>b.name=="Wish bell");
        Expect(src.touchBells.Length==5,"Five glass chimes added at the windows and veranda");
        foreach(var other in All<NagiFurin>().Where(b=>b!=bell))
            Expect(other.strike&&other.slips==bell.slips&&Reachable(other,2.57f),"Reach and strike "+other.name);
        var letter=drinks.Single(d=>d.name=="Hold Summer letter");
        Expect(letter.slot&&letter.feedback&&letter.postmark&&letter.pickup.UseText.Length>0,"Summer letter and slot on red mailbox");
        Expect(bell.slips && bell.slips.HasProperty("_Gust") && bell.strike && bell.strike.clip &&
            !bell.strike.loop && bell.strike.spatialBlend==1f && Reachable(bell,2.2f),"Wind bell ray, slip pivots and spatial impact");
        var pet=All<NagiMugi>().Single();
        Expect(pet.coat && pet.purr && pet.purr.clip && pet.purr.spatialBlend==1f && Reachable(pet,1.81f),"Mugi resting at the counter; pet ray and spatial purr");
        var clock=All<NagiClock>().Single();
        Expect(clock.hour&&clock.minute&&clock.second,"All three hands are bound to the local station clock");
        var hands=new[]{clock.hour,clock.minute,clock.second,clock.portHour,clock.portMinute,clock.portSecond};
        Expect(hands.All(t=>t && t.GetComponentInChildren<MeshFilter>() &&
            src.hands.Any(s=>s.n==t.name && Vector3.Distance(s.Position,t.position)<.0005f)) &&
            hands.Distinct().Count()==6,"Two working three-hand clocks, six unique pivots at the station and the fishing co-op");
        Expect(Map("Type").width==4096&&Map("Bindery").width==4096,"Full-resolution 4096px type and binding atlases");
        Expect(src.printChecks.Length>200&&src.printChecks.All(p=>p.physical.Min()>0&&p.pixels.Min()>0&&
            Mathf.Abs(p.physical[0]*p.pixels[1]/(p.physical[1]*p.pixels[0])-1)<.0001f),
            src.printChecks.Length+" sign and label surfaces preserve the source print aspect");
        var fireworks=All<NagiHanabi>().Single();
        Expect(fireworks.timekeeper.mode==0&&fireworks.sky.shader.name=="Natsunagi/Hanabi"&&
            fireworks.sea.HasProperty("_Hanabi")&&fireworks.bursts.Length==75&&fireworks.colours.Length==fireworks.bursts.Length&&
            Mathf.Abs(fireworks.duration-120f)<.001f&&
            fireworks.bursts.Select((shell,i)=>i==0||shell.w>fireworks.bursts[i-1].w).All(ok=>ok)&&
            fireworks.bursts.Skip(4).Select((shell,i)=>shell.w-fireworks.bursts[i].w>4.86f).All(ok=>ok)&&
            fireworks.duration>=fireworks.bursts.Last().w+3.5f&&fireworks.report.clip&&
            Mathf.Abs(fireworks.report.clip.length-fireworks.duration)<.05f,"75 fireworks, four reusable particle lanes, reflections and local audio cover 120 seconds");
        Expect(fireworks.report.gameObject.activeInHierarchy&&fireworks.report.transform.parent.name=="34 Summer night"&&
            !fireworks.report.mute&&fireworks.report.spatialBlend==0&&fireworks.report.volume>.7f&&fireworks.report.priority<=64,
            "Festival audio independent from the ambient and music switches");
        Expect(!fireworks.sparks.activeSelf&&!fireworks.jewel.activeSelf&&fireworks.sea.GetFloat("_Hanabi")<0&&
            !fireworks.report.playOnAwake&&Reachable(fireworks,2.7f),"Festival switch reachable, all effects off by default");
        var sand=All<NagiShore>().Single();
        var song=buttons.Single(o=>o.mode==6);
        Expect(song.state&&song.song&&song.song.clip&&song.song.loop&&song.song.playOnAwake&&
            song.song.clip.length>105f&&song.song.spatialBlend==0f&&song.lamps.Length==1&&song.lamps[0].activeSelf,
            "Personal music switch, 2D looping score, active LED and independent gain");
        Expect(sand.footfalls.Length==6&&sand.footfalls.All(c=>c&&c.length>.5f)&&sand.footfalls.Distinct().Count()==6,"Six independent water footfalls bound to the local controller");
        Expect(sand&&sand.sea&&sand.splash&&sand.splash.clip&&sand.splash.spatialBlend==0f,"Wading controller, sea material and local water audio");
        var all=All<Transform>().Select(t=>t.gameObject).ToArray();
        Expect(all.All(o=>GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(o)==0),"No missing scripts / "+all.Length+" game objects");
        var renderers=All<MeshRenderer>();
        var vinylMeshes=renderers.Where(r=>r.name=="FloatVinyl").ToArray();
        Expect(vinylMeshes.Length>=1&&vinylMeshes.All(r=>!r.receiveShadows&&r.shadowCastingMode==UnityEngine.Rendering.ShadowCastingMode.Off
            &&r.sharedMaterial.shader.name=="Natsunagi/FloatVinyl"&&r.sharedMaterial.passCount==1),"All four floats have single-pass shadow-free vinyl");
        Expect(sand.floatEntries.Length==4 && sand.floatEntries.Distinct().Count()==4 &&
            sand.floatEntries.All(t=>t && Vector3.Distance(t.localPosition,new Vector3(0,-.399f,.342f))<.0001f
            && t.parent.GetComponent<VRCStation>().stationEnterPlayerLocation==t),"Four separate low entry points under front arc");
        Expect(shaver.GetComponents<BoxCollider>().Count(x=>x.enabled&&x.isTrigger)==4,"Empty tray, handwheel, press and screw operate the shaver");
        var mats=renderers.SelectMany(r=>r.sharedMaterials).Concat(new[]{RenderSettings.skybox}).Distinct().ToArray();
        Expect(mats.All(m=>m&&m.shader&&m.shader.isSupported&&!ShaderUtil.ShaderHasError(m.shader)),mats.Length+" valid materials on editor GPU");
        var filters=All<MeshFilter>();
        Expect(filters.All(f=>f.sharedMesh&&f.sharedMesh.vertexCount>0),"All meshes assigned");
        long triangles=filters.Sum(f=>(long)f.sharedMesh.GetIndexCount(0)/3);
        report.Add("All geometry, including inactive mirror and LEDs: "+triangles+" triangles. Active mesh renderers: "+renderers.Count(r=>r.gameObject.activeInHierarchy));
        var lod=All<LODGroup>();
        int storage=filters.Where(f=>f.name=="Distant").Sum(f=>(int)f.sharedMesh.GetIndexCount(0)/3);
        Expect(lod.Length==0&&storage==0&&!filters.Any(f=>f.name=="Distant"),
            "Original meshes at all distances, no simplified renderers or LOD groups");
        var flowers=filters.Where(f=>f.name=="Foliage").ToArray();
        long flowerTriangles=flowers.Sum(f=>(long)f.sharedMesh.GetIndexCount(0)/3);
        Expect(flowerTriangles>=400000&&flowers.All(f=>f.GetComponent<MeshRenderer>().enabled),
            flowers.Length+" full-detail foliage meshes, "+flowerTriangles+" foliage triangles");
        report.Add("Full detail, including inactive surfaces: "+(triangles-storage)+" triangles. Alternate distant meshes: "+storage+".");
        report.Add("Lights: "+All<Light>().Length+", real-time shadow casters: "+renderers.Count(r=>r.shadowCastingMode!=UnityEngine.Rendering.ShadowCastingMode.Off));
        // The three legacy cutout atlases remain in Art for old projects only.
        var sceneTextures=mats.SelectMany(m=>m.GetTexturePropertyNames().Select(p=>m.GetTexture(p)))
                              .OfType<Texture2D>().Where(t=>t).ToArray();
        Expect(mats.Any(m=>m.name=="Foliage") && !mats.Any(m=>m.IsKeywordEnabled("_BOTANY")),
               "Modeled foliage present without cutout plant shaders");
        foreach(string retired in new[]{"Ajisai","Asagao","Hotaru"})
            Expect(!sceneTextures.Any(t=>t.name==retired),"No scene material uses retired atlas "+retired);
        foreach(string tex in new[]{"Baked","Stratos","Selenite","Type","Cedar","Shiomi","Seaside","Aozora","Bindery","Logbook","Hinoki","Ume","Minato","Rain","Walk","Moonrise","Ishi","Quay","SeaGlass"}){
            var a=Map(tex);
            report.Add(tex+": "+a.width+" x "+a.height+" "+a.format);
        }
        var hillside=AssetDatabase.LoadAssetAtPath<Texture2D>(IslandAssets.Gen+"Hillside.asset");
        Expect(hillside&&hillside.width==512&&hillside.format==TextureFormat.BC7,"Seamless hill crowns BC7");
        report.Add(hillside.name+": "+hillside.width+" x "+hillside.height+" "+hillside.format);
        report.AddRange(fail.Select(f=>"FAIL   "+f));
        report.Add("Checks failed: "+fail.Count);
        File.WriteAllLines("../QA/Scene-"+target+".txt",report);
        if(fail.Count>0)throw new Exception("NAGI Check failed ("+fail.Count+")");
        Debug.Log("NAGI Scene checks passed / "+triangles+" triangles");
    }
}

