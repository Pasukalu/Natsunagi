using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using UdonSharp;
using UdonSharpEditor;
using System.Linq;
using UnityEditor.SceneManagement;

public static class NagiWalk
{
    [MenuItem("Natsunagi/Walk in ClientSim")]
    public static void Run()
    {
        if(EditorApplication.isPlayingOrWillChangePlaymode)return;
        if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        EditorApplication.update+=WhenReady;
    }
    static void WhenReady()
    {
        if(EditorApplication.isCompiling||EditorApplication.isUpdating)return;
        EditorApplication.update-=WhenReady;
        Debug.Log("NAGI Walk ready. Entering ClientSim.");
        if(Application.isBatchMode)NagiSimulation.Run();
        else EditorApplication.EnterPlaymode();
    }
    [InitializeOnLoadMethod]
    static void ListenForExit()
    {
        EditorApplication.playModeStateChanged+=s=>{
            if(s!=PlayModeStateChange.EnteredEditMode || UnityEngine.SceneManagement.SceneManager.GetActiveScene().path!=IslandAssets.SceneFile) return;
            foreach(var guid in AssetDatabase.FindAssets("t:Material",new[]{"Assets/Nagi/Generated"})){
                var material=AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(guid));
                if(!material)continue;
                foreach(string key in new[]{"_Twilight","_Sunset","_Turn","_Spread","_Page","_Leaf","_ToPage","_Draw"})
                    if(material.HasProperty(key))material.SetFloat(key,0);
                if(material.HasProperty("_Feast"))material.SetFloat("_Feast",-1);
                if(material.HasProperty("_BedLight"))material.SetFloat("_BedLight",1);
                if(material.HasProperty("_StepA")){
                    material.SetVector("_StepA",new Vector4(0,0,10,0));material.SetVector("_StepB",new Vector4(0,0,10,0));
                }
                if(material.HasProperty("_Hanabi"))NagiFestival.SetPreview(material,null,-1f);
                if(material.HasProperty("_Fill"))material.SetFloat("_Fill",1);
                if(material.HasProperty("_Motion"))material.SetVector("_Motion",Vector4.zero);
                if(material.HasProperty("_Collected"))material.SetVector("_Collected",Vector4.zero);
                if(material.HasProperty("_Stroke"))material.SetVector("_Stroke",Vector4.zero);
                if(material.HasProperty("_Gust"))material.SetVector("_Gust",Vector4.zero);
            }
        };
    }
}

public static class NagiOpen
{
    public static void Run()
    {
        UnityEditor.SceneManagement.EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        EditorApplication.delayCall+=()=>{
            var view=SceneView.lastActiveSceneView;
            if(!view)return;
            var eye=new Vector3(5.76f,1.53f,6.15f);
            var dir=new Vector3(-1.14f,1.66f,2.06f)-eye;
            view.orthographic=false;
            view.sceneLighting=true;
            view.drawGizmos=false;
            view.LookAtDirect(eye+dir.normalized*4.3f,Quaternion.LookRotation(dir),2.15f);
            view.Repaint();
        };
    }
}
public static class NagiPrepare
{
    public static void Run()
    {
        foreach(string name in new[]{"NagiSwitch","NagiTea","NagiJournal","NagiClock","NagiFurin","NagiHanko","NagiWalkbook","NagiMugi","NagiDrink","NagiFan","NagiChoice","NagiViewer","NagiWiper","NagiRemote","NagiDock","NagiShore","NagiHanabi","NagiComfort","NagiKori","NagiWorkshop","NagiCinema"}){
        string path = "Assets/Nagi/Runtime/"+name;
        var a = AssetDatabase.LoadAssetAtPath<UdonSharpProgramAsset>(path+".asset");
        if (!a)
        {
            a = ScriptableObject.CreateInstance<UdonSharpProgramAsset>();
            a.sourceCsScript = AssetDatabase.LoadAssetAtPath<MonoScript>(path+".cs");
            AssetDatabase.CreateAsset(a, path+".asset");
            AssetDatabase.SaveAssets();
        }
        }
        UdonSharp.Compiler.UdonSharpCompilerV1.CompileSync();
        AssetDatabase.SaveAssets();
        Debug.Log("NAGI SETUP " + Application.unityVersion + " " + SystemInfo.graphicsDeviceName
          + " win64=" + BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone,BuildTarget.StandaloneWindows64)
          + " droid=" + BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android,BuildTarget.Android));
        var types = new [] {typeof(VRC.SDK3.Components.VRCPickup), typeof(VRC.SDK3.Components.VRCSceneDescriptor),
         typeof(VRC.SDK3.Components.VRCObjectSync),typeof(VRC.SDK3.Components.VRCMirrorReflection)};
        foreach(var t in types)
          Debug.Log("NAGI TYPE "+t+" "+string.Join(" ",t.GetFields().Select(f=>f.FieldType.Name+"."+f.Name)));
    }
}
