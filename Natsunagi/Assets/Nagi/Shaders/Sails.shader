Shader "Natsunagi/Sails" {
    Properties {
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Twilight",Range(0,1))=0
    }
    SubShader {
        Tags{"RenderType"="Opaque" "Queue"="Geometry" "DisableBatching"="True"}
        Cull Off
        Pass {
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            #include "BayMotion.cginc"
            struct In {
                float4 p:POSITION;
                float3 n:NORMAL;
                half4 c:COLOR;
                float2 clock:TEXCOORD0;
                float2 centre:TEXCOORD1;
                float3 course:TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Out {
                float4 pos:SV_POSITION;
                half3 tint:COLOR;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Out vert(In v) {
                Out o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p=v.p.xyz;
                float3 n=v.n;
                setSail(p,n,v.clock,v.centre,v.course.xy,v.course.z);
                float3 toEye=_WorldSpaceCameraPos-p;
                float dist=max(.01,length(toEye));
                n*=dot(n,toEye)<0.?-1.:1.;
                float height=p.y-tideLine;
                half cloth=smoothstep(1.17,1.979,height);
                half light=saturate(.48+.614*dot(n,kRay));
                half sheen=pow(saturate(dot(reflect(-kRay,n),toEye/dist)),16.);
                // Sailcloth lets some light through, with a dark seam to
                // distinguish it from the coastal haze in the background.
                half3 tone=v.c.rgb*lerp(half3(.53,.667,.754),half3(1.17,1.11,.961),light);
                tone=lerp(tone,v.c.rgb*half3(1.05,.977,.85),.53*cloth);
                tone+=.162*sheen*(1.-cloth);
                tone*=lerp(.62,1.,smoothstep(.062,.5,height));
                half3 dusk=tone*half3(1.104,.816,.693)+half3(.071,.023,.012)*cloth;
                half3 night=tone*half3(.192,.269,.447)+half3(.007,.012,.038);
                if(v.course.z<0.){tone=v.c.rgb;dusk=v.c.rgb;night=v.c.rgb;}
                half3 haze=weather(half3(.639,.829,.901),half3(1.,.782,.723),half3(.128,.203,.373));
                o.tint=lerp(weather(tone,dusk,night),haze,saturate(.015+(dist-7.)*.00463));
                o.pos=UnityWorldToClipPos(p);
                return o;
            }
            half4 frag(Out i):SV_Target {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                return half4(showPaint(i.tint),1.);
            }
            ENDCG
        }
    }
    Fallback Off
}
