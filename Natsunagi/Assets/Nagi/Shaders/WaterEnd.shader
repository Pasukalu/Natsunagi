Shader "Natsunagi/End Water"
{
    Properties {
        [HideInInspector] _Gate("Receiving surface",Float)=64
        [HideInInspector] _Sunset("Sunset",Float)=0
        [HideInInspector] _Twilight("Night",Float)=0
    }
    SubShader{
        Tags{"Queue"="Geometry+468" "DisableBatching"="True"}
        Pass{
            // Use the original plane, including the exact same triangle
            // edges. Only samples written by that plane carry its bit.
            Cull Off ZTest Always ZWrite On ColorMask 0
            Stencil { Ref [_Gate] ReadMask [_Gate] WriteMask 96 Comp Equal Pass Zero }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct V{float4 p:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 pos:SV_POSITION;UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.p);return o;
            }
            half4 frag(F i):SV_Target{return 0;}
            ENDCG
        }
    }
    Fallback Off
}
