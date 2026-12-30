Shader "Natsunagi/Light"
{
    Properties{
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Twilight", Range(0,1))=0
        _BedLight("Lanterns",Range(0,1))=1
        _Mote("Firefly", Float)=0
    }
    SubShader{
        Tags{"Queue"="Transparent+40" "RenderType"="Transparent" "DisableBatching"="True"}
        Blend One One
        ZWrite Off
        Cull Off
        Pass{
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            half _Twilight,_Sunset,_Mote,_BedLight;
            struct Input{float4 p:POSITION;half4 col:COLOR;float2 uv:TEXCOORD0;float2 lm:TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;half2 uv:TEXCOORD0;half4 c:COLOR; UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float2 q=v.uv-.5;
                float3 center=v.p.xyz-float3(q,0)*v.lm.y;
                float phase=dot(center,float3(7.73,15.23,13.89));
                float a=_Time.y*.471+phase;
                center+=_Mote*float3(.196*sin(a),.27*sin(a*.61),.282*cos(a));
                float3 right=UNITY_MATRIX_V[0].xyz;
                float3 up=UNITY_MATRIX_V[1].xyz;
                float cab=step(1.5,v.lm.x);
                float3 eye=_WorldSpaceCameraPos-center;
                float range=max(.001,length(eye));
                float front=eye.z/range*(v.lm.x<2.5?1.:-1.);
                float facing=lerp(1.,smoothstep(.16,.84,front),cab);
                // Keep the halo in front of the lens without making it
                // visible through the roof or the back of the housing.
                center+=cab*eye/range*min(.105,range*.08);
                float3 p=center+v.lm.y*(right*q.x+up*q.y);
                o.pos=UnityWorldToClipPos(p);
                o.uv=q*2;
                o.c=half4(v.col.rgb,lerp(1.,(.63+.355*cos(phase+a))*(.18+.24*_Sunset+.68*_Twilight),_Mote));
                o.c.a*=facing;
                if(center.x<-4.17 && center.x>-7.55 && center.z<-1.2 && center.z>-5.75 && _Mote<.5)o.c.a*=_BedLight;
                return o;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half d=length(i.uv);
                half v=max(0.,1.-d);
                half fall=v*v*v*v;
                half core=pow(v,14.);
                half lum=lerp((.048+.068*_Sunset+.24*_Twilight)*fall+.22*core,.76*fall+core*2.,_Mote);
                return half4(i.c.rgb*i.c.rgb*lum*i.c.a,0);
            }
            ENDCG
        }
    }
    Fallback Off
}
