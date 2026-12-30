// Desktop traversal test. Virtual devices exist only inside this batch Unity process.
// No teleport, velocity writes, forced hover, scripted pickup or Udon event injection.
#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using VRC.SDK3.ClientSim;
using VRC.SDK3.Components;
using VRC.SDKBase;

[InitializeOnLoad]
public static partial class NagiStroll
{
    const string KeyName="Natsunagi.Stroll";
    static string TestGroup=>SessionState.GetString(KeyName+".group","");
    static string Report=>TestGroup==""?"../QA/Stroll.txt":"../QA/SeaGlass/"+TestGroup+".txt";
    static Keyboard keys;
    static Mouse mouse;
    static PlayerInput controller;
    static InputSettings original, testSettings;
    static ClientSimPlayerController body;
    static ClientSimDesktopTrackingProvider head;
    static IslandPlan plan;
    static VRCPlayerApi player;
    static VRCPickup book;
    static Material paper;
    static Vector3 previous;
    static float distance;
    static int last=-1, samples, checks;
    static double start;
    static IEnumerator<int> runner;
    static NagiStroll(){
        if(Application.isBatchMode)EditorApplication.playModeStateChanged+=Mode;
    }
    public static void Run()=>Begin("");
    public static void Begin(string group){
        SessionState.SetString(KeyName+".group",group);
        if(!Application.isBatchMode)throw new Exception("Batch mode only");
        Directory.CreateDirectory(Path.GetDirectoryName(Report));
        File.WriteAllText(Report,"Natsunagi / ClientSim / "+Application.unityVersion+
            "\nUnity virtual W key and mouse buttons. ClientSim LookTowardsPoint for aiming. No teleport or direct interaction calls.\n");
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        SessionState.SetBool(KeyName,true);
        SessionState.SetInt(KeyName+".code",51);
        EditorApplication.EnterPlaymode();
    }
    static void Mode(PlayModeStateChange state){
        if(!SessionState.GetBool(KeyName,false))return;
        if(state==PlayModeStateChange.EnteredPlayMode){
            start=EditorApplication.timeSinceStartup;
            EditorApplication.update+=Tick;
        }
        if(state==PlayModeStateChange.EnteredEditMode){
            SessionState.SetBool(KeyName,false);
            double t=EditorApplication.timeSinceStartup;
            EditorApplication.update+=Exit;
            void Exit(){
                if(EditorApplication.isUpdating||EditorApplication.timeSinceStartup-t<1.8)return;
                EditorApplication.update-=Exit;
                EditorApplication.Exit(SessionState.GetInt(KeyName+".code",51));
            }
        }
    }
    static void Log(string msg){
        File.AppendAllText(Report,msg+"\n");
        Debug.Log("NAGI Stroll "+msg);
    }
    static void Require(bool good,string msg){
        if(!good)throw new InvalidOperationException(msg+" at "+player.GetPosition().ToString("F3"));
        checks++;
        Log("PASS   "+msg);
    }
    static bool forward;
    static int sidestep;
    static int pressed;
    static void Move(bool on)=>forward=on;
    static void Button(int mask)=>pressed=mask;
    static void Feed(){
        if(keys==null||!keys.added)return;
        var keyboard=forward?new KeyboardState(Key.W):sidestep>0?new KeyboardState(Key.D):
            sidestep<0?new KeyboardState(Key.A):new KeyboardState();
        InputSystem.QueueStateEvent(keys,keyboard);
        InputSystem.QueueStateEvent(mouse,new MouseState{position=new Vector2(Screen.width*.5f,Screen.height*.5f),buttons=(ushort)pressed});
        InputSystem.Update();
    }
    static void Snapshot(string title){
        var eye=player.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
        NagiWalkProbe.Shot(title,eye.position,eye.rotation,61f,"OnFoot");
    }
    static void Aim(Vector3 point){body.LookTowardsPoint(point);head.LookTowardsPoint(point);}
    static IEnumerable<int> PointClick(Vector3 target,int mask=1,bool hold=false,int downFrames=6){
        for(int f=0;f<9;f++){Aim(target);yield return 0;}
        Button(mask);
        for(int f=0;f<downFrames;f++)yield return 0;
        if(!hold){
            Button(0);
            for(int f=0;f<26;f++)yield return 0;
        }
    }
    static IEnumerable<int> Walk(string path,int begin=0,int end=-1){
        var pts=plan.paths.Single(p=>p.n==path).points;
        if(end<0)end=pts.Length-1;
        int step=begin<=end?1:-1;
        for(int i=begin;;i+=step){
            Vector3 goal=new Vector3(pts[i][0],0,pts[i][1]);
            float best=float.PositiveInfinity;
            int stale=0;
            while(true){
                var p=player.GetPosition();
                float d=Vector2.Distance(new Vector2(p.x,p.z),new Vector2(goal.x,goal.z));
                if(d<.124f)break;
                if(d<best-.01f){best=d;stale=0;}
                if(++stale>55)throw new Exception("Blocked on "+path+" #"+i+" at "+p.ToString("F3")+" going to "+goal);
                Aim(goal+Vector3.up*1.74f);
                Move(true);
                yield return 0;
            }
            if(i==end)break;
        }
        Move(false);
        for(int j=0;j<6;j++)yield return 0;
        Require(player.IsPlayerGrounded(),path+" ["+begin+" -> "+end+"] "+player.GetPosition().ToString("F2"));
    }
    static IEnumerable<int> Seal(int i){
        foreach(var f in PointClick(plan.seals[i].Position))yield return f;
        Vector4 marks=paper.GetVector("_Collected");
        Require(book.IsHeld && marks[i]==1 && marks.x+marks.y+marks.z+marks.w==i+1,
            "Stamp "+(i+1)+" via held guide, mask "+marks.ToString("F0"));
        Snapshot("Stamp"+(i+1));
    }
    static IEnumerable<int> Journey(){
        plan=IslandAssets.LoadPlan();
        player=Networking.LocalPlayer;
        body=Resources.FindObjectsOfTypeAll<ClientSimPlayerController>().Single(c=>c.gameObject.scene.IsValid()&&c.isActiveAndEnabled);
        head=Resources.FindObjectsOfTypeAll<ClientSimDesktopTrackingProvider>().Single(c=>c.gameObject.scene.IsValid()&&c.isActiveAndEnabled);
        book=GameObject.Find(plan.passport.n).GetComponent<VRCPickup>();
        paper=book.transform.Find("Passport").GetComponent<MeshRenderer>().sharedMaterial;
        // No focused Game view exists in -batchmode. Keep these settings in memory only.
        original=InputSystem.settings;
        testSettings=UnityEngine.Object.Instantiate(original);
        testSettings.backgroundBehavior=InputSettings.BackgroundBehavior.IgnoreFocus;
        testSettings.updateMode=InputSettings.UpdateMode.ProcessEventsManually;
        testSettings.editorInputBehaviorInPlayMode=InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
        InputSystem.settings=testSettings;
        keys=InputSystem.AddDevice<Keyboard>();
        mouse=InputSystem.AddDevice<Mouse>();
        controller=Resources.FindObjectsOfTypeAll<ClientSimInputManager>().Single(c=>c.gameObject.scene.IsValid()&&c.GetInput()!=null).GetComponent<PlayerInput>();
        controller.SwitchCurrentControlScheme("KeyboardMouse",keys,mouse);
        controller.ActivateInput();
        var device=new GameObject("Stroll input").AddComponent<NagiStrollInput>();
        device.feed=Feed;
        Log("Input action "+controller.actions["MovementVertical"]+" enabled="+controller.actions["MovementVertical"].enabled);
        Time.captureFramerate=30;
        Button(0);Move(false);
        for(int f=0;f<32;f++)yield return 0;
        var menu=Resources.FindObjectsOfTypeAll<ClientSimMenu>().Single(c=>c.gameObject.scene.IsValid());
        Log("ClientSim initial screen "+menu.GetDisplayedPage());
        if(menu.GetDisplayedPage()==ClientSimMenu.ClientSimDisplayedPage.INVALID_SETTINGS_PAGE)throw new Exception("Invalid simulator settings");
        menu.CloseMenu();
        for(int f=0;f<5;f++)yield return 0;
        previous=player.GetPosition();
        Require(body&&head&&player.IsPlayerGrounded()&&Vector3.Distance(previous,plan.spawn.Position)<.48f,"Standing at spawn "+previous+" grounded="+player.IsPlayerGrounded());
        foreach(var f in Walk("Spawn to pier",0,1))yield return f;
        foreach(var f in Walk("Post and tea",0,1))yield return f;
        if(TestGroup!=""){
            foreach(var f in Hands(TestGroup))yield return f;
            yield break;
        }
        foreach(var f in Walk("Get the book"))yield return f;
        foreach(var f in PointClick(book.GetComponent<Collider>().bounds.center,1,false,32))yield return f;
        Require(book.IsHeld&&paper.GetVector("_Collected")==Vector4.zero,"Long grab holds the book without stamping it");
        foreach(var f in Seal(0))yield return f;
        foreach(var f in Walk("Post and tea",2,4))yield return f;
        foreach(var f in Walk("Wind chime boardwalk"))yield return f;
        foreach(var f in Walk("Wind chime seats",0,4))yield return f;
        foreach(var f in Walk("Stamp the bell"))yield return f;
        foreach(var f in Seal(1))yield return f;
        foreach(var f in Walk("Stamp the bell",2,0))yield return f;
        foreach(var f in Walk("Wind chime seats",4,0))yield return f;
        foreach(var f in Walk("Wind chime boardwalk",4,0))yield return f;
        foreach(var f in Walk("Post and tea",4,0))yield return f;
        foreach(var f in Walk("Platform to the port",0,2))yield return f;
        foreach(var f in Walk("Kazemachi alley",0,2))yield return f;
        foreach(var f in Walk("Stamp the lane"))yield return f;
        foreach(var f in Seal(2))yield return f;
        foreach(var f in Walk("Kazemachi alley",2,4))yield return f;
        foreach(var f in Walk("Garden stepping stones",0,1))yield return f;
        foreach(var f in Walk("Pond to south quay",0,2))yield return f;
        foreach(var f in Walk("Stamp the garden"))yield return f;
        foreach(var f in Seal(3))yield return f;
        foreach(var f in PointClick(plan.seals[3].Position,2))yield return f;
        Require(!book.IsHeld && Vector3.Distance(book.transform.position,plan.passport.Position)<.05f && paper.GetVector("_Collected")==Vector4.one,
            "Right click returns the completed guide to the post office");
        foreach(var f in Walk("Pond to south quay",3,5))yield return f;
        foreach(var f in Walk("Landing and bench",2,0))yield return f;
        foreach(var f in Walk("Platform to the port",4,0))yield return f;
        foreach(var f in Walk("Spawn to pier",1,2))yield return f;
        foreach(var f in Walk("Board the train",0,2))yield return f;
        foreach(var f in Walk("Coach aisle"))yield return f;
        foreach(var f in Walk("Coach aisle",1,0))yield return f;
        foreach(var f in Walk("Board the train",2,0))yield return f;
        foreach(var f in Walk("Spawn to pier",2,6))yield return f;
        foreach(var f in Walk("Spawn to pier",6,1))yield return f;
        foreach(var f in Walk("Post and tea",0,2))yield return f;
        foreach(var f in Walk("Tea aisle",0,2))yield return f;
        foreach(var f in Walk("Tea aisle",3,3))yield return f;
        foreach(var f in PointClick(plan.leaves[1].Position))yield return f;
        var journal=GameObject.Find("17 Field notes/Journal").GetComponent<MeshRenderer>().sharedMaterial;
        Require(Mathf.Abs(journal.GetFloat("_Spread")-1)<.01f,"Read the second journal entry via the right page");
        Snapshot("Journal");
        foreach(var f in PointClick(plan.leaves[0].Position))yield return f;
        Require(Mathf.Abs(journal.GetFloat("_Spread"))<.01f,"Return to the first entry via the left page");
        foreach(var f in Walk("Tea aisle",3,0))yield return f;
        foreach(var f in Walk("Post and tea",2,1))yield return f;
        foreach(var f in Walk("Mirror"))yield return f;
        foreach(var f in Walk("Mirror",2,0))yield return f;
        foreach(var f in Walk("Quiet room"))yield return f;
        foreach(var f in Walk("Quiet room",5,0))yield return f;
        foreach(var f in Walk("Post and tea",1,2))yield return f;
        foreach(var f in Walk("Tea aisle",0,1))yield return f;
        var cup=GameObject.Find("Hold Sora").GetComponent<VRCPickup>();
        foreach(var f in PointClick(cup.GetComponent<Collider>().bounds.center,1,true))yield return f;
        Require(cup.IsHeld,"Hold white cup with left button");
        Vector3 centre=cup.transform.position;
        Material tea=cup.transform.Find("Liquid").GetComponent<MeshRenderer>().sharedMaterial;
        float wave=0;
        for(int f=0;f<34;f++){
            Aim(centre+Vector3.up*Mathf.SmoothStep(0,.49f,f/16f)+Vector3.forward*(.14f*Mathf.Sin(f*.18f)));
            yield return 0;
            Vector4 surface=tea.GetVector("_Motion");
            wave=Mathf.Max(wave,new Vector2(surface.x,surface.y).magnitude);
        }
        Snapshot("Tea");
        Require(cup.IsHeld&&cup.transform.position.y>centre.y+.09f&&wave>.04f,
            "Lift with the desktop hand, liquid slope peak "+wave.ToString("F3")+"; lift "+(cup.transform.position.y-centre.y).ToString("F3")+" m");
        Button(0);
        for(int f=0;f<15;f++)yield return 0;
        Require(cup.IsHeld&&Mathf.Abs(tea.GetFloat("_Fill")-1f)<.001f,"Long initial grab keeps the cup in hand without sipping");
        var vapour=cup.transform.Find("Vapour").gameObject;
        foreach(int servings in new[]{3,2,1,0,4}){
            foreach(var f in UseHeld())yield return f;
            float level=tea.GetFloat("_Fill");
            Require(cup.IsHeld&&Mathf.Abs(level-.25f*servings)<.001f&&vapour.activeSelf==(servings>0),
                "White tea servings "+servings+"/4, actual fill "+level.ToString("F3")+", steam "+vapour.activeSelf);
            if(servings==3)Snapshot("TeaSip");
        }
        foreach(var f in Hang(cup))yield return f;
    }
    static void Tick(){
        try{
            if(EditorApplication.timeSinceStartup-start>240)throw new TimeoutException();
            if(!EditorApplication.isPlaying||Time.frameCount==last||!ClientSimMain.HasInstance()||
                Networking.LocalPlayer==null||!Networking.IsNetworkSettled)return;
            last=Time.frameCount;
            if(runner==null)runner=Journey().GetEnumerator();
            if(checks>0){
                Vector3 current=player.GetPosition();
                float delta=Vector3.Distance(current,previous);
                // SDK stations move the player to their authored entry/exit anchor.
                // Never count such a move as part of the walked route.
                if((delta>.5f&&!IsRingAnchorChange(previous,current))||current.y<(TestGroup.Contains("Wade")?-2.08f:TestGroup=="Tracks"?-.61f:-.2f))throw new Exception("Position discontinuity "+previous+" -> "+current);
                previous=current;
                if(delta<=.5f)distance+=delta;
                samples++;
            }
            if(runner.MoveNext()){PrintFrame();return;}
            if(cut>=0)throw new Exception("Incomplete recording of "+cut);
            Log(checks+" checks, "+samples+" movement samples, "+distance.ToString("F1")+" m. Failed checks: 0");
            Stop(0);
        }catch(Exception e){Log("FAIL   "+e);if(player!=null)Snapshot("LastTarget");Stop(52);}
    }
    static void Stop(int code){
        EditorApplication.update-=Tick;
        Time.captureFramerate=0;
        if(keys!=null)InputSystem.RemoveDevice(keys);
        if(mouse!=null)InputSystem.RemoveDevice(mouse);
        if(original)InputSystem.settings=original;
        if(testSettings)UnityEngine.Object.DestroyImmediate(testSettings);
        SessionState.SetInt(KeyName+".code",code);
        EditorApplication.ExitPlaymode();
    }
}
#endif
