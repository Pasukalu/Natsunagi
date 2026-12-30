Shader "Natsunagi/Journal" {
    Properties{
        _MainTex("Hand set pages",2D)="white"{}
        _ArtTex("Gouache",2D)="white"{}
        _Twilight("Twilight",Range(0,1))=0
        _Sunset("Sunset",Range(0,1))=0
        _Spread("Opening",Float)=0
        _Turn("Signed page progress",Range(-1,1))=0
    }
    SubShader{
        Tags{"Queue"="Geometry+5" "RenderType"="Opaque" "DisableBatching"="True"}
        Cull Off
        Pass{
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            sampler2D _MainTex,_ArtTex;
            float _Spread, _Turn;
            struct Input{float4 p:POSITION;half4 c:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;float4 uv:TEXCOORD0;float4 shade:TEXCOORD1;float3 art:TEXCOORD2;UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float id=floor(v.c.r*3.984375+.5);
                float s=v.uv.x;
                float side=id<.5?-1.:1.;
                float d=_Turn<0?-1.:1.;
                float p=abs(_Turn);
                float flip=step(1.5,id);
                float back=step(2.5,id);
                float dest=fmod(_Spread+d+4.,4.);
                float target=flip>.5?back:step(.001,p)*step(.5,side*d);
                float opening=lerp(_Spread,dest,target);
                float orientation=flip>.5?d*(1.-2.*back):side;
                float u=orientation>0?s:1.-s;
                float page=opening*2.+step(.5,orientation);
                float2 localUV=float2(u,v.uv.y);
                float2 tile=float2(fmod(page,4.),floor(page/4.));
                o.uv.xy=float2(.1875,.25)*(tile+float2(u,1.-v.uv.y));
                o.uv.y=1.-o.uv.y;
                o.uv.zw=localUV;
                float2 quadrant=float2(fmod(opening,2.),1.-floor(opening*.5));
                o.art=float3(quadrant,0);
                float3 pt=v.p.xyz;
                float rise=.0116+.00295*s+.0087*sin(3.14159*s)+.0006*cos(v.uv.y*4.)*s;
                pt.y=rise;
                pt.x=side*s*.197;
                float test=1.;
                float shade=1.-.279*exp(-s*14.);
                if(flip>.5){
                    // Bend the paper around a hinge at the gutter. A traveling
                    // curvature wave delays the two outer corners during the turn.
                    float roll=sin(p*3.141592);
                    float theta=p*3.141592+roll*(.69*(.51-s)+(v.uv.y-.5)*.267);
                    float cs=cos(theta),sn=sin(theta);
                    pt.x=d*.197*s*cs;
                    pt.y=rise+.0012+.197*s*sn;
                    float tangent=theta-.59*s*roll;
                    float3 faceN=float3(-d*sin(tangent),cos(tangent),0.);
                    float3 toEye=mul(unity_WorldToObject,float4(_WorldSpaceCameraPos,1.)).xyz-pt;
                    test=dot(toEye,faceN)*(1.-2.*back);
                    shade*=1.-.207*roll+.125*cs;
                    if(p<.001)pt=0;
                } else if(p>.001){
                    float projected=d*cos(p*3.14159)*side;
                    shade*=1.-.188*sin(p*3.14159)*smoothstep(-.28,.04,projected-s);
                }
                o.shade=float4(shade,test,-orientation,1.-s);
                o.pos=UnityObjectToClipPos(float4(pt,1.));
                return o;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                clip(i.shade.y);
                half3 c=inPaint(tex2Dbias(_MainTex,float4(i.uv.xy,0,-.47)).rgb);
                float2 a=(i.uv.zw-float2(186./768.,375./1024.))/float2(396./768.,321./1024.);
                half3 art=inPaint(tex2D(_ArtTex,.5*(i.art.xy+.012+.976*saturate(a))).rgb);
                half inset=step(0.,min(min(a.x,a.y),min(1.-a.x,1.-a.y)))*step(.5,i.shade.z);
                half ink=step(.29,c.r-c.g);
                c=lerp(c,art,inset*(1.-ink));
                half3 illumination=weather(half3(.998,.969,.941),half3(1.,.86,.713),half3(.809,.687,.623));
                c*=illumination*i.shade.x;
                return half4(showPaint(c),1);
            }
            ENDCG
        }
    }
    Fallback Off
}
