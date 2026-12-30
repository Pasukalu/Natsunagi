using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using VRC.SDKBase;
using VRC.SDK3.ClientSim;
using VRC.SDK3.Components;
using VRC.Udon;
using Object=UnityEngine.Object;
using Chair=VRC.SDK3.Components.VRCStation;

// Real play-mode integration with the ClientSim prefab, local player and Udon VM.
[InitializeOnLoad]
public static class NagiSimulation
{
    const string Key="Natsunagi.ClientSimRun";
    const string Report="../QA/ClientSim.txt";
    static int step=0;
    static int tickFrame=-1, firstFrame=-1;
    const int SimRate=60;
    static double start,until;
    static int failures=0;
    static VRCPickup[] props;
    static Chair[] seats;
    static IslandPlan plan;
    static GameObject amb,mirror,bedMirror;
    static void Log(string text){
        File.AppendAllText(Report,text+Environment.NewLine);
        Debug.Log("NAGI Sim "+text);
    }
    public static void Check(bool ok,string text){
        Log((ok?"PASS   ":"FAIL   ")+text);if(!ok)failures++;
    }
    static NagiSimulation(){
        if(!Application.isBatchMode)return;
        EditorApplication.playModeStateChanged+=OnMode;
    }
    static void OnMode(PlayModeStateChange state){
        if(!SessionState.GetBool(Key,false))return;
        if(state==PlayModeStateChange.EnteredPlayMode){
            start=EditorApplication.timeSinceStartup;
            EditorApplication.update+=Tick;
            Log("Entered Play Mode");
        }
        if(state==PlayModeStateChange.EnteredEditMode){
            SessionState.SetBool(Key,false);
            int exit=SessionState.GetInt(Key+".code",31);
            var time=EditorApplication.timeSinceStartup;
            EditorApplication.update+=ExitOnceSettled;
            void ExitOnceSettled(){
                if(EditorApplication.isUpdating||EditorApplication.timeSinceStartup-time<1.8)return;
                EditorApplication.update-=ExitOnceSettled;
                EditorApplication.Exit(exit);
            }
        }
    }
    public static void Run(){
        if(!Application.isBatchMode)throw new Exception("Run through Tools/Unity.ps1");
        Directory.CreateDirectory("../QA");
        File.WriteAllText(Report,"Natsunagi / ClientSim + Udon / "+Application.unityVersion+Environment.NewLine);
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        SessionState.SetBool(Key,true);SessionState.SetInt(Key+".code",31);
        SessionState.SetBool(Key+".FastBook",Environment.GetCommandLineArgs().Contains("NagiBookTest.Run"));
        EditorApplication.EnterPlaymode();
    }
    static void Finish(){
        EditorApplication.update-=Tick;
        foreach(var guid in AssetDatabase.FindAssets("t:Material",new[]{"Assets/Nagi/Generated"})){
            var mat=AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(guid));
            if(mat&&mat.HasProperty("_Twilight"))mat.SetFloat("_Twilight",0);
        }
        Time.captureFramerate=0;
        Log("Failed checks: "+failures);
        SessionState.SetInt(Key+".code",failures>0?32:0);
        EditorApplication.ExitPlaymode();
    }
    static void Click(string text){
        var hit=Object.FindObjectsOfType<UdonBehaviour>().Single(o=>o.name.Contains(text));
        hit.Interact();
    }
    static bool SkyIs(float target){
        var col=RenderSettings.skybox;
        return col&&Math.Abs(col.GetFloat("_Twilight")-target)<.002f &&
            Object.FindObjectsOfType<MeshRenderer>().Select(m=>m.sharedMaterial)
              .Where(m=>m&&m.shader.name.StartsWith("Natsunagi/"))
              .All(m=>Math.Abs(m.GetFloat("_Twilight")-target)<.002f);
    }
    static Material page,slips;
    static bool PageIs(int n)=>Mathf.Abs(page.GetFloat("_Spread")-n)<.001f&&Mathf.Abs(page.GetFloat("_Turn"))<.001f;
    static bool SunsetIs(float level){
        return Mathf.Abs(RenderSettings.skybox.GetFloat("_Sunset")-level)<.002f&&
            Object.FindObjectsOfType<MeshRenderer>().Select(m=>m.sharedMaterial)
            .Where(m=>m&&m.shader.name.StartsWith("Natsunagi/")).All(m=>Mathf.Abs(m.GetFloat("_Sunset")-level)<.002f);
    }
    static Quaternion firstPortSecond;
    static void CheckPortClock(bool elapsed){
        var root=GameObject.Find("18 Station time").transform;
        var station=Quaternion.Euler(0,-90,0);
        foreach(var key in new[]{"Hours","Minutes","Seconds"}){
            var quay=root.Find("Clock Port "+key).localRotation;
            var platform=root.Find("Clock "+key).localRotation;
            Check(Quaternion.Angle(station*quay,platform)<.1f,"Port and station agree on "+key+" after "+(elapsed?"walk":"spawn"));
            if(key!="Seconds")continue;
            if(!elapsed)firstPortSecond=quay;
            else Check(Quaternion.Angle(firstPortSecond,quay)>5f,"Live second hand advanced at the port");
        }
    }
    static Rigidbody sample;
    static Vector3 rest;
    static Quaternion origin;
    static Material tea, other;
    static int frame=-1, last=-1;
    static float peak, crossTalk, maxMotion, overshoot, floor, ceiling;
    // Drive each *held rigidbody*, recording the material produced by the real
    // Udon VM. No test code writes to the liquid shader or integration state.
    static bool TeaProbe(){
        if(last==Time.frameCount)return false;
        last=Time.frameCount;
        frame++;
        const int steps=646;
        int id=frame/steps, k=frame%steps;
        if(id>1)return true;
        if(k==0){
            var target=props.Single(p=>p.name==(id==0?"Hold Umi":"Hold Sora"));
            sample=target.GetComponent<Rigidbody>();
            rest=sample.position;origin=sample.rotation;
            tea=sample.transform.Find("Liquid").GetComponent<MeshRenderer>().sharedMaterial;
            other=props.Single(p=>p.name==(id==0?"Hold Sora":"Hold Umi")).transform.Find("Liquid").GetComponent<MeshRenderer>().sharedMaterial;
            peak=0;crossTalk=0;maxMotion=0;overshoot=0;floor=1;ceiling=0;
            target.GetComponent<ClientSimPickupHelper>().Pickup(Networking.LocalPlayer,id==0?VRC_Pickup.PickupHand.Left:VRC_Pickup.PickupHand.Right,null);
            Check(target.IsHeld&&tea!=other,target.name+" held and has its own liquid material");
            Check(sample.isKinematic&&!sample.useGravity,sample.name+" uses a zero-gravity kinematic hold");
        }
        Vector4 motion=tea.GetVector("_Motion");
        float magnitude=new Vector2(motion.x,motion.y).magnitude;
        floor=Mathf.Min(floor,.082f+motion.z-.04925f*magnitude-.004f*motion.w);
        ceiling=Mathf.Max(ceiling,.0836f+motion.z+.04925f*magnitude+.004f*motion.w);
        maxMotion=Mathf.Max(maxMotion,magnitude);
        crossTalk=Mathf.Max(crossTalk,other.GetVector("_Motion").magnitude);
        if(k<278){
            float dx=k<62?0:k<72?(k-62)*.016f:.16f;
            sample.position=rest+Vector3.up*(.285f*Mathf.SmoothStep(0,1,k/35f))+origin*Vector3.right*dx;
            if(k>=62 && k<76)peak=Mathf.Max(peak,-motion.x);
            if(k>=76&&k<120)overshoot=Mathf.Max(overshoot,motion.x);
            if(k==277){
                Check(peak>.045f&&overshoot>.035f,sample.name+" horizontal acceleration then opposite rebound "+peak.ToString("F3")+" / "+overshoot.ToString("F3"));
                Check(magnitude<.004f&&motion.w<.005f,sample.name+" surface settles after stopping");
            }
        }
        else if(k<438){
            sample.rotation=origin*Quaternion.Euler(0,0,18);
            if(k==437){
                float error=Mathf.Abs(motion.x+Mathf.Tan(Mathf.Deg2Rad*18));
                Check(error<.009f&&Mathf.Abs(motion.y)<.004f,sample.name+" maintains world horizon at 18 degrees, gradient "+motion.x.ToString("F3"));
            }
        }
        else if(k<498){
            // Twist a resting, tilted cup around its own axis. The free surface
            // should keep its world horizon even while the glaze rotates.
            float angle=Mathf.Min(90f,(k-437)*3f);
            sample.rotation=origin*Quaternion.Euler(0,0,18)*Quaternion.Euler(0,angle,0);
            if(k==453 || k==497){
                float previousAngle=Mathf.Min(90f,(k-438)*3f)*Mathf.Deg2Rad;
                Vector2 expected=-Mathf.Tan(18f*Mathf.Deg2Rad)*new Vector2(Mathf.Cos(previousAngle),Mathf.Sin(previousAngle));
                Check(Vector2.Distance(new Vector2(motion.x,motion.y),expected)<.022f && motion.w<.01f,
                    sample.name+" water stays level through axial twist "+(k==453?45:90)+" degrees, gradient "+motion.ToString("F3"));
            }
        }
        else if(k<535){
            sample.rotation=origin*Quaternion.Euler(0,0,128);
            if(k==534)Check(motion.z<-.06f,sample.name+" inverted fill retreats inside the cup");
        }
        else if(k<616){
            sample.rotation=origin;
            sample.position=rest+Vector3.up*(.285f*(1-Mathf.SmoothStep(0,1,(k-535)/55f)));
            if(k==615){
                Check(ceiling<.112f && floor>.012f && maxMotion<=.526f,sample.name+" bounded water height "+floor.ToString("F4")+" to "+ceiling.ToString("F4")+" m");
                Check(crossTalk<.005f,sample.name+" other cup remains still");
                sample.GetComponent<ClientSimPickupHelper>().Drop(Networking.LocalPlayer);
            }
        }
        else if(k==645){
            Check(Vector3.Distance(rest,sample.position)<.01f && !sample.GetComponent<VRCPickup>().IsHeld,sample.name+" returned to saucer after release");
        }
        Physics.SyncTransforms();
        if(k==67||k==102||k==259||k==434){
            Vector3 centre=sample.position+Vector3.up*.026f;
            Vector3 pos=centre+new Vector3(.097f,.19f,-.207f);
            NagiWalkProbe.Shot((id==0?5+(k==67?0:k==102?1:k==259?2:3):9+(k==67?0:k==102?1:k==259?2:3)).ToString("D2")+" "+sample.name+" "+k,
                pos,Quaternion.LookRotation(centre-pos),26);
        }
        return false;
    }
    static void Tick(){
        try{
            // A cold shader compile or ReadPixels can stall the editor during
            // a turn. Only elapsed player frames advance Udon's animation.
            if(EditorApplication.timeSinceStartup-start>240)throw new TimeoutException("ClientSim at step "+step);
            if(!EditorApplication.isPlaying||Time.frameCount==tickFrame)return;
            if(!ClientSimMain.HasInstance() || Networking.LocalPlayer==null || !Networking.IsNetworkSettled)return;
            tickFrame=Time.frameCount;
            if(firstFrame<0){
                firstFrame=tickFrame;
                Time.captureFramerate=SimRate;
                Log("Test clock: 60 simulation steps/s. Wall time is used only for the watchdog.");
            }
            double now=(tickFrame-firstFrame)/(double)SimRate;
            if(now<until)return;
            var user=Networking.LocalPlayer;
            if(SessionState.GetBool(Key+".FastBook",false)){
                if(plan==null){plan=IslandAssets.LoadPlan();until=now+.8;return;}
                if(NagiWalkProbe.Run(plan,now))Finish();
                return;
            }
            if(step==0){
                plan=IslandAssets.LoadPlan();
                props=Object.FindObjectsOfType<VRCPickup>().Where(p=>p.GetComponent<VRCObjectSync>()&&p.pickupable).ToArray();
                seats=Object.FindObjectsOfType<Chair>().OrderBy(s=>s.name).ToArray();
                var mirrors=Object.FindObjectsOfType<VRCMirrorReflection>(true);
                mirror=mirrors.Single(v=>v.name=="Lobby mirror").gameObject;
                bedMirror=mirrors.Single(v=>v.name=="Bedroom mirror").gameObject;
                amb=GameObject.Find("16 Shore sounds");
                Log("ClientSim initialized, Udon VM active. Physics warm-up.");
                until=now+1.6;
            }
            else if(step==1){
                CheckPortClock(false);
                Check(Vector3.Distance(user.GetPosition(),plan.spawn.Position)<.43f,"Local player spawned "+user.GetPosition());
                var docked=GameObject.Find("Hold Shirokuma").GetComponent<VRCPickup>();
                Check(props.Length==19 && !docked.pickupable && !docked.GetComponent<Collider>().enabled &&
                      seats.Length==plan.seats.Length && seats.Length>=18,"19 loose items, empty dish and stations loaded");
                props=props.Concat(new[]{docked}).ToArray();
                foreach(var prop in props){
                    var p=plan.pickups.First(x=>x.n==prop.name);
                    Check(Vector3.Distance(prop.transform.position,p.Position)<.053f,prop.name+" settled at "+prop.transform.position.ToString("F3"));
                }
                Check(SkyIs(0)&&amb.activeInHierarchy&&!mirror.activeInHierarchy,"Comfort defaults");
                slips=GameObject.Find("19 Chime garden/Chit").GetComponent<MeshRenderer>().sharedMaterial;
                Click("Wish bell");
                Check(slips.GetVector("_Gust").magnitude>1f,"Local chime impulse at the bell pivot");
                var song=GameObject.Find("15 Local settings/SummerLetters").GetComponent<AudioSource>();
                Check(song&&song.isPlaying&&song.volume>.3f,"Music starts quietly on entry");
                Click("Panel · 音乐");
                Click("Panel · 星夜");until=now+2.5;
            }
            else if(step==2){
                Check(SkyIs(1),"Night reached sky, sea, lamps and surfaces");
                var song=GameObject.Find("15 Local settings/SummerLetters").GetComponent<AudioSource>();
                Check(song&&!song.isPlaying&&song.volume<.001f&&amb.activeInHierarchy,"Music fades to pause without muting shore sounds");
                Click("Panel · 音乐");
                Click("Panel · 海浪");
                Click("Summer fireworks");
                var reports=GameObject.Find("34 Summer night/Festival audio").GetComponent<AudioSource>();
                Check(reports&&reports.isPlaying&&!amb.activeInHierarchy,"Festival plays when shore ambience is off");
                Click("Summer fireworks");
                Check(!reports.isPlaying,"Festival audio stops on second press");
                Check(!amb.activeInHierarchy,"Mute through the panel");
                Click("Pet Mugi");
                Check(GameObject.Find("Pet Mugi/Purr").GetComponent<AudioSource>().isPlaying,"Cat responds with ocean sound off");
                Click("Wish bell");
                Check(!amb.transform.Find("GlassTap").GetComponent<AudioSource>().isPlaying,"Muted impact has no playback");
                var music=GameObject.Find("15 Local settings/SummerLetters").GetComponent<AudioSource>();
                Check(music&&music.isPlaying&&!amb.activeInHierarchy,"Music resumes independently of the wave switch");
                Click("Panel · 海浪");Check(amb.activeInHierarchy,"Restore sound through the panel");
                Click("Panel · 镜子");Check(mirror.activeInHierarchy,"Enable mirror");
                Click("Call panel 1");
                Check(!mirror.activeInHierarchy&&!bedMirror.activeInHierarchy,"Bedroom recall closes the former lobby reflection");
                Click("Panel · 镜子");Check(!mirror.activeInHierarchy&&bedMirror.activeInHierarchy,"Only bedroom wall reflects from the portable panel");
                Click("Panel · 镜子");Check(!mirror.activeInHierarchy&&!bedMirror.activeInHierarchy,"Both reflections can be off");
                Click("Call panel 0");
                Click("Panel · 晴空");until=now+2.5;
            }
            else if(step==3){
                Check(SkyIs(0),"Return to daylight from panel");
                Click("Wish bell");
                Check(amb.transform.Find("GlassTap").GetComponent<AudioSource>().isPlaying,"Wind bell spatial sound on interaction");
                Click("Pet Mugi");
                Check(GameObject.Find("Pet Mugi/Purr").GetComponent<AudioSource>().isPlaying,"Cat purrs on interaction");
                foreach(var item in props){
                    var helper=item.GetComponent<ClientSimPickupHelper>();
                    helper.Pickup(user,VRC_Pickup.PickupHand.Right,null);
                    bool held=item.IsHeld&&helper.IsHeld();
                    helper.Drop(user);
                    Check(held&&!helper.IsHeld(),"ClientSim hold / drop "+item.name);
                }
                for(int i=0;i<props.Length;i++){
                    var rb=props[i].GetComponent<Rigidbody>();
                    rb.position=new Vector3(4.31f+.41f*i,1.47f,-3.07f);
                }
                Physics.SyncTransforms();
                until=now+.22;
            }
            else if(step==4){
                Check(GameObject.Find("25 Mugi/Calico").GetComponent<MeshRenderer>().sharedMaterial.GetVector("_Stroke").x>.05f,"Cat lifts its head and curls its tail");
                Check(props.All(p=>p.transform.position.x>4),"All nineteen moved away from initial location");
                props[0].GetComponent<ClientSimPickupHelper>().Pickup(user,VRC_Pickup.PickupHand.Right,null);
                Click("Panel · 归位");until=now+.36;
            }
            else if(step==5){
                Check(props[0].transform.position.x>4,"Held prop is not taken from its owner");
                props[0].GetComponent<ClientSimPickupHelper>().Drop(user);
                Check(props.Skip(1).All(p=>Vector3.Distance(plan.pickups.First(x=>x.n==p.name).Position,p.transform.position)<.077f),"Return unheld items from lobby");
                Click("Panel · 归位");until=now+.48;
            }
            else if(step==6){
                foreach(var p in props){
                    var spot=plan.pickups.First(x=>x.n==p.name);
                    Check(Vector3.Distance(spot.Position,p.transform.position)<.077f,"Second return "+p.name+" "+p.transform.position.ToString("F3"));
                }
            }
            else if(step<7+seats.Length*2){
                var s=seats[(step-7)/2];
                var helper=s.GetComponent<ClientSimStationHelper>();
                if((step-7)%2==0){
                    s.GetComponent<UdonBehaviour>().Interact();
                    until=now+.095;
                }
                else{
                    bool occupied=helper.IsOccupied() && helper.GetCurrentSittingPlayer()==user;
                    s.ExitStation(user);
                    Check(occupied&&!helper.IsOccupied(),s.name+" enter / exit");
                    until=now+.08;
                }
            }
            else if(step==7+seats.Length*2){
                user.TeleportTo(new Vector3(5,-4,3),Quaternion.identity);until=now+1.5;
            }
            else if(step==8+seats.Length*2){
                Check(Vector3.Distance(user.GetPosition(),plan.spawn.Position)<.48f,"Fall and respawn "+user.GetPosition());
                user.TeleportTo(new Vector3(-5.399f,.49f,-3.518f),Quaternion.identity);
                until=now+.7;
            }
            else if(step==9+seats.Length*2){
                Check(Vector3.Distance(user.GetPosition(),new Vector3(-5.399f,.3555f,-3.518f))<.1f,
                    "Player supported on rose futon "+user.GetPosition());
                user.TeleportTo(new Vector3(-6.77f,.49f,-3.518f),Quaternion.identity);
                until=now+.7;
            }
            else if(step==10+seats.Length*2){
                Check(Vector3.Distance(user.GetPosition(),new Vector3(-6.77f,.3555f,-3.518f))<.1f,
                    "Player supported on ocean-blue futon "+user.GetPosition());
                Click("Panel · 星夜");until=now+.26;
            }
            else if(step==11+seats.Length*2){
                CheckPortClock(true);
                float blend=RenderSettings.skybox.GetFloat("_Twilight");
                Check(blend>0 && blend<1,"Night fade in progress");
                Click("Panel · 晴空");until=now+1.7;
            }
            else if(step==12+seats.Length*2){
                Check(SkyIs(0)&&amb.activeInHierarchy&&!mirror.activeInHierarchy,
                    "Interrupting the panel transition restores all defaults");
                Click("Panel · 夕照");until=now+2.3;
            }
            else if(step==13+seats.Length*2){
                Check(SkyIs(0)&&SunsetIs(1),"Sunset option blends the sky, sea, cups and prints");
                Click("Panel · 星夜");until=now+2.3;
            }
            else if(step==14+seats.Length*2){
                Check(SkyIs(1)&&SunsetIs(0),"Direct dusk to night from the handheld panel");
                Click("Panel · 晴空");until=now+2.3;
            }
            else if(step==15+seats.Length*2){
                Check(SkyIs(0)&&SunsetIs(0),"All surfaces return to high summer");
                page=GameObject.Find("17 Field notes/Journal").GetComponent<MeshRenderer>().sharedMaterial;
                Check(Mathf.Abs(page.GetFloat("_Spread"))<.001f,"Book opened to the first pair of pages");
                Click("Page forward");until=now+.29;
            }
            else if(step==16+seats.Length*2){
                float f=page.GetFloat("_Turn");
                var shot=plan.camera[26];
                NagiWalkProbe.Shot("13 The journal",shot.Position+Vector3.up*.078f,Quaternion.LookRotation(Spot.To3(shot.aim)-shot.Position-Vector3.up*.078f),42);
                Check(f>0 && f<1,"Page is in motion through the Udon VM "+f.ToString("F3"));
                until=now+.72;
            }
            else if(step==17+seats.Length*2){
                Check(GameObject.Find("25 Mugi/Calico").GetComponent<MeshRenderer>().sharedMaterial.GetVector("_Stroke")==Vector4.zero,"Mugi settles into the resting pose");
                Check(PageIs(1),"Next page opens the second entry, spread "+page.GetFloat("_Spread")+" turn "+page.GetFloat("_Turn"));
                Check(slips.GetVector("_Gust")==Vector4.zero,"Wind bell falls back to ambient breeze");
                Click("Page forward");Click("Page forward");until=now+1.78;
            }
            else if(step==18+seats.Length*2){
                Check(PageIs(3),"A second click during a turn is buffered");
                Click("Page forward");until=now+1.1;
            }
            else if(step==19+seats.Length*2){
                Check(PageIs(0),"Last leaf wraps to the start");
                Click("Page back");until=now+1.1;
            }
            else if(step==20+seats.Length*2){
                Check(PageIs(3),"Previous page wraps in reverse");
                Click("Page forward");until=now+.94;
            }
            else{
                if(NagiWalkProbe.Run(plan,now)&&TeaProbe())Finish();
                return;
            }
            step++;
        }catch(Exception e){
            Debug.LogException(e);Check(false,e.ToString());Finish();
        }
    }
}
public static class NagiBookTest { public static void Run()=>NagiSimulation.Run(); }
