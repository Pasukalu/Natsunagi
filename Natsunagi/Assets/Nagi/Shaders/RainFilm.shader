Shader "Natsunagi/After Rain"
{
    Properties{
        _SkyClear("Cumulus",2D)="white"{}
        _SkyDay("Golden hour",2D)="white"{}
        _SkyNight("Starlight",2D)="black"{}
        _Grain("Stone relief",2D)="gray"{}
        _RainAmount("Rain",Range(0,1))=1
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Night",Range(0,1))=0
    }
    SubShader{
        Tags{"Queue"="Geometry+463" "RenderType"="Opaque" "DisableBatching"="True"}
        // One continuous surface above the cut stone, below the curb, grate
        // and tactile strips. Clear any fragments hidden by props with ZTest.
        Pass{
            Stencil { Ref 32 WriteMask 96 Comp Always Pass Replace }
            ZWrite On
            Blend SrcAlpha OneMinusSrcAlpha
            Tags{"LightMode"="ForwardBase"}
            CGPROGRAM
            #pragma multi_compile _ SHADOWS_SCREEN
            
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma target 3.0
            #include "NagiSky.cginc"
            #include "Footlight.cginc"
            #include "Showers.cginc"
            struct V{float4 p:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 pos:SV_POSITION;float3 p:TEXCOORD0;float4 castPos:TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F i;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(i);
                i.pos=UnityObjectToClipPos(v.p);i.p=mul(unity_ObjectToWorld,v.p).xyz;i.castPos=ComputeScreenPos(i.pos);return i;
            }
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 eye=normalize(_WorldSpaceCameraPos-i.p);
                float2 st=i.p.xz;
                half fill=rainField(st).y*_RainAmount;
                float3 impact=lateRain(st);
                half2 wave=tex2D(_Grain,st*.42+float2(-.011,.009)*_Time.y).gb-.467;
                float3 n=normalize(float3(wave.x*.016+impact.x*.031,1,wave.y*.016+impact.y*.031));
                float3 dir=reflect(-eye,n);
                half3 sky=paintedSky(dir);
                clip(fill-.012);
                half glancing=pow(1.-saturate(dot(eye,n)),3.67);
                half rim=4.*fill*(1.-fill);
                half3 edge=weather(half3(.68,.84,.92),half3(1.,.815,.605),half3(.24,.362,.48));
                half3 blueGlass=lerp(sky,dot(sky,half3(.233,.622,.145)).xxx,.183);
                half3 colour=blueGlass*half3(.702,.773,.818)+edge*(.086+.117*rim+.177*impact.z);
                return half4(showPaint(walkShade(colour,i.p,1.,i.castPos,_Twilight)),saturate((.863+.124*glancing)*fill+rim*.068));
            }
            ENDCG
        }
        Pass {
            Name "WALK_DEPTH"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual Blend Off
            Stencil { Ref 0 WriteMask 0 Comp Always Pass Keep }
            CGPROGRAM
            #pragma vertex walkDepthVertex
            #pragma fragment walkDepthFragment
            #pragma multi_compile_shadowcaster
            #pragma multi_compile_instancing
            #pragma target 3.0
            #include "WalkDepth.cginc"
            ENDCG
        }
    }
    Fallback Off
}
