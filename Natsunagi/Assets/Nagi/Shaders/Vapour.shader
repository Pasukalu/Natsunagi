Shader "Natsunagi/Steam" {
    Properties{
        _Twilight("Twilight",Range(0,1))=0
        _Sunset("Sunset",Range(0,1))=0
    }
    SubShader{
        Tags{"Queue"="Transparent+10" "RenderType"="Transparent" "DisableBatching"="True"}
        Blend SrcAlpha OneMinusSrcAlpha
        Cull Off ZWrite Off
        Pass{
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            struct Input{float4 p:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;float4 data:TEXCOORD0;UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 source=v.p.xyz-float3((v.uv.x-.5)*.066,v.uv.y*.15,0);
                float3 world=mul(unity_ObjectToWorld,float4(source,1)).xyz;
                float seed=source.x*67.+source.z*13.;
                float3 right=UNITY_MATRIX_V[0].xyz;
                float visible=saturate((unity_ObjectToWorld._m11-.65)*3.)*(1.-smoothstep(1.7,4.,distance(world,_WorldSpaceCameraPos)));
                world+=right*((v.uv.x-.5)*.066)+float3(.016,v.uv.y*.15,0)*v.uv.y;
                o.pos=UnityWorldToClipPos(world);
                o.data=float4(v.uv.x,v.uv.y*v.uv.y,seed,visible);
                return o;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float y=i.data.y;
                float t=_Time.y*2.1+i.data.z;
                half x=i.data.x-.5+sin(y*6.4-t)*(.071+y*.155)+cos(13.*y-t*.8)*.056;
                half a=(1.-smoothstep(.024,.124+y*.116,abs(x)))*sin(3.14*y)*(.72+.28*sin(7.74*y-t));
                return half4(.883,.915,1.,a*.194*i.data.w);
            }
            ENDCG
        }
    }
    Fallback Off
}
