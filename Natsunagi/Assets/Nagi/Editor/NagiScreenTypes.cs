using UnityEditor;
using UnityEngine;
using System;
using System.Linq;
public class NagiScreenTypes {
    public static void Run(){
        var p=AssetDatabase.LoadAssetAtPath<GameObject>("Packages/com.vrchat.worlds/Samples/UdonExampleScene/Prefabs/VideoPlayers/UdonSyncPlayer (AVPro).prefab");
        foreach(var c in p.GetComponentsInChildren<Component>(true)){
            if(!c||!c.GetType().FullName.StartsWith("VRC."))continue;
            var t=c.GetType();
            Debug.Log("NAGI SDK "+t.FullName+" "+String.Join(" ",t.GetFields().Select(f=>f.Name))+" "+String.Join(" ",t.GetProperties().Where(x=>x.DeclaringType==t).Select(x=>x.Name)));
        }
        var mat=p.GetComponentInChildren<MeshRenderer>().sharedMaterial;
        Debug.Log("NAGI mat "+AssetDatabase.GetAssetPath(mat)+" "+mat.shader.name+" scale "+mat.mainTextureScale+" "+string.Join(" ",mat.shaderKeywords));
        Debug.Log("NAGI fonts "+string.Join(" ",AssetDatabase.FindAssets("t:Font",new[]{"Assets","Packages/com.vrchat.worlds"}).Select(AssetDatabase.GUIDToAssetPath).Take(8)));
    }
}