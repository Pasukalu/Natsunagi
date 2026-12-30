Shader "Natsunagi/Cinema" {
    Properties {
        _MainTex("Video",2D)="black"{}
        [Toggle(APPLY_GAMMA)] _ApplyGamma("Apply Gamma",Float)=0
    }
    SubShader{
        Tags{"Queue"="Geometry" "RenderType"="Opaque" "DisableBatching"="True"}
        Pass{
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile __ APPLY_GAMMA
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            float4 _MainTex_ST,_MainTex_TexelSize;
            struct V{float4 vertex:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F o; UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_OUTPUT(F,o);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.vertex);
                float ratio=(_MainTex_TexelSize.z/max(_MainTex_TexelSize.w,1.))/(16./9.);
                o.uv=(v.uv-.5)*max(float2(1./max(.01,ratio),ratio),1.)+.5;
                return o;
            }
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 uv=TRANSFORM_TEX(i.uv,_MainTex);
                half3 c=tex2D(_MainTex,uv).rgb;
                #if APPLY_GAMMA
                    c=pow(max(c,0.),2.2);
                #endif
                if(any(abs(i.uv-.5)>.5))c=0.;
                return half4(c,1);
            }
            ENDCG
        }
    }
    Fallback Off
}