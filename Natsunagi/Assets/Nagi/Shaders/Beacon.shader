Shader "Natsunagi/Beacon"{
    Properties{_Twilight("Dark",Range(0,1))=0 _Sunset("Evening",Range(0,1))=0}
    SubShader{
        Tags{"Queue"="Transparent+15" "DisableBatching"="True" "RenderType"="Transparent"}
        ZWrite Off Cull Off Blend One One
        Pass{
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            float _Twilight,_Sunset;
            struct V{float4 p:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float2 q=v.p.xz-float2(-31,75);
                float a=_Time.y*.418;float cs=cos(a),sn=sin(a);
                v.p.xz=float2(cs*q.x-sn*q.y,sn*q.x+cs*q.y)+float2(-31,75);
                o.pos=UnityWorldToClipPos(v.p.xyz);o.uv=v.uv;
                return o;
            }
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float a=(.021*_Sunset+.084*_Twilight)*pow(1.-saturate(i.uv.x),2.6);
                return half4(half3(1.,.731,.341)*a,0);
            }
            ENDCG
        }
    } Fallback Off
}
