#if UNITY_EDITOR && VRC_SDK_VRCSDK3 && UDON
using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using VRC.Core;
using VRC.Editor;
using VRC.SDKBase.Editor;
using VRC.SDKBase.Editor.BuildPipeline;
using VRC.SDK3.Editor;

// Test bundles only. Publishing, credentials and world ownership stay in the SDK UI.
public static class NagiBuild
{
    static VRCSdkControlPanel panel;
    static double began;
    static bool running;
    static string DirectoryForTarget()
    {
        var target=EditorUserBuildSettings.activeBuildTarget;
        if(target!=BuildTarget.Android && target!=BuildTarget.StandaloneWindows64)
            throw new InvalidOperationException("Unsupported world build target "+target);
        return Path.GetFullPath("../Builds/"+(target==BuildTarget.Android?"Android":"Windows"));
    }
    static void Guard()
    {
        if(running && EditorApplication.timeSinceStartup-began>840){
            Debug.LogError("NAGI Timeout waiting for world builder");
            EditorApplication.Exit(44);
        }
    }
    public static void Run()
    {
        if(!Application.isBatchMode)throw new Exception("Use the SDK panel for interactive builds.");
        EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        began=EditorApplication.timeSinceStartup;
        running=true;
        EditorApplication.update+=Guard;
        EditorApplication.delayCall+=Build;
    }
    static async void Build()
    {
        int exit=0;
        try{
            var dir=DirectoryForTarget();
            Directory.CreateDirectory(dir);
            Debug.Log("NAGI Starting SDK build "+EditorUserBuildSettings.activeBuildTarget+" -> "+dir);
            panel=ScriptableObject.CreateInstance<VRCSdkControlPanel>();
            await Task.Delay(350);
            var builder=new VRCSdkControlPanelWorldBuilder();
            builder.RegisterBuilder(panel);
            if(!builder.IsValidBuilder(out var reason))throw new Exception(reason);
            VRC_SdkBuilder.ActiveBuildType=VRC_SdkBuilder.BuildType.Test;
            builder.OnSdkBuildError+=(_,msg)=>Debug.LogError("NAGI SDK "+msg);
            builder.OnSdkBuildStart+=(_,o)=>Debug.Log("NAGI SDK validation passed");
            string bundle=await builder.Build();
            if(!File.Exists(bundle))throw new FileNotFoundException("No SDK output",bundle);
            string final=Path.Combine(dir,"Natsunagi.vrcw");
            File.Copy(bundle,final,true);
            // VRChat exports a scene bundle without the optional Unity .manifest.
            // Actually load the copy, validate its scene directory and fingerprint the delivered bytes.
            string scene = NagiReadback.Inspect(final);
            string hash;
            using(var input=File.OpenRead(final))
            using(var sha=System.Security.Cryptography.SHA256.Create())
                hash=BitConverter.ToString(sha.ComputeHash(input)).Replace("-","");
            Debug.Log("NAGI SDK BUNDLE "+final+" bytes="+new FileInfo(final).Length+" sha256="+hash);
            File.WriteAllText(Path.Combine(dir,"Build.txt"),String.Join(Environment.NewLine,new[]{
                "夏凪郵便局   •   NATSUNAGI",
                "VRChat Worlds SDK "+UnityEditor.PackageManager.PackageInfo.FindForAssetPath("Packages/com.vrchat.worlds").version,
                "Unity "+Application.unityVersion,
                "BuildTarget "+EditorUserBuildSettings.activeBuildTarget,
                "Natsunagi.vrcw   "+new FileInfo(final).Length+" bytes",
                "Scene "+scene,"SHA256 "+hash,
                "Local world bundle. No upload or blueprint ID."}));
        }
        catch(Exception ex){
            Debug.LogException(ex);exit=11;
        }
        finally{
            running=false;
            EditorApplication.update-=Guard;
            VRC_SdkBuilder.ActiveBuildType=VRC_SdkBuilder.BuildType.None;
            EditorApplication.Exit(exit);
        }
    }
}
public static class NagiReadback
{
    public static void Run()
    {
        var os=EditorUserBuildSettings.activeBuildTarget==BuildTarget.Android?"Android":"Windows";
        Inspect(Path.GetFullPath("../Builds/"+os+"/Natsunagi.vrcw"));
    }
    public static string Inspect(string path)
    {
        var bundle=AssetBundle.LoadFromFile(path);
        if(!bundle)throw new InvalidDataException("Unity failed to load "+path);
        try {
            var scenes=bundle.GetAllScenePaths();
            if(!bundle.isStreamedSceneAssetBundle || scenes.Length!=1)
                throw new InvalidDataException("Expected one world scene");
            Debug.Log("NAGI Bundle readback "+scenes[0]+" / "+bundle.name);
            return scenes[0];
        }
        finally {bundle.Unload(true);}
    }
}
#endif
