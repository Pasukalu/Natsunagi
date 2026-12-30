#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using System;
using System.Linq;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using UnityEngine.Video;
using VRC.SDKBase;
using VRC.SDK3.Components;
using VRC.Udon;

public static class NagiCinemaProof {public static void Run()=>NagiStroll.Begin("CinemaProof");}
public static partial class NagiStroll {
    static IEnumerable<int> CinemaProof(){
        foreach(var f in Walk("Quiet room",0,3))yield return f;
        foreach(var f in To(-5.8f,-3.33f))yield return f;
        var panel=Find("Nagi Cinema");
        var u=panel.GetComponent<UdonBehaviour>();
        var ui=panel.transform.Find("Cinema controls").gameObject;
        var screen=panel.transform.Find("Cinema screen").gameObject;
        var speaker=panel.GetComponentInChildren<AudioSource>(true);
        var field=ui.GetComponentInChildren<VRCUrlInputField>(true);
        var buttons=ui.GetComponentsInChildren<Button>(true);
        var eye=V(-5.84f,1.405f,-3.53f);var goal=plan.roomMirror.Position;
        void Shot(string tag){
            Canvas.ForceUpdateCanvases();
            NagiWalkProbe.Shot(tag,eye,Quaternion.LookRotation(goal-eye),49f,"Cinema");
        }
        bool Flag(string name)=>(bool)u.GetProgramVariable(name);
        void ClickButton(string name){buttons.Single(b=>b.name==name).onClick.Invoke();}
        Require(!ui.activeSelf&&!screen.activeSelf&&!Flag("watching")&&buttons.Length==10,"Artwork on entry, ten controls, no video");
        Shot("01 Print");
        foreach(var f in PointClick(goal))yield return f;
        Require(ui.activeInHierarchy&&Flag("watching")&&!screen.activeSelf,"Click painting opens movie controls without replacing art");
        if(!ui.activeInHierarchy)yield break;
        Shot("02 Open");
        Require(ui.GetComponent<GraphicRaycaster>()&&ui.GetComponent<VRCUiShape>()&&field.interactable,"Raycaster and editable VRC URL");
        Require(buttons.All(b=>b.onClick.GetPersistentEventCount()==1&&b.onClick.GetPersistentTarget(0)==u),"Ten persistent events dispatch to cinema");
        ClickButton("LoadFilm");yield return 0;
        Require(!Flag("activeFilm")&&!Flag("loading"),"Reject empty URL without touching room state");
        var plus=buttons.Single(b=>b.name=="LocalUp");
        for(int i=0;i<10;i++){Aim(plus.transform.position);yield return 0;}
        // Batch mode has no native mouse. Check ClientSim filtering before dispatching uGUI events.
        var es=EventSystem.current;
        var mod=es.currentInputModule;
        var data=new PointerEventData(es){position=mod.inputOverride.mousePosition};
        var hits=new List<RaycastResult>();
        es.RaycastAll(data,hits);
        var filter=mod.GetType().GetMethod("ShouldUseRaycastResult",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
        Require(hits.Count>0&&hits[0].gameObject==plus.gameObject&&filter!=null&&(bool)filter.Invoke(mod,new object[]{hits[0]}),"ClientSim accepts centre ray on volume plus");
        data.pointerCurrentRaycast=hits[0];
        var target=hits[0].gameObject;
        ExecuteEvents.Execute(target,data,ExecuteEvents.pointerDownHandler);
        yield return 0;
        ExecuteEvents.Execute(target,data,ExecuteEvents.pointerUpHandler);
        ExecuteEvents.Execute(target,data,ExecuteEvents.pointerClickHandler);
        yield return 0;
        Require(Mathf.Abs(speaker.volume-.7f)<.01f,"World-space volume plus responds to dispatched pointer events");
        yield return 0;
        Require(Mathf.Abs(speaker.volume-.7f)<.01f,"Volume up local");
        ClickButton("LocalDown");ClickButton("LocalMute");yield return 0;
        Require(speaker.mute&&speaker.volume==0,"Mute local");
        ClickButton("LocalMute");yield return 0;
        Require(!speaker.mute&&Mathf.Abs(speaker.volume-.6f)<.01f,"Unmute to previous volume");
        // ClientSim has no AVPro decoder. Drive URL and transport against its stub only.
        field.SetUrl(new VRCUrl("https://example.invalid/cinema.mp4"));
        ClickButton("LoadFilm");yield return 0;
        Require(Flag("activeFilm")&&Flag("loading")&&Read(panel,"edition")==1,"Submit VRC URL to AVPro stub");
        Shot("03 Connecting");
        ClickButton("CloseScreen");yield return 0;
        Require(Flag("activeFilm")&&!ui.activeSelf&&!screen.activeSelf,"Leaving locally preserves shared state");
        foreach(var f in PointClick(Hit("Nagi Cinema")))yield return f;
        Require(ui.activeInHierarchy&&Flag("queued"),"Reopen via plaque respects the URL limit");
        for(int j=0;j<193&&!Flag("loading");j++)yield return 0;
        Require(Flag("loading"),"Queued local join loads after cooldown");
        u.SendCustomEvent("_onVideoReady");yield return 0;
        Require(screen.activeInHierarchy&&Flag("ready"),"Ready callback reveals display");
        // Render a local file onto a temporary clone of the real screen material.
        // This probe is never serialized. It tests the UV, aspect and visibility only.
        var r=screen.GetComponent<MeshRenderer>();
        var prev=r.sharedMaterial;
        var mat=new Material(prev);r.sharedMaterial=mat;
        var go=new GameObject("Editor only playback sample");
        var movie=go.AddComponent<VideoPlayer>();
        movie.playOnAwake=false;movie.audioOutputMode=VideoAudioOutputMode.None;
        movie.renderMode=VideoRenderMode.APIOnly;
        movie.source=VideoSource.Url;movie.url=Path.GetFullPath("../Gallery/Hanabi.mp4");
        movie.Prepare();
        for(int i=0;i<300&&!movie.isPrepared;i++)yield return 0;
        if(movie.isPrepared){
            movie.time=6.87;movie.Play();
            for(int i=0;i<160&&(movie.frame<170||movie.texture==null);i++)yield return 0;
            long start=movie.frame;
            for(int i=0;i<12;i++)yield return 0;
            if(movie.texture!=null){
                mat.mainTexture=movie.texture;
                Shot("04 Projection");
                Require(movie.frame>start&&movie.texture.width==1920&&movie.texture.height==1080,"Local 1080p decoder advanced on screen, independent of AVPro");
            }
        }
        movie.Stop();r.sharedMaterial=prev;UnityEngine.Object.Destroy(go);UnityEngine.Object.Destroy(mat);
        ClickButton("Resync");yield return 0;
        ClickButton("StopFilm");yield return 0;
        Require(!screen.activeSelf&&!Flag("activeFilm")&&ui.activeSelf,"Room stop returns to print");
        ClickButton("CloseScreen");yield return 0;
        Require(!Flag("watching")&&!ui.activeSelf&&panel.GetComponents<BoxCollider>().All(b=>b.enabled),"Close returns control to painting");
        Shot("05 Restore");
        foreach(var f in PointClick(goal))yield return f;
        var rem=Find("Handset").GetComponent<UdonBehaviour>();
        rem.SendCustomEvent("Refresh");
        var bedroom=UnityEngine.Object.FindObjectsOfType<VRCMirrorReflection>(true).Single(m=>m.name=="Bedroom mirror").gameObject;
        rem.SetProgramVariable("inRoom",true);
        var pad=rem.transform;
        var old=pad.position;pad.position=V(-5.78f,1.1f,-2.42f);
        rem.SendCustomEvent("Mirror");
        yield return 0;
        Require(bedroom.activeSelf&&!ui.activeSelf,"Switching to mirror closes cinema locally");
        u.Interact();yield return 0;
        Require(!bedroom.activeSelf&&ui.activeSelf,"Opening cinema closes bedroom mirror");
        pad.position=old;u.SendCustomEvent("CloseScreen");
    }
}
#endif