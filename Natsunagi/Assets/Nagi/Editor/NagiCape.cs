using System;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using static IslandAssets;

// Postprocess only the offshore meshes. Preserve lighting channels and material batches.
public static class NagiCape {
    public static void Detail(Mesh m){
        if(m.name!="10 Horizon - Hills" && m.name!="32 Akari light - Hills")return;
        var p=m.vertices.ToList();var n=m.normals.ToList();var c=m.colors32.ToList();
        var u=m.uv.ToList();var a=m.uv2.ToList();var s=new List<Vector3>();m.GetUVs(2,s);
        var tris=m.triangles.ToList();
        bool Station(Vector3 q)=>Mathf.Abs(q.x+31)<16 && Mathf.Abs(q.z-75)<13;
        for(int i=0;i<p.Count;i++){
            Vector3 q=p[i];
            if(u[i].x < -6){
                if(!Station(q))continue;
                // Pull hanging lower branches down to the sloping granite.
                float t=Mathf.Clamp01((q.y-2.6f)/2.6f);
                q.y-=t*(.27f+.97f*Mathf.Clamp01(-n[i].y));
                q.y+=.18f*Mathf.Sin(q.x*1.7f+q.z*.64f);
            }else{
                // Wind-broken skyline, fading away at the shore and distant horizon.
                float h=Mathf.Clamp01((q.y-1.4f)*.35f)*Mathf.Clamp01((220-q.magnitude)/94);
                q.y+=h*(.29f*Mathf.Sin(q.x*1.52f+q.z)+.19f*Mathf.Sin(q.z*2.9f-q.x*2.32f));
            }
            p[i]=q;
        }
        for(int pass=0;pass<2;pass++){
            var edges=new Dictionary<long,int>();var next=new List<int>();
            int Mid(int x,int y){
                long key=((long)Math.Min(x,y)<<32)|(uint)Math.Max(x,y);
                if(edges.TryGetValue(key,out int id))return id;
                id=p.Count;edges.Add(key,id);
                var q=(p[x]+p[y])*.5f;var dir=(n[x]+n[y]).normalized;
                float ripple=Mathf.Sin(Vector3.Dot(q,new Vector3(13.7f,17.2f,9.4f)));
                float bend=(1-Vector3.Dot(n[x],n[y]))*.19f;
                p.Add(q+dir*(bend+.073f*ripple+.022f)*Mathf.Min(1.1f,Vector3.Distance(p[x],p[y])));
                n.Add(dir);c.Add(Color32.Lerp(c[x],c[y],.5f));u.Add((u[x]+u[y])*.5f);
                a.Add((a[x]+a[y])*.5f);s.Add((s[x]+s[y])*.5f);return id;
            }
            for(int i=0;i<tris.Count;i+=3){
                int x=tris[i],y=tris[i+1],z=tris[i+2];
                if(u[x].x>=-6 || !Station(p[x])){next.Add(x);next.Add(y);next.Add(z);continue;}
                bool Split(int l,int r)=>pass==0 || (p[l]-p[r]).sqrMagnitude>.16f;
                // Shared edge lengths give adjacent faces identical splits, including
                // the transition from a broad outer crown to fine branch tips.
                int mask=(Split(x,y)?1:0)|(Split(y,z)?2:0)|(Split(z,x)?4:0);
                if(mask==0){next.Add(x);next.Add(y);next.Add(z);continue;}
                if(mask!=7){
                    if(mask==2 || mask==6){int t=x;x=y;y=z;z=t;}
                    if(mask==4 || mask==5){int t=x;x=z;z=y;y=t;}
                    int h=Mid(x,y);
                    if(mask==1 || mask==2 || mask==4)next.AddRange(new[]{x,h,z,h,y,z});
                    else{
                        int k=Mid(y,z);
                        next.AddRange(new[]{x,h,z,h,k,z,h,y,k});
                    }
                    continue;
                }
                int b=Mid(x,y),d=Mid(y,z),e=Mid(z,x);
                next.AddRange(new[]{x,b,e,b,y,d,e,d,z,b,d,e});
            }
            tris=next;
        }
        m.Clear();m.indexFormat=p.Count<=65534?UnityEngine.Rendering.IndexFormat.UInt16:UnityEngine.Rendering.IndexFormat.UInt32;
        m.SetVertices(p);m.SetNormals(n);m.SetColors(c);m.SetUVs(0,u);m.SetUVs(1,a);m.SetUVs(2,s);
        m.SetTriangles(tris,0);m.RecalculateBounds();
        Debug.Log("NAGI "+m.name+" "+p.Count+" vertices");
    }
    public static void Run(){
        foreach(var name in new[]{"10 Horizon","32 Akari light"}){
            var m=AssetDatabase.LoadAssetAtPath<Mesh>(Gen+name+" - Hills.asset");
            if(m.vertexCount!=(name=="10 Horizon"?68915:3276))throw new Exception("Expected original mesh");
            Detail(m);m.Optimize();EditorUtility.SetDirty(m);
        }
        AssetDatabase.SaveAssets();
        Proof();
    }
    public static void Proof(){
        var views=LoadPlan().camera.Concat(NagiCoast.Angles()).Where(x=>new[]{78,88,97,92,102}.Contains(int.Parse(x.n.Split(' ')[0]))).ToList();
        views.Add(new Spot{n="106 Cape",p=new[]{-6.2f,2f,15f},aim=new[]{-31f,7f,75f},angle=20});
        NagiRender.Shoot(960,540,"../QA/CapeLite",false,views.ToArray());
    }
}


