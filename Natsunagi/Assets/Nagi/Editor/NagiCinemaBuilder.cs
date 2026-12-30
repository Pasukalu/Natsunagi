using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.Events;
using UdonSharpEditor;
using VRC.SDK3.Components;
using VRC.SDK3.Video.Components.AVPro;
using VRC.Udon;
using static IslandAssets;
using Object=UnityEngine.Object;

public static partial class NagiAssemble {
    static Color InkColor(string html){
        if(!ColorUtility.TryParseHtmlString("#"+html,out var result))throw new Exception(html);
        return result;
    }
    static RectTransform Tile(Transform parent,string label,float x,float y,float width,float height){
        var go=new GameObject(label,typeof(RectTransform));
        go.layer=5;
        var t=(RectTransform)go.transform;t.SetParent(parent,false);
        t.anchoredPosition=new Vector2(x,y);t.sizeDelta=new Vector2(width,height);
        return t;
    }
    static Image Paper(RectTransform t,string color,bool hit=false){
        var img=t.gameObject.AddComponent<Image>();img.color=InkColor(color);img.raycastTarget=hit;
        return img;
    }
    static Text TypeLine(Transform parent,string text,float x,float y,float w,float h,int size,string c,TextAnchor anchor=TextAnchor.MiddleCenter){
        var t=Tile(parent,"Ink",x,y,w,h).gameObject.AddComponent<Text>();
        t.font=AssetDatabase.LoadAssetAtPath<Font>(Art+"NagiCinema.ttf");
        if(!t.font)throw new Exception("Missing cinema typeface");
        t.fontSize=size;t.alignment=anchor;t.color=InkColor(c);t.supportRichText=false;
        t.raycastTarget=false;t.horizontalOverflow=HorizontalWrapMode.Overflow;t.verticalOverflow=VerticalWrapMode.Overflow;
        t.text=text;return t;
    }
    static RectTransform FilmCanvas(Transform parent,string name,Vector3 position,Vector2 dimensions,float scale,bool interactive){
        var t=Tile(parent,name,0,0,dimensions.x,dimensions.y);
        t.SetPositionAndRotation(position,Quaternion.identity);
        t.localScale=Vector3.one*scale;
        var canvas=t.gameObject.AddComponent<Canvas>();canvas.renderMode=RenderMode.WorldSpace;
        if(interactive){
            // UI layer 5 only accepts rays while the VRChat menu is open.
            t.gameObject.layer=LayerMask.NameToLayer("Interactive");
            t.gameObject.AddComponent<GraphicRaycaster>();
            t.gameObject.AddComponent<VRCUiShape>();
        }
        return t;
    }
    static void Cinema(){
        var panel=Object.FindObjectOfType<NagiRemote>(true);
        var centre=plan.roomMirror.Position;
        var root=Node("Nagi Cinema",null,centre+new Vector3(-.89f,-.970f,-.012f),Quaternion.identity);
        root.layer=8;
        Block(root,new Vector3(.477f,.115f,.036f),true);
        var hit=Block(root,new Vector3(2.35f,1.53f,.015f),true);
        hit.center=centre-root.transform.position;
        var v=root.AddComponent<VRCAVProVideoPlayer>();
        var setup=new SerializedObject(v);
        setup.FindProperty("maximumResolution").intValue=1080;
        setup.FindProperty("autoPlay").boolValue=false;
        setup.FindProperty("loop").boolValue=false;
        setup.ApplyModifiedPropertiesWithoutUndo();
        var ctrl=root.AddUdonSharpComponent<NagiCinema>();ctrl.player=v;ctrl.pictureHit=hit;
        ctrl.remote=panel;
        ctrl.music=Object.FindObjectsOfType<NagiSwitch>(true).Single(s=>s.mode==6);
        panel.cinema=ctrl;
        var sound=Node("Cinema speaker",root.transform,centre-Vector3.forward*.05f,Quaternion.identity);
        var a=sound.AddComponent<AudioSource>();
        a.playOnAwake=false;a.volume=.60f;a.spatialBlend=.84f;a.dopplerLevel=0;a.priority=58;
        a.minDistance=1.25f;a.maxDistance=6.8f;a.rolloffMode=AudioRolloffMode.Linear;
        var sp=sound.AddComponent<VRCAVProVideoSpeaker>();
        var spSetup=new SerializedObject(sp);
        spSetup.FindProperty("videoPlayer").objectReferenceValue=v;
        spSetup.FindProperty("mode").intValue=0;
        spSetup.ApplyModifiedPropertiesWithoutUndo();
        var audio=sound.AddComponent<VRCSpatialAudioSource>();
        audio.Gain=5f;audio.Far=6.8f;audio.Near=1.25f;audio.VolumetricRadius=.85f;
        audio.EnableSpatialization=true;audio.UseAudioSourceVolumeCurve=true;
        ctrl.speaker=a;
        // Align the video with the existing visible paper. The lower strip holds controls.
        var screen=Node("Cinema screen",root.transform,centre+new Vector3(0,.1235f,-.006f),Quaternion.identity);
        var sdk=AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDir+"VideoPlayers/UdonSyncPlayer (AVPro).prefab");
        var mesh=Object.Instantiate(sdk.GetComponentInChildren<MeshFilter>().sharedMesh);
        mesh.name="Cinema plane";
        screen.AddComponent<MeshFilter>().sharedMesh=Save(mesh,Gen+"Cinema plane.asset");
        screen.transform.localScale=new Vector3(2.392f,1.3455f,1);
        var renderer=screen.AddComponent<MeshRenderer>();
        renderer.receiveShadows=false;renderer.shadowCastingMode=ShadowCastingMode.Off;
        var shader=Shader.Find("Natsunagi/Cinema");
        if(!shader||ShaderUtil.ShaderHasError(shader))throw new Exception("Cinema shader not compiled");
        var material=new Material(shader){name="Cinema",enableInstancing=true};
        renderer.sharedMaterial=Save(material,Gen+"Cinema.mat");
        var output=screen.AddComponent<VRCAVProVideoScreen>();
        var os=new SerializedObject(output);
        os.FindProperty("videoPlayer").objectReferenceValue=v;
        os.FindProperty("materialIndex").intValue=0;
        os.FindProperty("textureProperty").stringValue="_MainTex";
        os.FindProperty("useSharedMaterial").boolValue=false;
        os.ApplyModifiedPropertiesWithoutUndo();
        ctrl.screen=screen;screen.SetActive(false);
        var plaque=FilmCanvas(root.transform,"Cinema plaque",root.transform.position-Vector3.forward*.015f,new Vector2(480,106),.001f,false);
        ctrl.plaque=plaque.gameObject;
        Paper(plaque,"633F2B");
        Paper(Tile(plaque,"Rim",0,0,465,92),"F0D195");
        var sign=Tile(plaque,"Enamel",0,0,458,85);Paper(sign,"173D45");
        TypeLine(sign,"C I N E M A",-92,0,220,72,29,"F4CE8D");
        Paper(Tile(sign,"Divider",13,0,2,47),"D1AF78");
        ctrl.entry=TypeLine(sign,"一起看",112,0,209,76,38,"FFF3D6");
        var ui=FilmCanvas(root.transform,"Cinema controls",centre+new Vector3(0,-.673f,-.014f),new Vector2(1600,166),.001495f,true);
        ctrl.controls=ui.gameObject;
        Paper(ui,"102F39",true);
        Paper(Tile(ui,"Gold line",0,81,1600,4),"D3AB66");
        TypeLine(ui,"夏凪放映室",-673,37,232,52,34,"F3D390");
        var input=Tile(ui,"Video URL",-154,37,766,58);
        var bg=Paper(input,"FDF4DF",true);
        var field=input.gameObject.AddComponent<VRCUrlInputField>();
        var text=TypeLine(input,"",0,0,730,50,29,"122C35",TextAnchor.MiddleLeft);
        var guide=TypeLine(input,"粘贴视频链接   https://",0,0,730,50,28,"587078",TextAnchor.MiddleLeft);
        field.textComponent=text;field.placeholder=guide;field.targetGraphic=bg;
        field.contentType=VRCUrlInputField.ContentType.Standard;field.lineType=VRCUrlInputField.LineType.SingleLine;
        field.characterLimit=4096;field.customCaretColor=true;field.caretColor=InkColor("B1533C");
        field.caretWidth=3;field.selectionColor=new Color(.35f,.67f,.73f,.39f);
        field.navigation=new Navigation{mode=Navigation.Mode.None};
        ctrl.address=field;
        ctrl.status=TypeLine(ui,"粘贴视频链接，开始一起看",563,38,448,56,26,"F5EAD7");
        ctrl.timeLabel=TypeLine(ui,"--:--  /  --:--",-116,-39,231,52,26,"E9DFC9");
        ctrl.volumeLabel=TypeLine(ui,"60%",443,-39,108,51,27,"F7EFD8");
        TypeLine(ui,"个人音量",213,-39,146,48,26,"ADD0D2");
        Paper(Tile(ui,"Split",124,-40,2,45),"53777A");
        var actions=new System.Collections.Generic.List<Button>();
        Text Key(string id,string label,float x,float y,float width,string tone="22525C",string ink="FFF5E3"){
            var p=Tile(ui,id,x,y,width,56);
            var img=Paper(p,tone,true);
            var b=p.gameObject.AddComponent<Button>();actions.Add(b);
            b.targetGraphic=img;b.navigation=new Navigation{mode=Navigation.Mode.None};
            var colors=b.colors;colors.highlightedColor=new Color(1.34f,1.3f,1.23f);
            colors.pressedColor=new Color(.76f,.74f,.72f);colors.fadeDuration=.08f;b.colors=colors;
            return TypeLine(p,label,0,0,width-5,52,28,ink);
        }
        Key("LoadFilm","放映",305,37,124,"F1CA86","142E36");
        ctrl.status.rectTransform.anchoredPosition=new Vector2(582,38);
        ctrl.status.rectTransform.sizeDelta=new Vector2(407,56);
        ctrl.playLabel=Key("TogglePlay","暂停",-718,-39,124,"BB543B");
        Key("BackTen","-10 秒",-581,-39,128);
        Key("AheadTen","+10 秒",-439,-39,130);
        Key("StopFilm","停止",-305,-39,111);
        Key("Resync","重连",59,-39,103);
        Key("LocalDown","–",338,-39,77);
        Key("LocalUp","+",547,-39,77);
        ctrl.muteLabel=Key("LocalMute","静音",649,-39,103);
        Key("CloseScreen","×",747,-39,68,"754039");
        var udon=BakeUdon(ctrl);
        udon.proximity=3.8f;udon.interactText="一起看视频 · 同步放映 / 收起";
        BakeUdon(panel);
        foreach(var b in actions){
            UnityEventTools.AddStringPersistentListener(b.onClick,udon.SendCustomEvent,b.name);
            EditorUtility.SetDirty(b);
        }
        ui.gameObject.SetActive(false);
    }
}