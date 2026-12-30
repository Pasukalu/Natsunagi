Shader "Natsunagi/Wake" {
    Properties {
        _Grain("Foam",2D)="gray"{}
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Twilight",Range(0,1))=0
    }
    SubShader {
        Tags{"RenderType"="Transparent" "Queue"="Transparent-50" "DisableBatching"="True"}
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite Off
        Cull Off
        Offset -1,-1
        Pass {
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            #include "BayMotion.cginc"
            sampler2D _Grain;
            struct In{
                float4 p:POSITION;half4 col:COLOR;
                float2 clock:TEXCOORD0;
                float2 centre:TEXCOORD1;
                float3 course:TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Out {
                float4 pos:SV_POSITION;
                float4 local:TEXCOORD0;
                float2 water:TEXCOORD1;
                half3 colour:COLOR;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Out vert(In v){
                Out o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float scale=abs(v.course.z);
                float3 p=v.p.xyz*scale;
                float2 xz,heading;
                float speed;
                float time=_Time.y;
                float phase=v.clock.x+v.clock.y*time;
                track(v.course.xy,v.centre,phase,v.clock.y,xz,heading,speed);
                float3 world;
                float height=0.;
                if(v.course.z>0.){
                    float keel=min(0.,p.x+1.68);
                    // Retrace the last few metres down the arc. The foam
                    // trail curves behind the stern as the vessel heels.
                    track(v.course.xy,v.centre,phase+keel*v.clock.y/speed,v.clock.y,xz,heading,speed);
                    world.xz=xz+along(float2(p.x-keel,p.z),heading);
                }else{
                    float3 normal=float3(0,0,1);
                    setSail(p,normal,v.clock,v.centre,v.course.xy,0.);
                    float3 eye=_WorldSpaceCameraPos.xyz;
                    float eyeHeight=max(.01,eye.y-tideLine);
                    height=max(0.,p.y-tideLine);
                    // Intersect reflected sightlines with the water in each
                    // eye. Only a broken impression remains under the sail.
                    world.xz=lerp(eye.xz,p.xz,eyeHeight/(eyeHeight+height));
                    world.xz+=.119*sin(height*3.03+time*2.73+phase)*heading*min(1.,height);
                }
                world.y=tideLine+.008;
                o.water=world.xz;
                o.local=float4(v.p.x,v.p.z,v.course.z,height);
                o.colour=v.col.rgb;
                o.pos=UnityWorldToClipPos(world);
                return o;
            }

            half4 frag(Out i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                clip(_WorldSpaceCameraPos.y-tideLine);
                float t=_Time.y;
                float2 q=i.water;
                float2 drift=float2(.066,-.104)*t;
                half s=tex2D(_Grain,q*float2(.312,1.45)+drift).b;
                half a=tex2D(_Grain,q*float2(.816,1.531)-drift*.476).g;
                if(i.local.z<0.) {
                    half3 rgb=weather(i.colour,i.colour*half3(1.,.712,.532),i.colour*half3(.232,.309,.525));
                    half breakup=smoothstep(.422,.671,s*.687+.313*a);
                    half opacity=(.345*breakup+.04)*(1.-smoothstep(.1,6.83,i.local.w));
                    return half4(showPaint(rgb),opacity);
                }
                float behind=3.213-i.local.x;
                float side=abs(i.local.y);
                // Dark contact under the hull and bright, irregular side curls.
                float noise=(s-.48)*.515+(a-.54)*.389;
                float keel=sqrt(dot(i.local.xy*i.local.xy,float2(.105,.689)));
                half shadow=(1.-smoothstep(.705,1.338,keel+noise*.49))*.67;
                float hw=.492*sqrt(max(0.,behind))+.109*behind;
                float strip=abs(side-hw-.226*noise+.041*sin(behind*5.-t*4.28));
                float spread=.108+.042*max(0.,behind);
                half crest=1.-smoothstep(.017,spread,strip);
                half age=smoothstep(-.298,.357,behind)*(1.-smoothstep(4.216,14.59,behind));
                float waves=sin(7.22*behind-t*10.7-1.924*side+3.81*noise);
                half churn=smoothstep(4.7,6.85,behind)*(1.-smoothstep(.07,1.817+noise,side));
                churn*=.34+.286*waves;
                half bubbles=smoothstep(.281,.629,s*.38+a*.62+.075*waves);
                half froth=saturate(age*(crest+churn)*(.25+bubbles));
                half3 shade=weather(half3(.041,.273,.339),half3(.204,.302,.373),half3(.023,.061,.15));
                half3 foam=weather(half3(.902,.996,1.),half3(1.,.84,.717),half3(.321,.53,.685));
                return half4(showPaint(lerp(shade,foam,saturate(froth*2.13))),saturate(froth*.923+shadow));
            }
            ENDCG
        }
    }
    Fallback Off
}
