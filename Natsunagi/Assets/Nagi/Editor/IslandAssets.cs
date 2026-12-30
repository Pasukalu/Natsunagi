using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEditor;
using UnityEngine.Rendering;
using Newtonsoft.Json;
using Object = UnityEngine.Object;

[Serializable] public class Spot
{
    public float[] p, d, exit, aim;
    public string n,label;
    public float y,width,angle,pitch,moment;
    public int index;
    public bool mini,dark,dusk;
    public float[][] points;
    public Vector3 Position=>To3(p);
    public Quaternion Rotation=>Quaternion.Euler(pitch,y,0);
    public static Vector3 To3(float[] a)=>new Vector3(a[0],a[1],a[2]);
}
[Serializable] public class IslandPlan
{
    [Serializable] public class Artwork { public string tag; public float[] physical,pixels; }
    public Artwork[] printChecks;
    public Spot[] craft,solid,seats,pickups,buttons,camera,paths,comfort;
    public Spot spawn,mirror,roomMirror,remote,journal,chime,passport,cat;
    public Spot[] seals,shells;
    public Spot festival,slot;
    public float[] basinFall,pondFall;
    public Spot[] touchBells;
    public Spot[] hands,leaves,rig,fanKeys,selections,scopes,wipers,docks,lagoons;
}
public static class IslandAssets
{
    public const string Root="Assets/Nagi/";
    public const string Art=Root+"Art/";
    public const string Gen=Root+"Generated/";
    public const string SceneFile=Root+"Natsunagi.unity";
    public static Dictionary<string,Material> colors=new Dictionary<string,Material>();
    public static Dictionary<string,GameObject> zones=new Dictionary<string,GameObject>();
    public static IslandPlan plan;
    public static string Source=>Path.GetFullPath("../Work/island.nagi");
    public static T Save<T>(T obj,string path) where T:Object
    {
        T old=AssetDatabase.LoadAssetAtPath<T>(path);
        if(!old){AssetDatabase.CreateAsset(obj,path);return obj;}
        if(old==obj) return obj;
        EditorUtility.CopySerialized(obj,old);
        Object.DestroyImmediate(obj);
        EditorUtility.SetDirty(old);
        return old;
    }
    static string ReadKey(BinaryReader file)=>Encoding.UTF8.GetString(file.ReadBytes(file.ReadInt32()));
    public static IslandPlan LoadPlan()
    {
        var asset=AssetDatabase.LoadAssetAtPath<TextAsset>(Root+"Editor/Plan.json");
        return JsonConvert.DeserializeObject<IslandPlan>(asset.text);
    }
    static void SaveMap(string asset,int size,byte[] src,bool rgb)
    {
        var tex=new Texture2D(size,size,rgb?TextureFormat.RGB24:TextureFormat.RGBA32,false,true);
        tex.LoadRawTextureData(src);
        tex.Apply();
        File.WriteAllBytes(Art+asset+".png",tex.EncodeToPNG());
        Object.DestroyImmediate(tex);
        AssetDatabase.ImportAsset(Art+asset+".png",ImportAssetOptions.ForceSynchronousImport);
    }
    static float Noise(float x,float y,int a,int b,float seed)
    {
        float ax=x*a, by=y*b;
        float r=Mathf.PerlinNoise(ax+seed,by+seed);
        float sx=Mathf.SmoothStep(0,1,x),sy=Mathf.SmoothStep(0,1,y);
        return Mathf.Lerp(Mathf.Lerp(r,Mathf.PerlinNoise(ax-a+seed,by+seed),sx),
            Mathf.Lerp(Mathf.PerlinNoise(ax+seed,by-b+seed),Mathf.PerlinNoise(ax-a+seed,by-b+seed),sx),sy);
    }
    static byte B(float v)=> (byte)Mathf.Clamp(Mathf.RoundToInt(v*255f),0,255);
    static void MakeGrain()
    {
        const int size=512;
        byte[] data=new byte[size*size*4];
        for(int y=0;y<size;y++)
        for(int x=0;x<size;x++){
            float u=x/(float)size,v=y/(float)size;
            float bend=Noise(u,v,5,9,52.1f);
            float a=Noise(u,v,8,9,47.75f);
            float b=Noise(u,v,19,22,54.8f);
            float d=Noise(u,v,44,54,78);
            float fine=Noise(u,v,221,237,315);
            float path=v+.064f*bend+.008f*b;
            path-=Mathf.Floor(path);
            float fiber=Noise(u,path,7,84,161);
            float grain=Noise(u,path,3,23,83);
            float wood=.31f*grain+.24f*fiber+.17f*fine+.17f*bend+.14f*Mathf.Sin(82f*6.283185f*path+grain*13f);
            float nick=Mathf.SmoothStep(0,1,Mathf.Clamp01((grain-.61f)*7f))*Mathf.Pow(fiber,2);
            int i=(y*size+x)*4;
            data[i]=B(.50f+1.34f*(wood-.444f)-nick*.6f);
            data[i+1]=B(.5f+1.66f*(.59f*a+.27f*b+.14f*d-.5f));
            data[i+2]=B(.5f+1.80f*(.27f*a+.45f*b+.28f*d-.5f));
            data[i+3]=B(.5f+(fine-.5f)*1.8f);
        }
        SaveMap("Cedar",size,data,false);
    }
    public static Texture2D Map(string s)=>AssetDatabase.LoadAssetAtPath<Texture2D>(Art+s+".png");
    static void SetImport()
    {
        foreach(string s in new[]{"Cedar","Ajisai","Stratos","Selenite","Seaside","Type","Baked","Shiomi","Aozora","Bindery","Logbook","Ume","Hinoki","Asagao","Minato","Walk","Ishi","Hotaru","Quay","SeaGlass","Moonrise"}){
            string path=Art+s+".png";
            var ti=(TextureImporter)AssetImporter.GetAtPath(path);
            if(!ti)throw new InvalidDataException("Missing "+path);
            ti.textureType=TextureImporterType.Default;
            ti.sRGBTexture=s!="Baked"&&s!="Cedar";
            ti.alphaIsTransparency=s=="Ajisai"||s=="Asagao"||s=="Hotaru"||s=="Shiomi";
            ti.alphaSource=s=="Cedar"||s=="Ajisai"||s=="Asagao"||s=="Hotaru"||s=="Shiomi"?TextureImporterAlphaSource.FromInput:TextureImporterAlphaSource.None;
            ti.npotScale=(s=="Ajisai"||s=="Seaside"||s=="Moonrise"||s=="Hotaru"||s=="Ishi"||s=="Quay"||s=="Logbook"||s=="Aozora"||s=="Stratos"||s=="Selenite")?TextureImporterNPOTScale.ToLarger:TextureImporterNPOTScale.ToNearest;
            ti.maxTextureSize=4096;
            ti.wrapMode=s=="Cedar"?TextureWrapMode.Repeat:s=="Hinoki"?TextureWrapMode.Mirror:TextureWrapMode.Clamp;
            if(s=="Ume")ti.wrapModeU=TextureWrapMode.Repeat;
            ti.mipmapEnabled=s!="Baked";
            ti.filterMode=s=="Baked"?FilterMode.Bilinear:FilterMode.Trilinear;
            ti.anisoLevel=s=="Type"||s=="Bindery"||s=="Minato"||s=="SeaGlass"||s=="Walk"?12:3;
            ti.mipMapBias=(s=="Type"||s=="Bindery"||s=="Minato"||s=="SeaGlass"||s=="Walk")?-.18f:0f;
            ti.isReadable=false;
            ti.textureCompression=TextureImporterCompression.CompressedHQ;
            ti.mipMapsPreserveCoverage=s=="Ajisai"||s=="Asagao"||s=="Hotaru";
            if(s=="Asagao")ti.alphaTestReferenceValue=.848f;
            if(s=="Ajisai")ti.alphaTestReferenceValue=.46f;
            foreach(string platform in new[]{"Standalone","Android"}){
                var settings=ti.GetPlatformTextureSettings(platform);
                settings.name=platform;
                settings.overridden=true;
                bool mobile=platform=="Android";
                bool sharp=s=="Cedar"||s=="Type"||s=="Bindery"||s=="SeaGlass"||s=="Baked"||s=="Minato"||s=="Walk";
                settings.maxTextureSize=mobile && s!="Type" && s!="Bindery"?2048:4096;
                settings.format=!mobile?TextureImporterFormat.BC7:
                    sharp?TextureImporterFormat.ASTC_4x4:TextureImporterFormat.ASTC_6x6;
                settings.compressionQuality=70;
                ti.SetPlatformTextureSettings(settings);
            }
            if(AssetDatabase.WriteImportSettingsIfDirty(path))AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        }
        foreach(string s in new[]{"Kakigori","Foam","Furin","Porcelain","Paper","GlassTap","Stamp","Purr","Sip","Pour","Tab","Vend","Fan","Wiper","Wade","Wade2","Wade3","Wade4","Wade5","Wade6","SummerLetters","Hanabi","Uchiwa","Cotton","KoiDrop","Slider"}){
            var importer=AssetImporter.GetAtPath(Art+s+".wav") as AudioImporter;
            var a=importer.defaultSampleSettings;
            a.compressionFormat=s=="Porcelain"?AudioCompressionFormat.PCM:AudioCompressionFormat.Vorbis;
            a.quality=s=="SummerLetters"?.76f:.64f;
            a.loadType=s=="Porcelain"||s=="Fan"||s=="Purr"||s.StartsWith("Wade")?AudioClipLoadType.DecompressOnLoad:AudioClipLoadType.CompressedInMemory;
            importer.defaultSampleSettings=a;
            if(AssetDatabase.WriteImportSettingsIfDirty(importer.assetPath))AssetDatabase.ImportAsset(importer.assetPath);
        }
    }
    public static RenderTexture ViewTarget(){
        string path=Gen+"Pier optics.renderTexture";
        var target=AssetDatabase.LoadAssetAtPath<RenderTexture>(path);
        if(!target){
            target=new RenderTexture(1056,704,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            target.antiAliasing=2;target.useMipMap=true;target.autoGenerateMips=true;
            target.filterMode=FilterMode.Trilinear;target.wrapMode=TextureWrapMode.Clamp;
            AssetDatabase.CreateAsset(target,path);
        }
        return target;
    }
    public static Material ColorFor(string name)
    {
        if(colors.TryGetValue(name,out var match))return match;
        string key=name.StartsWith("Hand ")?name.Substring(5):name;
        string shader=key=="Rill"?"Rill":key=="RainFilm"?"After Rain":key=="PavingEcho"||key=="SeaEcho"?"Water Reflection":key=="CleanWater"||key=="CleanRain"?"End Water":
            key=="Gulls"||key=="Sails"||key=="Wake"||key=="Beacon"||key=="Hanabi"||key=="Shoal"||key=="Seabed"||key=="FloatVinyl"?key:
            key=="Gravel"||key=="Roji"||key=="Bark"?"Roji":key=="Viewer"?"Viewfinder":key=="Pool"||key=="Basin"?"Garden Water":key=="Carp"?"Koi":
            key.StartsWith("Liquid")?"Tea":key=="Journal"?"Journal":key=="Passport"?"Passport":key=="Vapour"?"Steam":
            key=="Sky"?"Sky":key=="Sea"?"Inland Sea":key=="Glass"?"Glass":key=="CarGlass"?"Carriage":
            key=="Halo"||key=="Stars"?"Light":"Enamel";
        var sh=Shader.Find("Natsunagi/"+shader);
        if(!sh)throw new Exception("Missing shader "+shader);
        if(ShaderUtil.ShaderHasError(sh)){
            foreach(var issue in ShaderUtil.GetShaderMessages(sh))Debug.LogError("NAGI Shader "+shader+" "+issue.file+":"+issue.line+" "+issue.message);
            throw new Exception("Invalid shader "+shader);
        }
        var mat=new Material(sh){name=name,enableInstancing=true};
        if(mat.HasProperty("_Grain"))mat.SetTexture("_Grain",Map("Cedar"));
        if(mat.HasProperty("_SkyDay")){
            mat.SetTexture("_SkyClear",Map("Aozora"));
            mat.SetTexture("_SkyDay",Map("Stratos"));
            mat.SetTexture("_SkyNight",Map("Selenite"));
        }
        if(shader=="Water Reflection"){
            mat.SetTexture("_Mask",Map("Baked"));
            // Keep each receiver, reflection and depth restore consecutive.
            // Cutouts finish first so no extra depth can leak over foliage.
            bool sea=key=="SeaEcho";
            if(sea)mat.EnableKeyword("_TIDAL");
            mat.SetFloat("_Gate",sea?64:32);
            mat.SetFloat("_Mark",sea?32:64);
            mat.renderQueue=sea?2457:2465;
        }
        if(shader=="End Water"){
            bool sea=key=="CleanWater";
            mat.SetFloat("_Gate",sea?64:32);
            mat.renderQueue=sea?2459:2468;
        }
        if(key=="Seabed")mat.SetTexture("_MainTex",Map("Ishi"));
        if(key=="Viewer")mat.SetTexture("_MainTex",ViewTarget());
        if(key=="Stars")mat.SetFloat("_Mote",1);
        if(key=="Liquid Sencha")mat.SetFloat("_Green",1);
        if(key=="Basin")mat.SetFloat("_Bowl",1);
        if(shader=="Garden Water"){
            mat.SetTexture("_RainMap",Map("Rain"));
            var fall=Spot.To3(key=="Basin"?plan.basinFall:plan.pondFall);
            mat.SetVector("_Impact",new Vector4(fall.x,fall.z,fall.y,0));
        }
        if(key=="Passport")mat.SetTexture("_MainTex",Map("Walk"));
        if(key=="Journal"){
            mat.SetTexture("_MainTex",Map("Bindery"));
            mat.SetTexture("_ArtTex",Map("Logbook"));
        }
        if(shader=="Roji"){
            mat.SetFloat("_Kind",key=="Roji"?0:key=="Gravel"?1:2);
            mat.SetTexture("_MainTex",Map("Ishi"));
            mat.SetTexture("_Mask",Map("Baked"));
        }
        if(shader=="Enamel"){
            mat.SetTexture("_Mask",Map("Baked"));
            mat.SetFloat("_Kind",key=="Wood"?1:key=="Linen"?2:key=="Stone"?3:key=="Glaze"?4:key=="Kiln"?5:key=="Swell"?6:0);
            if(key=="Foliage")mat.SetFloat("_Kind",46);
            if(key=="Aizome"||key=="Akane"){
                mat.SetFloat("_Kind",key=="Aizome"?51:52);
                mat.SetFloat("_Cull",0);mat.EnableKeyword("_FABRIC");
            }
            if(key=="Peel")mat.SetFloat("_Kind",53);
            if(key=="Bamboo")mat.SetFloat("_Kind",54);
            if(key=="Stoneware")mat.SetFloat("_Kind",55);
            if(key=="Cream")mat.SetFloat("_Kind",56);
            if(key=="Anmitsu")mat.SetFloat("_Kind",57);
            if(key=="Leaf"||key=="Maple"||key=="Far"||key=="Foliage"||key=="Port"||key=="Drapery"||key=="Swell")mat.SetFloat("_Cull",0);
            string[] stonework={"Quay","Ballast","Concrete","Kawara","Cliff"};
            int surface=Array.IndexOf(stonework,key);
            if(surface>=0){
                mat.SetTexture("_MainTex",Map(key=="Cliff"?"Ishi":"Quay"));
                mat.SetFloat("_Kind",20+surface);
                mat.EnableKeyword("_QUAY");
                if(surface>=3)mat.SetFloat("_Cull",0);
            }
            else if(key=="LanternWindow"){
                mat.SetFloat("_Kind",32);mat.EnableKeyword("_EMIT");mat.SetFloat("_Cull",0);
            }
            else if(key=="Hills"){
                mat.EnableKeyword("_RIDGE");mat.SetFloat("_Cull",0);mat.SetTexture("_MainTex",NagiCedarHills.Map());
            }
            else if(key=="Calico"){
                mat.EnableKeyword("_CALICO");
            }
            else if(key=="Case"||key=="Quilt"){
                mat.EnableKeyword("_QUILT");mat.SetFloat("_Kind",key=="Case"?11:10);
            }
            else if(key=="Trawler"){
                mat.SetFloat("_Kind",6);mat.SetFloat("_Cull",0);
            }
            else if(key=="TeaSash"||key=="WestSash"){
                mat.SetFloat("_Cull",0);mat.EnableKeyword("_FABRIC");mat.SetFloat("_Kind",key=="TeaSash"?41:42);
            }else if(key=="Komorebi"||key=="Camphor"||key=="Sprig"){
                mat.SetFloat("_Cull",0);mat.EnableKeyword("_BLADE");mat.SetFloat("_Kind",key=="Sprig"?45:43);
            }else if(key=="Crown"){
                mat.SetFloat("_Cull",0);mat.SetTexture("_MainTex",Map("Ajisai"));mat.EnableKeyword("_BOTANY");mat.renderQueue=2450;
            }
            else if(key=="Hotaru"){
                mat.SetFloat("_Cull",0);mat.SetTexture("_MainTex",Map("Hotaru"));mat.EnableKeyword("_BOTANY");mat.renderQueue=2450;
            }
            else if(key=="Window") mat.EnableKeyword("_WINDOW");
            else if(key=="Kiln"){
                mat.SetTexture("_MainTex",Map("Ume"));
                mat.EnableKeyword("_KILN");
            }
            else if(key=="Chit"){
                mat.SetFloat("_Kind",8);
                mat.SetTexture("_MainTex",Map("Type"));mat.EnableKeyword("_STAMP");
            }
            else if(key=="Stone"){
                mat.EnableKeyword("_RAIN");
                mat.SetFloat("_RainAmount",1f);
            }
            else if(key=="Wood")mat.SetTexture("_MainTex",Map("Hinoki"));
            else if(key=="Maple"){
                mat.SetFloat("_Kind",7);
                mat.SetTexture("_MainTex",Map("Asagao"));mat.EnableKeyword("_BOTANY");mat.renderQueue=2450;
            }
            else if(key=="Drapery") mat.EnableKeyword("_FABRIC");
            else if(key=="Port"){
                mat.SetTexture("_MainTex",Map("Shiomi"));
                mat.EnableKeyword("_PORT");
                mat.renderQueue=2440;
            }
            else if(key=="SeaGlass"||key=="Moonrise"){
                mat.SetTexture("_MainTex",Map(key));
                mat.EnableKeyword("_STAMP");
            }
            else if(key=="Leaf"||key=="Ink"||key=="Art"||key=="Bindery"||key=="Minato"||key=="Walk"){
                mat.SetTexture("_MainTex",Map(key=="Leaf"?"Ajisai":key=="Ink"?"Type":key=="Bindery"?"Bindery":key=="Minato"?"Minato":key=="Walk"?"Walk":"Seaside"));
                mat.EnableKeyword(key=="Leaf"?"_BOTANY":"_STAMP");
                if(key=="Leaf")mat.renderQueue=2450;
            }
            else if(key=="Glow")mat.EnableKeyword("_EMIT");
            else if(key=="Far"||key=="Swell")mat.EnableKeyword("_DISTANT");
            if(name.StartsWith("Hand "))mat.EnableKeyword("_HAND");
        }
        return colors[name]=Save(mat,Gen+name+".mat");
    }
    public static GameObject Node(string name,Transform parent,Vector3 position,Quaternion rotation)
    {
        var obj=new GameObject(name);
        obj.transform.SetParent(parent,false);
        obj.transform.SetPositionAndRotation(position,rotation);
        return obj;
    }
    public static GameObject Group(string s)
    {
        if(!zones.TryGetValue(s,out var o))zones[s]=o=new GameObject(s);
        return o;
    }
    public static void Model()
    {
        colors.Clear();zones.Clear();
        if(!AssetDatabase.IsValidFolder("Assets/Nagi/Generated"))AssetDatabase.CreateFolder("Assets/Nagi","Generated");
        using(var f=new BinaryReader(File.OpenRead(Source))){
            if(f.ReadInt32()!=7)throw new InvalidDataException();
            int sz=f.ReadInt32();
            SaveMap("Baked",sz,f.ReadBytes(sz*sz*3),true);
            if(!File.Exists(Art+"Cedar.png"))MakeGrain();
            SetImport();
            string json=ReadKey(f);
            plan=JsonConvert.DeserializeObject<IslandPlan>(json);
            File.WriteAllText(Root+"Editor/Plan.json",json);
            AssetDatabase.ImportAsset(Root+"Editor/Plan.json",ImportAssetOptions.ForceSynchronousImport);
            int n=f.ReadInt32();
            for(int j=0;j<n;j++){
                string area=ReadKey(f),key=ReadKey(f);
                int count=f.ReadInt32(),indices=f.ReadInt32();
                float[] v=new float[count*16];int[] tri=new int[indices];
                Buffer.BlockCopy(f.ReadBytes(count*64),0,v,0,count*64);
                Buffer.BlockCopy(f.ReadBytes(indices*4),0,tri,0,indices*4);
                var points=new Vector3[count];var normals=new Vector3[count];var tint=new Color32[count];
                var uv=new Vector2[count];var atlas=new Vector2[count];var shade=new List<Vector3>(count);
                var pickup=area==plan.passport.n?plan.passport:plan.pickups.FirstOrDefault(p=>p.n==area);
                var group=Group(area);
                var pivot=pickup??plan.hands.FirstOrDefault(p=>p.n==area)??plan.rig.FirstOrDefault(p=>p.n==area);
                if(area=="17 Field notes")pivot=plan.journal;
                if(pivot!=null)group.transform.SetPositionAndRotation(pivot.Position,pivot.Rotation);
                for(int i=0;i<count;i++){
                    int k=i*16;
                    points[i]=group.transform.InverseTransformPoint(new Vector3(v[k],v[k+1],v[k+2]));
                    normals[i]=group.transform.InverseTransformDirection(new Vector3(v[k+3],v[k+4],v[k+5]));
                    uv[i]=new Vector2(v[k+6],v[k+7]);
                    tint[i]=new Color32((byte)v[k+8],(byte)v[k+9],(byte)v[k+10],255);
                    atlas[i]=new Vector2(v[k+11],v[k+12]);
                    shade.Add(new Vector3(v[k+13],v[k+14],v[k+15]));
                }
                string meshName=area+" - "+key;
                var mesh=new Mesh{name=meshName,indexFormat=count>65534?IndexFormat.UInt32:IndexFormat.UInt16};
                mesh.vertices=points;mesh.normals=normals;mesh.colors32=tint;mesh.uv=uv;mesh.uv2=atlas;
                mesh.SetUVs(2,shade);mesh.triangles=tri;
                if(key=="Hills")NagiCape.Detail(mesh);
                mesh.RecalculateBounds();
                if(key=="Rill"){var b=mesh.bounds;b.Expand(.22f);mesh.bounds=b;}
                if(key=="SeaEcho")mesh.bounds=new Bounds(new Vector3(0,-9,0),new Vector3(172,35,230));
                if(key=="PavingEcho"){
                    var b=mesh.bounds;
                    b.center=new Vector3(b.center.x,.0076f-b.center.y,b.center.z);
                    b.Expand(.6f);mesh.bounds=b;
                }
                if(key=="Gulls"||key=="Sails"||key=="Wake")mesh.bounds=new Bounds(new Vector3(0,8,26),new Vector3(155,32,147));
                if(key=="Calico"){
                    var b=mesh.bounds;b.Expand(.15f);mesh.bounds=b;
                }
                if(key=="Passport"){
                    var b=mesh.bounds;b.center=new Vector3(0,.084f,0);b.size=new Vector3(.329f,.19f,.219f);mesh.bounds=b;
                }
                if(key=="Beacon")mesh.bounds=new Bounds(new Vector3(-31,16.54f,75),new Vector3(78,9,78));
                if(key=="Hanabi")mesh.bounds=new Bounds(new Vector3(4,24,99),new Vector3(126,66,88));
                if(key=="Shoal"){
                    var b=mesh.bounds;b.Expand(new Vector3(3.7f,.48f,3.7f));mesh.bounds=b;
                }
                if(key=="Carp"){
                    var b=mesh.bounds;b.Expand(new Vector3(4.37f,2.71f,3.09f));mesh.bounds=b;
                }
                if(key=="Halo"||key=="Stars"||key=="Hotaru"||key=="Leaf"||key=="Maple"||key=="Chit"||key=="Vapour"||key=="Liquid"||key=="Journal"||key=="Swell"||key=="Drapery"||key=="Trawler"||key=="Minato"){
                    var bounds=mesh.bounds;
                    if(key=="Journal"){bounds.center=new Vector3(0,.104f,0);bounds.size=new Vector3(.421f,.252f,.287f);}
                    else if(key=="Liquid")bounds.Expand(new Vector3(.005f,.148f,.005f));
                    else if(key=="Vapour")bounds.Expand(.366f);
                    else if(key=="Chit")bounds.Expand(1.28f);
                    else if(key=="Halo"||key=="Stars")bounds.Expand(2f);
                    else bounds.Expand(key=="Minato"||key=="Trawler"?.58f:.28f);
                    mesh.bounds=bounds;
                }
                if(key=="Foliage"||key=="WestSash"||key=="TeaSash"||key=="Crown"||key=="Camphor"||key=="Komorebi"||key=="Sprig"){
                    var b=mesh.bounds;b.Expand(.17f);mesh.bounds=b;
                }
                // Distance meshes address vertices in the generator's order.
                if(key!="Komorebi"&&key!="Camphor"&&key!="Sprig"&&key!="Foliage")mesh.Optimize();
                mesh=Save(mesh,Gen+meshName+".asset");
                var obj=new GameObject(key);
                obj.transform.SetParent(group.transform,false);
                obj.AddComponent<MeshFilter>().sharedMesh=mesh;
                var render=obj.AddComponent<MeshRenderer>();
                render.sharedMaterial=ColorFor(key=="Liquid"?"Liquid "+area.Substring(5):
                    ((pickup!=null||area=="Handset"||area.EndsWith(" label")||area.StartsWith("Craft ")||area.StartsWith("Kori ")||area.StartsWith("Float ")||area.StartsWith("Juice ")||area.StartsWith("Tab ")||area.StartsWith("Mark ")||area.StartsWith("Opened "))&&key!="Vapour"&&key!="Passport"?"Hand ":"")+key);
                if(area=="Water reflections")render.allowOcclusionWhenDynamic=false;
                render.shadowCastingMode=ShadowCastingMode.Off;
                render.receiveShadows=render.sharedMaterial.shader.name=="Natsunagi/Enamel" ||
                    render.sharedMaterial.shader.name=="Natsunagi/Roji" || key=="Seabed" || key=="RainFilm";
                render.lightProbeUsage=LightProbeUsage.Off;render.reflectionProbeUsage=ReflectionProbeUsage.Off;
                render.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
            }
            if(f.BaseStream.Position!=f.BaseStream.Length)throw new InvalidDataException("Trailing data");
            Debug.Log("NAGI Model imported: "+n+" mesh batches / "+sz+"px irradiance");
        }
    }
}
