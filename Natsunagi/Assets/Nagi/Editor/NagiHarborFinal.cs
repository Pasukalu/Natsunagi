using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;
public static class NagiHarborFinal{
    public static void Run(){
        NagiReflections.Run();
        NagiOcclusion.Run();
        NagiCheck.Run();
        GateScan();
    }
    static void GateScan(){
        var lens=new GameObject("Sliding viewpoint over storefront").AddComponent<Camera>();
        lens.enabled=false;lens.nearClipPlane=.01f;lens.farClipPlane=820;lens.allowHDR=false;lens.allowMSAA=true;
        lens.stereoTargetEye=StereoTargetEyeMask.None;lens.renderingPath=RenderingPath.Forward;
        lens.useOcclusionCulling=true;lens.fieldOfView=48;
        var pos=new Vector3(-1.865f,1.286f,-12.393f);
        lens.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(new Vector3(-1.682f,1.208f,-11.393f)-pos));
        foreach(int aa in new[]{1,4}){
            int w=644,h=800;
            var rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            NagiFrame.Create(rt,aa);lens.targetTexture=rt;
            var tex=new Texture2D(w,h,TextureFormat.RGB24,false,false);
            var prev=new int[w*h];var last=new int[w*h];var flips=new int[w*h];
            for(int frame=0;frame<40;frame++){
                lens.transform.position=pos+lens.transform.right*(.00051f*(frame-20));
                lens.Render();NagiFrame.Read(rt,tex);
                var col=tex.GetPixels32();
                for(int i=0;i<col.Length;i++){
                    var c=col[i];
                    int v=(c.r+2*c.g+c.b)/4;
                    int d=v-prev[i];
                    if(frame>=2 && d*last[i]<0 && Math.Min(Math.Abs(d),Math.Abs(last[i]))>14)flips[i]++;
                    prev[i]=v;last[i]=d;
                }
            }
            Debug.Log("NAGI Sliding door "+aa+"x MSAA: max reversals over 40 frame slide="+flips.Max()+" / repeated >3 on "+flips.Count(x=>x>3)+" pixels.");
            if(flips.Count(x=>x>3)>55)throw new Exception("Unstable door face");
            lens.targetTexture=null;rt.Release();Object.DestroyImmediate(tex);Object.DestroyImmediate(rt);
        }
        Object.DestroyImmediate(lens.gameObject);
    }
}
