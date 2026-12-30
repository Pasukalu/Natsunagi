Shader "Natsunagi/Sky"
{
    Properties{
        _SkyClear("Cumulus",2D)="white"{}
        _SkyDay("Golden hour",2D)="white"{}
        _SkyNight("Starlight",2D)="black"{}
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Twilight", Range(0,1))=0
    }
    SubShader{
        Tags{"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox"}
        Cull Off ZWrite Off
        Pass{
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            struct Input{float4 p:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION; float3 dir:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input i){
                Inter o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(i.p);o.dir=i.p.xyz;
                return o;
            }
            half4 frag(Inter i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 dir=normalize(i.dir);
                return half4(showPaint(paintedSky(dir)),1);
            }
            ENDCG
        }
    }
    Fallback Off
}
