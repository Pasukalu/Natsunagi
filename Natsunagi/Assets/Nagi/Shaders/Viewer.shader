Shader "Natsunagi/Viewfinder" {
    Properties{
        _MainTex("Live view",2D)="black"{}
        _Twilight("Twilight",Range(0,1))=0
        _Sunset("Sunset",Range(0,1))=0
    }
    SubShader{
        Tags{"Queue"="Geometry+22" "RenderType"="Opaque"}
        Pass{
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            sampler2D _MainTex;
            struct In{float4 p:POSITION;float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Out{float4 pos:SV_POSITION;float2 uv:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO};
            Out vert(In v){
                Out o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.p);o.uv=v.uv;
                return o;
            }
            half4 frag(Out i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 q=(i.uv-.5)*float2(1.5,1.);
                float r=length(float2(abs(q.x)-.214,q.y));
                half3 rgb=inPaint(tex2D(_MainTex,i.uv).rgb);
                float ticks=step(abs(frac(q.x*24.+.5)-.5),.019)*step(abs(q.y),.016);
                float axis=step(abs(q.y),.0015)+step(abs(q.x),.0015);
                rgb*=1.-saturate(ticks+axis)*step(.064,length(q))*step(length(q),.263)*.53;
                rgb*=1.-.61*smoothstep(.36,.513,r);
                rgb=lerp(rgb,half3(.047,.081,.087),smoothstep(.472,.484,r));
                return half4(showPaint(rgb),1);
            }
            ENDCG
        }
    }
    Fallback Off
}
