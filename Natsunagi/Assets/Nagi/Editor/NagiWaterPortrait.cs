using System;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using VRC.SDK3.Components;
using static IslandAssets;
using Object=UnityEngine.Object;
public static partial class NagiAssemble {
    static GameObject Portrait(string name, Vector3 centre, Vector2 extent, int mode) {
        var go=Template("VRCMirror",Group("Local water light").transform);
        go.name=name;
        Object.DestroyImmediate(go.GetComponent<BoxCollider>());
        go.layer=4;
        go.transform.SetPositionAndRotation(centre,Quaternion.Euler(90f,0,0));
        go.transform.localScale=new Vector3(extent.x,extent.y,1);
        var mirror=go.GetComponent<VRCMirrorReflection>();
        mirror.m_DisablePixelLights=true;
        mirror.TurnOffMirrorOcclusion=true;
        mirror.m_ReflectLayers=(1<<9)|(1<<18);
        var so=new SerializedObject(mirror);
        so.FindProperty("cameraClearFlags").intValue=2;
        so.FindProperty("customClearColor").colorValue=Color.clear;
        so.FindProperty("mirrorResolution").intValue=1024;
        so.FindProperty("maximumAntialiasing").intValue=2;
        so.ApplyModifiedPropertiesWithoutUndo();
        var s=Shader.Find("Natsunagi/Water Portrait"+(mode==0?"":mode==1?" Paving":" Pond"));
        if(!s||ShaderUtil.ShaderHasError(s))throw new Exception("Invalid surface portrait");
        so.Update(); so.FindProperty("customShader").objectReferenceValue=s; so.ApplyModifiedPropertiesWithoutUndo();
        var m=new Material(s){name=name,enableInstancing=true};
        m.SetFloat("_Mode",mode); m.SetFloat("_SurfaceDepth",mode==2?4:8);
        m.SetFloat("_Gate",mode==0?64:mode==1?32:0);
        m.SetTexture("_Grain",Map("Cedar"));
        m.renderQueue=mode==0?2458:mode==1?2466:2989;
        m=Save(m,Gen+name+".mat");
        colors[name]=m;
        var renderer=go.GetComponent<MeshRenderer>();
        renderer.sharedMaterial=m;
        renderer.shadowCastingMode=ShadowCastingMode.Off;
        renderer.receiveShadows=false;
        renderer.allowOcclusionWhenDynamic=false;
        go.SetActive(false);
        return go;
    }
    static void WaterLight(NagiShore shore) {
        shore.seaPortrait=Portrait("Tide portrait",new Vector3(.4f,-1.177f,0),new Vector2(57,86),0);
        shore.rainPortrait=Portrait("Rain portrait",new Vector3(-4.7f,.0038f,-7.98f),new Vector2(24.05f,29.4f),1);
        shore.koiPortrait=Portrait("Koi portrait",new Vector3(-14.293f,.209f,-16.417f),new Vector2(3.82f,3.12f),2);
    }
}

