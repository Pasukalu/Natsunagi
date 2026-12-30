#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using VRC.SDK3.ClientSim;
using VRC.SDK3.Components;
using VRC.Udon;

public static class NagiLookout { public static void Run()=>NagiStroll.Begin("Lookout"); }
public static class NagiTracks { public static void Run()=>NagiStroll.Begin("Tracks"); }
public static class NagiCraftProof { public static void Run()=>NagiStroll.Begin("CraftProof"); }
public static class NagiFloatFit { public static void Run()=>NagiStroll.Begin("FloatFit"); }
public static class NagiWade { public static void Run()=>NagiStroll.Begin("Wade"); }
public static class NagiSouthWade { public static void Run()=>NagiStroll.Begin("SouthWade"); }
public static class NagiHands { public static void Run()=>NagiStroll.Begin("Full"); }
public static class NagiCounter { public static void Run()=>NagiStroll.Begin("Counter"); }
public static class NagiMachine { public static void Run()=>NagiStroll.Begin("Machine"); }
public static class NagiPierTest { public static void Run()=>NagiStroll.Begin("PierTest"); }
public static class NagiRemoteTest { public static void Run()=>NagiStroll.Begin("Remote"); }

public static partial class NagiStroll
{
    static Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
    static GameObject Find(string n)=>GameObject.Find(n);
    static Vector3 Hit(string n)=>Find(n).GetComponent<Collider>().bounds.center;
    static IEnumerable<int> UseHeld(int button=1,int wait=26){
        Button(button);for(int f=0;f<6;f++)yield return 0;
        Button(0);for(int f=0;f<wait;f++)yield return 0;
    }
    static IEnumerable<int> Hang(VRCPickup p){
        foreach(var f in UseHeld(2,5))yield return f;
        var a=p.transform.position;var q=p.transform.rotation;
        for(int f=0;f<51;f++)yield return 0;
        float gap=Vector3.Distance(a,p.transform.position);
        Require(!p.IsHeld && gap<.002f&&Quaternion.Angle(q,p.transform.rotation)<.1f&&p.GetComponent<Rigidbody>().isKinematic&&
                !p.GetComponent<Rigidbody>().useGravity,"Right click suspends "+p.name+" at "+a.ToString("F3")+" drift "+gap.ToString("F5")+" m");
    }
    static IEnumerable<int> To(float x,float z){
        var here=player.GetPosition();
        var destination=V(x,0,z);
        float best=float.MaxValue;
        int stall=0;
        for(int j=0;j<700;j++){
            var p=player.GetPosition();p.y=0;
            float d=Vector3.Distance(p,destination);
            if(d<.111f)break;
            if(d<best-.015f){best=d;stall=0;}
            if(++stall>62)throw new InvalidOperationException("Path blocked on way to "+destination+", at "+p+" from "+here);
            Aim(destination+Vector3.up*1.69f);
            Move(true);yield return 0;
        }
        Move(false);for(int f=0;f<7;f++)yield return 0;
        var end=player.GetPosition();end.y=0;
        if(Vector3.Distance(end,destination)>.26f)throw new Exception("Missed "+destination);
    }
    static void Detail(string title,Vector3 a,Vector3 focus,float angle){
        NagiWalkProbe.Shot(title,a,Quaternion.LookRotation(focus-a),angle,"SeaGlass/Play");
    }
    static int Read(GameObject g,string key)=>(int)g.GetComponent<UdonBehaviour>().GetProgramVariable(key);
    // ClientSim snaps the player to the station on click and to its exit on W.
    // Accept only the expected single snap, never add it to walking distance.
    static ClientSimStationHelper expectedRing;
    static bool enteringRing;
    static int ringDeadline;
    static Vector3 ringOrigin;
    static void ExpectRingAnchor(ClientSimStationHelper ring,bool entering){
        expectedRing=ring;
        enteringRing=entering;
        ringOrigin=player.GetPosition();
        ringDeadline=Time.frameCount+18;
    }
    static bool IsRingAnchorChange(Vector3 from,Vector3 to){
        var ring=expectedRing;
        if(!ring||(!TestGroup.Contains("Wade")&&TestGroup!="Lookout")||Time.frameCount>ringDeadline||
            Vector3.Distance(from,ringOrigin)>.035f)return false;
        var anchor=ring.EnterLocation().position;
        if(enteringRing){
            if(ring.GetCurrentSittingPlayer()!=player||Vector3.Distance(from,anchor)>1.5f||
                Vector3.Distance(to,anchor)>.025f)return false;
        }else{
            if(ring.IsOccupied()||Vector3.Distance(from,anchor)>.025f||
                Vector3.Distance(to,ring.ExitLocation().position)>.21f)return false;
        }
        expectedRing=null;
        return true;
    }
    static bool OnSand(Spot bay){
        var feet=player.GetPosition();
        return player.IsPlayerGrounded()&&Mathf.Abs(feet.y-bay.points[2][1])<.075f&&
            Physics.Raycast(feet+Vector3.up*.15f,Vector3.down,out var hit,.25f,1<<11,QueryTriggerInteraction.Ignore)&&
            hit.collider.name==bay.n+" sea floor";
    }
    static bool FreshRipple(Vector4 step){
        // The shader keeps old positions and amplitudes when both ripples fade.
        // Only an active wave at the feet proves that this cove responded.
        var p=player.GetPosition();
        return step.w>0f&&step.z>=0f&&step.z<1f&&
            Vector2.Distance(new Vector2(step.x,step.y),new Vector2(p.x,p.z))<1.15f;
    }
    static void RingView(string title,float field){
        var eye=player.GetTrackingData(VRC.SDKBase.VRCPlayerApi.TrackingDataType.Head);
        NagiWalkProbe.Shot(title,eye.position,eye.rotation,field,"OnFoot");
    }
    static IEnumerable<int> TryRings(Spot bay){
        var rings=UnityEngine.Object.FindObjectsOfType<VRCStation>().Where(s=>{
            var p=Quaternion.Inverse(bay.Rotation)*(s.transform.position-bay.Position);
            return p.y<-.5f&&p.x>bay.d[0]&&p.x<bay.d[1]&&p.z>bay.d[2]&&p.z<bay.d[3];
        }).OrderBy(s=>s.name).ToArray();
        Require(rings.Length==2,bay.n+" has two ring seats inside the buoy line");
        var middle=(rings[0].transform.position+rings[1].transform.position)*.5f;
        var view=middle-(rings[0].transform.forward+rings[1].transform.forward).normalized*1.57f;
        foreach(var f in To(view.x,view.z))yield return f;
        for(int f=0;f<9;f++){Aim(middle+Vector3.up*.345f);yield return 0;}
        RingView(bay.n+"Rings",72f);
        for(int i=0;i<rings.Length;i++){
            var seat=rings[i];
            var helper=seat.GetComponent<ClientSimStationHelper>();
            var approach=seat.transform.position-seat.transform.forward*.98f;
            foreach(var f in To(approach.x,approach.z))yield return f;
            var title=bay.n+" "+seat.name;
            Require(OnSand(bay)&&helper&&!helper.IsOccupied(),title+" approachable on foot");
            ExpectRingAnchor(helper,true);
            foreach(var f in PointClick(Hit(seat.name)))yield return f;
            Require(!expectedRing&&helper.GetCurrentSittingPlayer()==player&&
                Vector3.Distance(player.GetPosition(),seat.stationEnterPlayerLocation.position)<.025f,
                title+" left click seats the local player at "+player.GetPosition().ToString("F3"));
            // One view across the neighbouring float, one looking out to sea.
            var look=i==0?rings[1].transform.position+seat.transform.forward*.78f+Vector3.up*.403f:
                seat.transform.position+seat.transform.forward*5.5f+Vector3.up*.94f;
            int quiet=Read(Find("31 Tide pools"),"steps");
            for(int f=0;f<21;f++){Aim(look);yield return 0;}
            Require(Read(Find("31 Tide pools"),"steps")==quiet,title+" seating does not generate walking sounds");
            RingView(bay.n+"Seated"+(i+1),i==0?74f:61f);
            ExpectRingAnchor(helper,false);
            Move(true);yield return 0;
            Move(false);
            for(int f=0;f<19;f++)yield return 0;
            Require(!expectedRing&&!helper.IsOccupied()&&OnSand(bay)&&
                Vector3.Distance(player.GetPosition(),seat.stationExitPlayerLocation.position)<.28f,
                title+" W exits onto sand at "+player.GetPosition().ToString("F3"));
        }
    }
    static IEnumerable<int> Wade(Spot route){
        var a=route.points;
        var shore=Find("31 Tide pools");
        int initial=Read(shore,"steps");
        foreach(var f in To(a[0][0],a[0][2]))yield return f;
        Vector3 shallow=Spot.To3(a[1]);
        for(int i=0;i<12;i++){Aim(shallow+Vector3.up*.37f);yield return 0;}
        Snapshot(route.n+"Steps");
        Require(player.GetPosition().y>-.18f,route.n+" approach above water");
        var sea=Find("10 Horizon/Sea").GetComponent<MeshRenderer>().sharedMaterial;
        foreach(var f in To(a[1][0],a[1][2]))yield return f;
        Require(player.IsPlayerGrounded()&&Mathf.Abs(player.GetPosition().y+1.677f)<.1f,route.n+" stairway reaches sea floor, player grounded at "+player.GetPosition().ToString("F3"));
        Require(FreshRipple(sea.GetVector("_StepA"))||FreshRipple(sea.GetVector("_StepB")),
            route.n+" walking starts water rings within 1.15 m, less than one second old");
        foreach(var f in To(a[2][0],a[2][2]))yield return f;
        for(int i=0;i<9;i++){Aim(Spot.To3(a[3])+Vector3.up*.27f);yield return 0;}
        Snapshot(route.n+"Tide");
        Require(Read(shore,"fishResponse")==1,route.n+" school parts around moving feet");

        int steps=Read(shore,"steps"),take=Read(shore,"lastTake");
        Require(steps>initial&&take>=0&&take<6,route.n+" walking chose water take "+(take+1)+" in "+(steps-initial)+" steps");
        // captureFramerate advances movement faster than real time. The
        // audio device runs on its own DSP clock, not simulated game time.
        var source=Find("16 Shore sounds/Wade").GetComponent<AudioSource>();
        double stop=AudioSettings.dspTime+1.39,deadline=Time.realtimeSinceStartupAsDouble+2.4;
        bool audible=source.isPlaying;
        while(AudioSettings.dspTime<stop&&Time.realtimeSinceStartupAsDouble<deadline){
            audible|=source.isPlaying;yield return 0;
        }
        for(int k=0;k<103&&Read(shore,"fishResponse")!=2;k++)yield return 0;
        Require(Read(shore,"fishResponse")==2,route.n+" school approaches a still visitor");
        Snapshot(route.n+"Curious");
        Require(steps==Read(shore,"steps"),route.n+" no extra steps while stationary, total "+Read(shore,"steps"));
        Require(audible&&!source.isPlaying,route.n+" last splash actually plays and comes to rest on the audio clock");
        Require(player.IsPlayerGrounded()&&Mathf.Abs(player.GetPosition().y+1.677f)<.1f,route.n+" standing on the sand, depth "+(-1.177f-player.GetPosition().y).ToString("F3")+" m");
        foreach(var f in To(a[3][0],a[3][2]))yield return f;
        Require(player.IsPlayerGrounded()&&player.GetPosition().y< -1.57f,route.n+" reached far marker");
        Require(Read(shore,"fishResponse")==1,route.n+" renewed movement scatters fish");
        for(int i=0;i<12;i++){Aim(route.Position+Vector3.up*.84f);yield return 0;}
        Snapshot(route.n+"Return");
        foreach(var f in To(a[2][0],a[2][2]))yield return f;
        foreach(var f in TryRings(route))yield return f;
        foreach(var f in To(a[2][0],a[2][2]))yield return f;
        foreach(var f in To(a[1][0],a[1][2]))yield return f;
        foreach(var f in To(a[0][0],a[0][2]))yield return f;
        Require(player.GetPosition().y>-.1f&&player.IsPlayerGrounded(),route.n+" climbed back without jumping or teleporting");
    }
    static IEnumerable<int> FloatFit(){
        var seats=UnityEngine.Object.FindObjectsOfType<VRCStation>().Where(s=>s.transform.position.y<-.5f).OrderBy(s=>s.name).ToArray();
        Require(seats.Length==4,"Four tidal seats found");
        var home=seats.Select(s=>s.transform.position).ToArray();
        var exits=seats.Select(s=>s.stationExitPlayerLocation.position).ToArray();
        float previousHeight=player.GetAvatarEyeHeightAsMeters();
        foreach(float h in new[]{.75f,1f,1.25f,1.5f,1.72f,1.9f,2.1f,previousHeight}){
            player.SetAvatarEyeHeightByMeters(h);
            for(int i=0;i<14;i++)yield return 0;
            float actual=player.GetAvatarEyeHeightAsMeters();
            Require(Mathf.Abs(h-actual)<.005f,"ClientSim eye height "+actual);
            for(int j=0;j<seats.Length;j++){
                var seat=seats[j];
                var enter=seat.stationEnterPlayerLocation;
                var p=enter.localPosition;
                bool fixedEnds=(seat.transform.position-home[j]).sqrMagnitude<.000001f &&
                    (seat.stationExitPlayerLocation.position-exits[j]).sqrMagnitude<.000001f;
                Require(fixedEnds&&Mathf.Abs(p.y+Mathf.Clamp(h*.266f,.115f,.585f))<.001f
                        &&Mathf.Abs(p.z-.342f)<.001f&&Mathf.Abs(p.x)<.001f,
                    seat.name+" unchanged hit and exit, fitted root "+p.ToString("F3"));
            }
        }
    }
    // Trigger the same Udon entry point and verify that only its linked
    // renderer hierarchy moves. Walking and reach are covered separately.
    static IEnumerable<int> CraftProof(){
        var wheel=Find("Kori wheel").transform;
        var ready=wheel.localToWorldMatrix;
        foreach(var spot in plan.craft){
            var target=Find(spot.n);
            var u=target.GetComponent<UdonBehaviour>();
            var part=(Transform)u.GetProgramVariable("part");
            var cue=(AudioSource)u.GetProgramVariable("cue");
            var other=plan.craft.Where(s=>s.n!=spot.n).Select(s=>Find("Craft "+s.n).transform).ToArray();
            var rest=other.Select(r=>r.localToWorldMatrix).ToArray();
            Require(part&&part.IsChildOf(target.transform)&&part.GetComponentsInChildren<MeshRenderer>(true).Length>0&&cue,
                spot.n+" bound to its own visible model and audio");
            var pos=part.position;var rot=part.rotation;var size=part.localScale;
            int mode=spot.index;
            var boat=mode==2?(Transform)u.GetProgramVariable("boat"):null;
            var boatStart=boat?boat.rotation:Quaternion.identity;
            for(int pass=0;pass<(mode==1?3:2);pass++){
                u.Interact();
                bool heard=false;
                float distance=0,angle=0,fold=0;
                for(int frame=0;frame<(mode==1?71:38);frame++){
                    yield return 0;
                    heard|=cue.isPlaying;
                    distance=Mathf.Max(distance,Vector3.Distance(part.position,pos));
                    angle=Mathf.Max(angle,Quaternion.Angle(part.rotation,rot));
                    fold=Mathf.Max(fold,size.y-part.localScale.y);
                }
                bool reset=pass%2==1;
                bool visible=false;
                if(mode==0){
                    var door=part.Find("Door panel");
                    visible=door&&door.GetComponent<BoxCollider>().enabled&&
                        Mathf.Abs(Vector3.Distance(part.position,pos)-(reset?0:1.26f))<.002f;
                }else if(mode==1){
                    var fabric=(GameObject[])u.GetProgramVariable("cloth");
                    visible=distance>.65f&&Vector3.Distance(part.position,pos)<.001f&&
                        fabric.Count(x=>x.activeInHierarchy)==1&&fabric[pass+1].activeInHierarchy;
                }else if(mode==2)visible=angle>139f&&Mathf.Abs(Quaternion.Angle(boat.rotation,boatStart)-(reset?0:127))<.2f;
                else if(mode==3)visible=fold>.76f&&Mathf.Abs(part.localScale.y-(reset?1:.19f))<.001f;
                else visible=angle>17&&Quaternion.Angle(part.rotation,rot)<.15f;
                Require(visible&&heard,spot.n+" motion and sound pass "+(pass+1)+" distance "+distance+" angle "+angle+" fold "+fold+" cue "+heard);
                Require(wheel.localToWorldMatrix==ready && !other.Where((r,i)=>r.localToWorldMatrix!=rest[i]).Any(),
                    spot.n+" leaves all other workshop rigs and shaver still");
            }
        }
    }
    static IEnumerable<int> Hands(string group){
        if(group=="CinemaProof"){foreach(var f in CinemaProof())yield return f;yield break;}
        if(group=="CraftProof"){foreach(var f in CraftProof())yield return f;yield break;}
        if(group=="FloatFit"){foreach(var f in FloatFit())yield return f;yield break;}
        if(group=="MinamiWade"){foreach(var f in MinamiRoute())yield return f;yield break;}
        if(group=="Listen"){foreach(var f in ListenAtCounter())yield return f;yield break;}
        if(group=="Tasting"){foreach(var f in Taste())yield return f;yield break;}
        if(group=="Waterlight"){NagiPierCheck.ShadowProof(); yield break;}
        if(group=="MaruWade"){foreach(var f in MaruWalk())yield return f;yield break;}
        if(group=="PierWade"){
            foreach(var f in PierContinuity())yield return f;
            yield break;
        }
        if(group=="Mail"){
            foreach(var f in SendLetter())yield return f;
            yield break;
        }
        if(group=="Summer"||group=="Feed"){
            foreach(var f in (group=="Summer"?Summer():FeedKoi()))yield return f;
            yield break;
        }
        if(group=="Encore"){
            foreach(var f in Encore())yield return f;
            yield break;
        }
        if(group=="Lookout"){
            foreach(var f in Walk("Post and tea",1,0))yield return f;
            foreach(var f in Walk("Platform to the port"))yield return f;
            foreach(var f in Walk("Landing and bench"))yield return f;
            foreach(var f in To(-14.323f,-20.97f))yield return f;
            Require(player.IsPlayerGrounded(),"Reached west quay from the station");
            foreach(float z in new[]{-22.32f,-23.71f,-24.8f,-25.91f,-27.31f,-28.7f}){
                foreach(var f in To(-14.323f,z))yield return f;
                var pos=player.GetPosition();
                Require(Mathf.Abs(pos.y-Mathf.Clamp01((-pos.z-22.685f)/4.116f)*2.24f)<.19f,
                    "Walk up without jumping "+pos.ToString("F3"));
            }
            var pair=UnityEngine.Object.FindObjectsOfType<VRCStation>().Where(x=>x.transform.position.y>2.5f&&x.transform.position.z< -26).OrderBy(x=>x.name).ToArray();
            Require(pair.Length==2,"Two elevated stations");
            foreach(var seat in pair){
                foreach(var f in To(seat.transform.position.x,-28.66f))yield return f;
                var helper=seat.GetComponent<ClientSimStationHelper>();
                ExpectRingAnchor(helper,true);
                foreach(var f in PointClick(Hit(seat.name)))yield return f;
                Require(!expectedRing&&helper.GetCurrentSittingPlayer()==player,"Occupied "+seat.name);
                for(int j=0;j<10;j++){Aim(V(-4,.62f,-39));yield return 0;}
                RingView("Lookout"+seat.name,71);
                ExpectRingAnchor(helper,false);
                Move(true);yield return 0;Move(false);
                for(int j=0;j<19;j++)yield return 0;
                Require(!expectedRing&&!helper.IsOccupied()&&player.IsPlayerGrounded()&&Mathf.Abs(player.GetPosition().y-2.24f)<.1f,"Stood up on deck from "+seat.name);
            }
            foreach(var f in To(-14.323f,-28.61f))yield return f;
            foreach(float z in new[]{-27.12f,-25.91f,-24.8f,-23.71f,-22.19f,-20.97f}){
                foreach(var f in To(-14.323f,z))yield return f;
                var pos=player.GetPosition();
                Require(Mathf.Abs(pos.y-Mathf.Clamp01((-pos.z-22.685f)/4.116f)*2.24f)<.19f,
                    "Walk down "+pos.ToString("F3"));
            }
            foreach(var f in Walk("Landing and bench",2,0))yield return f;
            Require(player.IsPlayerGrounded(),"Rejoined south quay");
            yield break;
        } 
        if(group=="Tracks"){
            foreach(var f in Walk("Post and tea",1,0))yield return f;
            foreach(var f in Walk("Platform to the port",0,2))yield return f;
            foreach(var f in To(6.89f,-13.162f))yield return f;
            Require(player.IsPlayerGrounded()&&player.GetPosition().y>-.08f,"Quay to crossing approach");
            foreach(var f in To(9.02f,-13.162f))yield return f;
            Require(player.IsPlayerGrounded()&&player.GetPosition().y>-.519f,"Timber ramp onto rail deck");
            foreach(float z in new[]{-17.25f,-22f,-26.13f,-32f,-37.27f,-42.9f,-35f,-28f,-21f,-13.162f,-10f,-13.162f}){
                foreach(var f in To(9.005f,z))yield return f;
                float bed=-.5065f+Mathf.Max(0,-z-11.208f)/65f;
                Vector3 foot=player.GetPosition();
                Require(player.IsPlayerGrounded()&&Mathf.Abs(foot.y-bed)<.195f,
                    "Grounded between the rails at "+foot.ToString("F3")+", expected bed "+bed.ToString("F3"));
                if(z==-17.25f||z==-42.9f){
                    Aim(V(9.02f,.1f,z+(z<-30?8:-8)));
                    for(int frame=0;frame<5;frame++)yield return 0;
                    Snapshot(z<-30?"TunnelReturn":"RailCrossing");
                }
            }
            // Approach the wooden crossing along the lower ballast on each
            // side, then walk over the new return treads without jumping.
            foreach(int side in new[]{-1,1}){
                float startZ=-13.16f+side*2.49f;
                foreach(var f in To(9.005f,startZ))yield return f;
                foreach(var f in To(7.803f,startZ))yield return f;
                var lower=player.GetPosition();
                Require(player.IsPlayerGrounded()&&lower.y<-.4f&&lower.y>-.52f,
                    "Beside rail on "+(side<0?"south":"north")+" approach "+lower.ToString("F3"));
                for(int frame=0;frame<6;frame++){Aim(V(7.812f,-.324f,-13.16f));yield return 0;}
                Snapshot(side<0?"SouthReturn":"NorthReturn");
                foreach(var f in To(7.803f,-13.16f))yield return f;
                var upper=player.GetPosition();
                Require(player.IsPlayerGrounded()&&upper.y-lower.y>.235f&&upper.y<0,
                    "Climbed return treads, no jump "+upper.ToString("F3"));
                foreach(var f in To(9.005f,-13.16f))yield return f;
                Require(player.IsPlayerGrounded()&&player.GetPosition().y>-.51f,"Rejoined crossing deck");
            }
            foreach(var f in To(6.89f,-13.16f))yield return f;
            Require(player.IsPlayerGrounded()&&player.GetPosition().y>-.075f,"Walk back up the slope without jumping");
            foreach(var f in Walk("Platform to the port",2,0))yield return f;
            yield break;
        }
        if(group.Contains("Wade")){
            foreach(var f in Walk("Post and tea",1,0))yield return f;
            if(group=="Wade"){
                foreach(var f in Walk("Spawn to pier",1,5))yield return f;
                foreach(var f in To(4.212f,19.465f))yield return f;
                foreach(var f in To(4.941f,20.888f))yield return f;
                foreach(var f in Wade(plan.lagoons[0]))yield return f;
                foreach(var f in To(4.765f,20.888f))yield return f;
                foreach(var f in To(4.214f,19.455f))yield return f;
                foreach(var f in Walk("Spawn to pier",5,1))yield return f;
            }
            foreach(var f in Walk("Platform to the port"))yield return f;
            foreach(var f in To(5.601f,-21.528f))yield return f;
            foreach(var f in Wade(plan.lagoons[1]))yield return f;
            foreach(var f in Walk("Platform to the port",4,0))yield return f;
            yield break;
        }
        if(group=="Remote"||group=="Full"){
            foreach(var f in Walk("Mirror"))yield return f;
            var m=UnityEngine.Object.FindObjectsOfType<VRCMirrorReflection>(true);
            var lobby=m.Single(x=>x.name=="Lobby mirror").gameObject;
            var room=m.Single(x=>x.name=="Bedroom mirror").gameObject;
            var pad=Find("Handset").GetComponent<VRCPickup>();
            var mirrorKey="Panel · 镜子 · HD mirror";
            var home=pad.transform.position;
            Detail("01 Handset",V(-1.45f,1.47f,-4.557f),home,36f);
            foreach(var f in PointClick(Hit(mirrorKey)))yield return f;
            Require(lobby.activeSelf&&!room.activeSelf&&!pad.IsHeld,"Press panel key without grabbing the rail, lobby mirror only");
            Detail("02 Lobby reflection",V(.811f,1.54f,-3.365f),plan.mirror.Position,60f);
            foreach(var f in PointClick(Hit("Handset"),1,false,32))yield return f;
            Require(pad.IsHeld,"Long grab by the rail does not drop the portable panel");
            foreach(var f in Walk("Mirror",2,0))yield return f;
            foreach(var f in Walk("Quiet room",0,3))yield return f;
            foreach(var f in To(-5.35f,-2.716f))yield return f;
            for(int j=0;j<27;j++){Aim(V(-5.405f,1.686f,-1.275f));yield return 0;}
            Require(pad.IsHeld&&!lobby.activeSelf&&!room.activeSelf&&Find("Room label")&&!Find("Lobby label"),
                "Walking behind the curtain closes the old mirror and changes the printed key");
            Snapshot("Carry");
            foreach(var f in Hang(pad))yield return f;
            Snapshot("Placed");
            foreach(var f in PointClick(Hit(mirrorKey)))yield return f;
            Require(!lobby.activeSelf&&room.activeSelf&&!pad.IsHeld,"Press the floating bedroom key, bedroom wall only");
            Detail("03 Bedroom reflection",V(-6.184f,1.447f,-3.757f),plan.roomMirror.Position,55f);
            foreach(var f in PointClick(Hit(mirrorKey)))yield return f;
            Require(!room.activeSelf&&!lobby.activeSelf,"Switch off reflection without moving the remote");
            // Step out from behind the panel we deliberately suspended at eye level.
            foreach(var f in To(-5.998f,-2.83f))yield return f;
            foreach(var f in PointClick(Hit("Call panel 1")))yield return f;
            Require((pad.transform.position-V(-4.825f,1.108f,-1.875f)).magnitude<.02f,"Bedroom hook recalls this player's panel");
            Detail("04 Bedroom print",V(-5.984f,1.47f,-3.845f),plan.roomMirror.Position,56f);
            foreach(var f in To(-5.4f,-3.148f))yield return f;
            foreach(var f in Walk("Quiet room",3,0))yield return f;
            foreach(var f in Walk("Mirror"))yield return f;
            foreach(var f in PointClick(Hit("Call panel 0")))yield return f;
            Require((pad.transform.position-home).magnitude<.01f&&Find("Lobby label"),"Return to the original dock, restore the lobby key");
            foreach(var f in Walk("Mirror",2,0))yield return f;
        }
        if(group=="Counter"||group=="Full"){
            foreach(var f in Walk("Post and tea",1,2))yield return f;
            foreach(var f in To(.43f,1.7f))yield return f;
            foreach(var f in To(-4.41f,1.693f))yield return f;
            foreach(var f in To(-5.68f,.63f))yield return f;
            var fan=Find("27 At the counter");
            var blades=Find("Fan rotor").transform;
            foreach(var f in To(-6.6f,.46f))yield return f;
            foreach(int k in new[]{1,2,3,0}){
                var rot=blades.rotation;
                foreach(var f in PointClick(Hit("Wind "+k)))yield return f;
                Require(Read(fan,"setting")==k,"Press fan key "+k);
                if(k!=0)Require(Quaternion.Angle(blades.rotation,rot)>1,"Blades rotate on setting "+k);
                if(k==2)Detail("05 Oscillator",V(-6.607f,1.302f,.39f),Hit("Oscillator")-Vector3.up*.131f,49f);
            }
            for(int i=0;i<76;i++)yield return 0;
            var still=blades.rotation;
            for(int i=0;i<20;i++)yield return 0;
            Require(Quaternion.Angle(blades.rotation,still)<.1f,"Fan coasts to a complete stop");
            foreach(var f in To(-5.991f,.456f))yield return f;
            var letter=Find("Hold Summer letter").GetComponent<VRCPickup>();
            foreach(var f in PointClick(Hit(letter.name)))yield return f;
            Require(letter.IsHeld,"Pick up a letter with the mouse");
            for(int i=0;i<11;i++){Aim(V(-6.31f,1.58f,-.32f));yield return 0;}
            foreach(var f in Hang(letter))yield return f;
            foreach(var f in To(-4.925f,.537f))yield return f;
            var cup=Find("Hold Melon float").GetComponent<VRCPickup>();
            foreach(var f in PointClick(Hit(cup.name)))yield return f;
            Require(cup.IsHeld,"Pick up a melon soda");
            for(int i=0;i<13;i++){Aim(V(-5.135f,1.438f,-.48f));yield return 0;}
            foreach(var f in UseHeld())yield return f;
            Require(Read(cup.gameObject,"portions")==3&&Mathf.Abs(Find("Juice Melon").transform.localScale.y-.75f)<.01f,"Sip, liquid lowers to 75%");
            Snapshot("Melon");
            foreach(var f in Hang(cup))yield return f;
            foreach(var f in To(-4.472f,1.846f))yield return f;
            foreach(var f in To(.493f,1.832f))yield return f;
            foreach(var f in Walk("Post and tea",2,1))yield return f;
        }
        if(group=="Machine"||group=="Full"){
            foreach(var f in Walk("Post and tea",1,5))yield return f;
            foreach(var f in To(-5.854f,5.053f))yield return f;
            var flavours=new[]{"Ramune","Cherry","Lemon","Coffee"};
            for(int i=0;i<4;i++){
                var o=Find("Hold "+flavours[i]);
                var selector=plan.selections.First(s=>s.index==i);
                foreach(var f in PointClick(selector.Position))yield return f;
                Require(o.GetComponent<VRCPickup>().pickupable && o.GetComponent<Collider>().enabled && Read(o,"portions")==-1,"Select "+selector.n+" and receive "+flavours[i]);
            }
            Detail("06 Tray",V(-5.941f,.581f,5.14f),V(-6.7f,.32f,4.61f),40f);
            Snapshot("Dispenser");
            var can=Find("Hold Cherry").GetComponent<VRCPickup>();
            foreach(var f in PointClick(Hit(can.name)))yield return f;
            Require(can.IsHeld,"Mouse can reach a sealed can in the tray");
            for(int i=0;i<9;i++){Aim(V(-6.72f,1.49f,4.63f));yield return 0;}
            foreach(var f in UseHeld())yield return f;
            Require(Read(can.gameObject,"portions")==4&&Find("Opened Cherry"),"Pull tab exposes the opening");
            for(int i=3;i>=0;i--){
                foreach(var f in UseHeld())yield return f;
                Require(Read(can.gameObject,"portions")==i&&!Find("Mark Cherry "+i),"Sip can, "+i+" level marks left");
                if(i==2)Snapshot("Cherry");
            }
            foreach(var f in UseHeld())yield return f;
            Require(Read(can.gameObject,"portions")==4&&Find("Mark Cherry 3"),"Refill empty can");
            foreach(var f in Hang(can))yield return f;
            foreach(var f in Walk("Post and tea",5,1))yield return f;
        }
        if(group=="PierTest"||group=="Full"){
            foreach(var f in Walk("Post and tea",1,0))yield return f;
            foreach(var f in Walk("Spawn to pier",1,2))yield return f;
            foreach(var f in Walk("Board the train",0,3))yield return f;
            foreach(var f in PointClick(Hit("Wiper switch")))yield return f;
            var arm=Find("Wiper arm 0").transform;
            Require(Quaternion.Angle(arm.localRotation,Quaternion.identity)>5f,"Red cab switch sweeps the wiper arms");
            for(int i=0;i<63;i++)yield return 0;
            Require(Quaternion.Angle(arm.localRotation,Quaternion.identity)<.01f,"Wiper blades return to rest");
            foreach(var f in Walk("Board the train",3,0))yield return f;
            foreach(var f in Walk("Spawn to pier",2,5))yield return f;
            foreach(var f in To(4.212f,19.465f))yield return f;
            foreach(var f in To(3.541f,20.987f))yield return f;
            foreach(var f in To(2.181f,20.581f))yield return f;
            var lens=Find("Finder lens").GetComponent<Camera>();
            for(int i=1;i<=4;i++){
                foreach(var f in PointClick(Hit("Look into the bay")))yield return f;
                var n=Read(Find("Look into the bay"),"channel");
                Require(n==i%4&&lens.enabled==(n>0),"Switch live scope view to "+n);
                if(n>0)Detail("0"+(6+i)+" Optics",V(2.203f,1.685f,19.877f),Find("Optical screen").transform.position-Vector3.up*.19f,47f);
            }
            foreach(var f in PointClick(Hit("Look into the bay")))yield return f;
            Require(lens.enabled,"Open the scope again");
            foreach(var f in To(3.531f,20.987f))yield return f;
            foreach(var f in To(4.212f,19.465f))yield return f;
            foreach(var f in Walk("Spawn to pier",5,4))yield return f;
            Require(!lens.enabled&&!Find("Optical screen"),"Leaving the jetty stops the additional camera");
        }
    }
}
#endif



