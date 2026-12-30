Shader "Natsunagi/Gulls" {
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
                float2 loop:TEXCOORD0;
                float2 centre:TEXCOORD1;
                float3 flight:TEXCOORD2;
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
                float t=_Time.y;
                float2 axis=abs(v.loop);
                float rate=v.flight.z;
                float a=rate*t+v.flight.y;
                float seed=dot(v.flight.xy,float2(.79,5.69));
                float2 centre,heading;
                float speed;
                track(axis,v.centre,a,rate,centre,heading,speed);
                float scale=.978+.145*cos(seed)+.083*sin(v.flight.x);
                // A normal pattern is a few downstrokes followed by a long
                // glide. Elbow motion trails the downstroke, even on bank.
                float cycle=sin(seed+1.24*t)+.39*sin(.691*t+3.17*seed);
                float beat=smoothstep(-.17,.41,cycle);
                float stroke=t*(16.59+1.71*sin(seed))+seed;
                float strokeSin,strokeCos;
                sincos(stroke,strokeSin,strokeCos);
                float humerus=.067*sin(seed+1.87*t)+beat*(.52*strokeSin-.177);
                float wrist=.07*cos(seed+2.34*t)+beat*(.17*strokeSin-.473*strokeCos-.091);
                if(v.loop.y<0.) {
                    float s=sign(p.z);
                    float2 w=float2(abs(p.z),p.y),wn=float2(s*n.z,n.y);
                    if(w.x>.337) {
                        float2 joint=float2(.337,.159);
                        w=turn2D(w-joint,wrist)+joint;
                        wn=turn2D(wn,wrist);
                    }
                    float2 shoulder=float2(.041,.028);
                    w=turn2D(w-shoulder,humerus)+shoulder;
                    wn=turn2D(wn,humerus);
                    p.zy=float2(w.x*s,w.y);n.zy=float2(wn.x*s,wn.y);
                }
                // Elliptical track curvature sets the coordinated bank.
                float bank=atan(clamp(axis.x*axis.y*rate*rate*rate/(9.81*speed),-.77,.77));
                bank+=.095*sin(a*3.+seed);
                float pitch=.095*cos(2.*a+seed)*sign(rate)+beat*.025*strokeCos;
                p.yz=turn2D(p.yz,bank);n.yz=turn2D(n.yz,bank);
                p.xy=turn2D(p.xy,pitch);n.xy=turn2D(n.xy,pitch);
                p*=scale;
                p.xz=centre+along(p.xz,heading);
                n.xz=along(n.xz,heading);
                p.y+=v.flight.x+.84*sin(a*2.+seed)+.322*sin(t*.683+seed)+beat*.042*strokeCos;
                float3 view=_WorldSpaceCameraPos-p;
                float len=max(.01,length(view));
                n*=dot(n,view)<0.?-1.:1.;
                half sun=saturate(dot(n,kRay)*.63+.49);
                half edge=saturate(.5+.5*dot(-view/len,kRay));
                half3 tone=v.c.rgb*lerp(half3(.586,.679,.754),half3(1.171,1.112,1.05),sun);
                tone+=half3(.112,.089,.047)*edge*edge;
                half3 dusk=tone*half3(.91,.679,.554)+.2*edge*edge*half3(1.,.65,.34);
                half3 night=tone*half3(.16,.229,.335);
                half3 haze=weather(half3(.609,.804,.92),half3(.995,.784,.72),half3(.171,.231,.384));
                o.tint=lerp(weather(tone,dusk,night),haze,saturate((len-6.)*.0056));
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
