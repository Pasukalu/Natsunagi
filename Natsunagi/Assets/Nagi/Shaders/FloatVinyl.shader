Shader "Natsunagi/FloatVinyl" {
    Properties {
        _Sunset("Sunset", Range(0,1))=0
        _Twilight("Night", Range(0,1))=0
    }
    SubShader {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" }
        Pass {
            // No light atlas, ShadowCaster, ForwardBase, or screen shadow tap.
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            struct V {float4 pos:POSITION; float3 n:NORMAL; half4 col:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F {float4 pos:SV_POSITION; float3 p:TEXCOORD0; half3 n:TEXCOORD1; half4 dye:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v) {
                F o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.pos);
                o.p=mul(unity_ObjectToWorld,v.pos).xyz;
                o.n=UnityObjectToWorldNormal(v.n);
                o.dye=half4(v.col.rgb,v.uv.x==1. && v.uv.y==0.?1.:0.);
                return o;
            }
            half4 frag(F i):SV_Target {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 n=normalize(i.n);
                half3 view=normalize(_WorldSpaceCameraPos-i.p);
                half3 refl=reflect(-view,n);
                half up=.5+.5*n.y;
                half rim=1.-saturate(dot(n,view));rim*=rim*rim;
                half pearl=smoothstep(.32,.98,refl.y);
                half band=1.-smoothstep(.018,.164,abs(refl.y-.50));
                half3 dye=i.dye.rgb;
                float seam=abs(i.p.y+1.149);
                float aa=max(.0006,fwidth(i.p.y));
                half edge=(1.-smoothstep(.0022-aa,.0022+aa,seam))*i.dye.a;
                dye=lerp(dye,half3(1.,.984,.887),edge*.90);
                half3 c=dye*(.79+.216*up)+half3(.019,.054,.073)*(1.-up);
                c+=half3(.89,.973,1.)*(.087*pearl+.122*band+.146*rim);
                c=weather(c,c*half3(1.,.85,.707)+half3(.065,.033,.021),
                    c*half3(.238,.359,.549)+half3(.025,.037,.061));
                return half4(showPaint(c),1.);
            }
            ENDCG
        }
    }
    Fallback Off
}
