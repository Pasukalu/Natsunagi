using System;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Object=UnityEngine.Object;

// The PC world uses the original mesh at every distance. This step also
// upgrades older generated scenes without touching the high-detail assets.
public static class NagiDistance
{
    public static void Run(){
        if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
        var scene=EditorSceneManager.OpenScene(IslandAssets.SceneFile);
        var groups=Object.FindObjectsOfType<LODGroup>(true);
        foreach(var group in groups){
            var stages=group.GetLODs();
            var original=group.GetComponent<MeshRenderer>();
            if(stages.Length!=2 || !original || stages[0].renderers.Length!=1 ||
               stages[0].renderers[0]!=original || stages[1].renderers.Length!=1)
                throw new InvalidOperationException("Unrecognised group "+group.name);
            var low=stages[1].renderers[0];
            if(!low || low.transform.parent!=group.transform || low.name!="Distant" ||
               low.sharedMaterial!=original.sharedMaterial || low.transform.childCount!=0)
                throw new InvalidOperationException("Unrecognised mesh "+group.name);
            Object.DestroyImmediate(group);
            Object.DestroyImmediate(low.gameObject);
            original.enabled=true;
        }
        var filters=Object.FindObjectsOfType<MeshFilter>(true);
        var flowers=filters.Where(f=>f.name=="Foliage").ToArray();
        long triangles=flowers.Sum(f=>(long)f.sharedMesh.GetIndexCount(0)/3);
        if(triangles<400000 || filters.Any(f=>f.name=="Distant"))
            throw new InvalidOperationException("Incomplete full-resolution garden");
        if(groups.Length>0){EditorSceneManager.SaveScene(scene); AssetDatabase.SaveAssets();}
        Debug.Log("NAGI Full detail at all distances: "+flowers.Length+" foliage meshes, "+triangles+" triangles, retired "+groups.Length+" proxy pairs");
    }
}
