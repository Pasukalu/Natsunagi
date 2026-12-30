using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.Rendering;
using static IslandAssets;
using Object=UnityEngine.Object;

// Only the koi pond and stone basin use local hemisphere bakes.
// Road and sea use the world-space reflection meshes from Tools/water.py.
public static class NagiReflections
{
    const int Cell=512,Side=2,Size=Cell*Side,Height=Cell*4,FaceSize=640;
    static readonly Vector3[] Origins={
        new Vector3(-14.293f,.242f,-16.417f),
        new Vector3(-15.533f,.449f,-12.931f)
    };
    static readonly Vector3[] Axes={Vector3.right,Vector3.left,Vector3.forward,Vector3.back,Vector3.up};
    static readonly Quaternion[] Views=Axes.Select(a=>Quaternion.LookRotation(a,a.y>.5f?Vector3.back:Vector3.up)).ToArray();
    static int[] Lookup(){
        int[] idx=new int[Cell*Cell];
        var inverse=Views.Select(Quaternion.Inverse).ToArray();
        for(int y=0;y<Cell;y++)for(int x=0;x<Cell;x++){
            float u=Mathf.Clamp((x+.5f-8)/(Cell-16),0,1)*2-1;
            float v=Mathf.Clamp((y+.5f-8)/(Cell-16),0,1)*2-1;
            Vector3 d=new Vector3((u+v)*.5f,1-Mathf.Max(Mathf.Abs(u),Mathf.Abs(v)),(u-v)*.5f);
            int k=Mathf.Abs(d.x)>Mathf.Abs(d.z)?(d.x>0?0:1):(d.z>0?2:3);
            if(d.y>Vector3.Dot(Axes[k],d))k=4;
            var p=inverse[k]*d;
            int a=Mathf.Clamp((int)((p.x/p.z*.5f+.5f)*FaceSize),0,FaceSize-1);
            int b=Mathf.Clamp((int)((p.y/p.z*.5f+.5f)*FaceSize),0,FaceSize-1);
            idx[y*Cell+x]=(k*FaceSize+b)*FaceSize+a;
        }
        return idx;
    }
    [MenuItem("Natsunagi/Bake garden reflections")]
    public static void Run(){
        if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        EditorSceneManager.OpenScene(SceneFile);
        int[] lookup=Lookup();
        var raw=new Color32[Size*Height];
        var sky=new Color32[FaceSize*FaceSize*5];
        var mats=Object.FindObjectsOfType<MeshRenderer>(true).Select(a=>a.sharedMaterial)
            .Concat(new[]{RenderSettings.skybox}).Where(m=>m&&m.HasProperty("_Twilight")).Distinct().ToArray();
        var wet=Object.FindObjectsOfType<MeshRenderer>().Where(m=>m.sharedMaterial&&m.sharedMaterial.shader.name=="Natsunagi/Garden Water").ToArray();
        if(wet.Length==0) throw new InvalidOperationException("Garden water missing");
        var lens=new GameObject("Puddle bake").AddComponent<Camera>();
        lens.enabled=false;lens.allowMSAA=true;lens.allowHDR=false;lens.nearClipPlane=.035f;
        lens.farClipPlane=620;lens.clearFlags=CameraClearFlags.Skybox;
        lens.renderingPath=RenderingPath.Forward;lens.useOcclusionCulling=false;
        lens.stereoTargetEye=StereoTargetEyeMask.None;
        lens.fieldOfView=90;lens.aspect=1;
        var target=new RenderTexture(FaceSize,FaceSize,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        NagiFrame.Create(target,2);lens.targetTexture=target;
        var image=new Texture2D(FaceSize,FaceSize,TextureFormat.RGBA32,false,false);
        var older=RenderTexture.active;
        try{
            foreach(var m in wet)m.enabled=false;
            for(int t=0;t<3;t++){
                foreach(var m in mats){
                    m.SetFloat("_Twilight",t==2?1:0);
                    m.SetFloat("_Sunset",t==1?1:0);
                }
                for(int j=0;j<Origins.Length;j++){
                    for(int k=0;k<5;k++){
                        lens.transform.SetPositionAndRotation(Origins[j],Views[k]);
                        lens.Render();NagiFrame.Read(target,image);
                        image.GetPixels32().CopyTo(sky,k*FaceSize*FaceSize);
                    }
                    int slot=t*Origins.Length+j,ox=slot%Side*Cell,oy=slot/Side*Cell;
                    for(int y=0;y<Cell;y++)for(int x=0;x<Cell;x++){
                        raw[(oy+y)*Size+ox+x]=sky[lookup[y*Cell+x]];
                    }
                }
            }
        }finally{
            foreach(var m in mats){m.SetFloat("_Twilight",0);m.SetFloat("_Sunset",0);}
            foreach(var m in wet)m.enabled=true;
            lens.targetTexture=null;RenderTexture.active=older;target.Release();
            Object.DestroyImmediate(lens.gameObject);Object.DestroyImmediate(image);Object.DestroyImmediate(target);
        }
        var tex=new Texture2D(Size,Height,TextureFormat.RGB24,false,false);
        tex.SetPixels32(raw);tex.Apply(false);
        string path=Art+"Rain.png";
        File.WriteAllBytes(path,tex.EncodeToPNG());Object.DestroyImmediate(tex);
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        var importer=(TextureImporter)AssetImporter.GetAtPath(path);
        importer.sRGBTexture=true;importer.mipmapEnabled=true;importer.wrapMode=TextureWrapMode.Clamp;
        importer.isReadable=false;importer.alphaSource=TextureImporterAlphaSource.None;
        importer.filterMode=FilterMode.Trilinear;
        foreach(string platform in new[]{"Standalone","Android"}){
            var s=importer.GetPlatformTextureSettings(platform);
            s.name=platform;s.overridden=true;s.maxTextureSize=2048;
            s.format=platform=="Standalone"?TextureImporterFormat.BC7:TextureImporterFormat.ASTC_6x6;
            s.compressionQuality=50;importer.SetPlatformTextureSettings(s);
        }
        importer.SaveAndReimport();
        foreach(var m in mats.Where(m=>m.shader.name=="Natsunagi/Garden Water")){
            m.SetTexture("_RainMap",Map("Rain"));EditorUtility.SetDirty(m);
        }
        AssetDatabase.SaveAssets();
        Debug.Log("NAGI Garden water: 30 camera views into 6 local tiles for pond and basin.");
    }
}
