Shader "Natsunagi/Glass" {
    Properties {_Sunset("Sunset",Range(0,1))=0
        _Twilight("Twilight",Range(0,1))=0}
    SubShader{
        Tags{"Queue"="Transparent" "RenderType"="Transparent"}
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite Off
        Cull Back
        Pass{
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            half _Twilight,_Sunset;
            struct Input{float4 p:POSITION;float3 n:NORMAL;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;half3 n:TEXCOORD0;float3 view:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.p);o.view=WorldSpaceViewDir(v.p);
                o.n=UnityObjectToWorldNormal(v.n);return o;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half d=dot(normalize(i.n),normalize(i.view));
                half edge=1.-saturate(d);
                half aa=min(.09,fwidth(d)*.68);
                half glint=(1.-smoothstep(.007-aa,.038+aa,abs(d-.675)))*(.033/(.033+aa));
                return half4(half3(.76,.848,1.)*(1.-.69*_Twilight),saturate(.084+edge*edge*.652+glint*.374));
            }
            ENDCG
        }
    }
    Fallback Off
}
