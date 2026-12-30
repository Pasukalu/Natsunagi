using UnityEngine;
using UnityEditor;
using static IslandAssets;

// A seamless low-cost field of layered crowns. The two channels encode
// surface height and pigment variation, not an unlit colour photograph.
public static class NagiCedarHills {
    public static Texture2D Map(){
        const int s=512; const string path=Gen+"Hillside.asset";
        var old=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        if(old)return old;
        var values=new float[s*s];var hue=new float[values.Length];
        var random=new System.Random(58436);
        float U()=>(float)random.NextDouble();
        void Crown(float x,float y,float size,float z,float height,float color){
            int radius=Mathf.CeilToInt(size);
            for(int b=-radius;b<=radius;b++)for(int a=-radius;a<=radius;a++){
                float dx=((int)x+a-x)/size;float dz=((int)y+b-y)/size;
                float d=1-dx*dx-dz*dz;
                if(d<=0)continue;
                float v=z+height*Mathf.Sqrt(d);
                int k=(((int)y+b+s)%s)*s+((int)x+a+s)%s;
                if(v>values[k]){values[k]=v;hue[k]=color;}
            }
        }
        for(int k=0;k<2900;k++){
            float x=U()*s,y=U()*s,r=3f+U()*9f,z=U()*3.1f;
            float pigment=U();
            Crown(x,y,r,z,r*.92f,pigment);
            for(int i=0;i<21;i++){
                float a=U()*Mathf.PI*2f, f=U()*.956f;
                float xx=x+Mathf.Cos(a)*f*r,yy=y+Mathf.Sin(a)*f*r;
                float b=r*(.18f+U()*.289f);
                float mid=z+r*.847f*Mathf.Sqrt(1-f*f);
                Crown(xx,yy,b,mid,b*.884f,pigment*.69f+.31f*U());
                for(int j=0;j<3;j++)
                    Crown(xx+(U()-.5f)*b*1.23f,yy+(U()-.5f)*b*1.23f,b*.483f,mid+b*.519f,b*.462f,pigment*.57f+U()*.43f);
            }
        }
        var data=new Color32[s*s];
        for(int y=0;y<s;y++)for(int x=0;x<s;x++){
            int k=x+s*y;
            float z=values[k];
            float grad=(values[((x+s-1)%s)+s*y]-values[(x+1)%s+y*s])*.128f+
                       (values[(y+s-1)%s*s+x]-values[(y+1)%s*s+x])*.21f;
            data[k]=new Color(Mathf.Clamp01(.47f+grad),Mathf.Clamp01(z*.077f),hue[k],1);
        }
        var tex=new Texture2D(s,s,TextureFormat.RGBA32,true,true);
        tex.name="Wooded islands";tex.SetPixels32(data);tex.Apply(true,false);
        tex.filterMode=FilterMode.Trilinear;tex.anisoLevel=4;tex.wrapMode=TextureWrapMode.Repeat;
        EditorUtility.CompressTexture(tex,TextureFormat.BC7,TextureCompressionQuality.Normal);
        return Save(tex,path);
    }
}
