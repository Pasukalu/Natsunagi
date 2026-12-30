Shader "Natsunagi/Passport" {
    Properties{
        _MainTex("Hand printed walk",2D)="white"{}
        _Twilight("Twilight",Range(0,1))=0
        _Sunset("Sunset",Range(0,1))=0
        _Page("Open at",Float)=0
        _ToPage("Destination",Float)=0
        _Leaf("Leaf travel",Float)=0
        _Collected("My stamp impressions",Vector)=(0,0,0,0)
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
            sampler2D _MainTex;
            float _Page,_ToPage,_Leaf;
            float4 _Collected;
            struct Input{float4 p:POSITION;half4 c:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;float4 uv:TEXCOORD0;float4 state:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float id=floor(v.c.r*3.984375+.5);
                float s=v.uv.x;
                float flip=step(1.5,id);
                float back=step(2.5,id);
                float side=flip>.5?1.-back:step(.5,id);
                float opening=lerp(_Page,_ToPage,flip>.5?back:step(.0001,_Leaf)*side);
                float2 tile=float2(fmod(opening,2.),floor(opening*.5));
                float2 coord=float2(512.+(side*2.-1.)*s*504.,8.+(1.-v.uv.y)*656.);
                float2 atlas=tile*float2(1024.,672.)+coord;
                o.uv=float4(atlas.x/2048.,1.-atlas.y/2048.,coord);
                float3 pt=v.p.xyz;
                pt.y=.0063+.0015*s+.0042*sin(3.14159*s);
                pt.x=(2.*side-1.)*s*.16;
                float face=1.;
                float shade=1.-.24*exp(-s*15.);
                if(flip>.5){
                    float bend=sin(_Leaf*3.141592);
                    float angle=_Leaf*3.141592+bend*(.64*(.52-s)+(v.uv.y-.5)*.24);
                    float tangent=angle-.58*s*bend;
                    pt.x=.16*s*cos(angle);pt.y+=.0009+.16*s*sin(angle);
                    float3 eye=mul(unity_WorldToObject,float4(_WorldSpaceCameraPos,1.)).xyz-pt;
                    face=dot(eye,float3(-sin(tangent),cos(tangent),0.))*(1.-2.*back);
                    shade*=1.-.18*bend+.083*cos(angle);
                    if(_Leaf<.0001)pt=0;
                }
                float stamp=dot(_Collected,1.-saturate(abs(opening-float4(0.,1.,2.,3.))));
                o.state=float4(face,shade,stamp,opening);
                o.pos=UnityObjectToClipPos(float4(pt,1.));
                return o;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                clip(i.state.x);
                float2 p=i.uv.zw;
                half3 col=inPaint(tex2Dbias(_MainTex,float4(i.uv.xy,0,-.35)).rgb);
                float2 center=p-float2(776.,338.);
                float collected=i.state.z;
                // Ghost image under the press; ink spreads from the centre.
                if(length(center)<184.)col=lerp(half3(.924,.88,.783)+col*.07,col,1.-smoothstep(collected*205.-28.,collected*205.,length(center)));
                float filled=step(3.995,dot(_Collected,1.0.xxxx));
                float2 status=float2(512.*i.state.w+p.x-520.,1715.+p.y-544.);
                if(p.x<495.)status=float2(p.x+4.,1822.+p.y-612.);
                half3 alternate=inPaint(tex2D(_MainTex,float2(status.x,2048.-status.y)/2048.).rgb);
                if((collected>.5 && abs(p.y-544.)<30. && p.x>534.)||(p.x<481. && abs(p.y-612.)<30. && filled>.5))col=alternate;
                float slot=clamp(floor((p.x-38.)/107.),0.,3.);
                float2 d=p-float2(92.+107.*slot,532.);
                float have=dot(_Collected,1.-saturate(abs(slot-float4(0.,1.,2.,3.))));
                float k=length(d);
                float aa=clamp(fwidth(k),.7,3.);
                float rim=1.-smoothstep(34.-aa,34.+aa,k);
                float dark=1.-smoothstep(0.,aa,max(col.r,max(col.g,col.b))-.65);
                if(have>.1 && k<40.)col=lerp(col,lerp(half3(.734,.191,.104),half3(1.,.977,.867),saturate((.95-col.g)*2.37)),have*rim);
                col*=weather(half3(1.016,.997,.954),half3(1.,.887,.773),half3(.847,.77,.673))*i.state.y;
                return half4(showPaint(col),1);
            }
            ENDCG
        }
    }
    Fallback Off
}
