Shader "Natsunagi/Water Reflection"
{
    Properties{
        _Mask("Baked light",2D)="white"{}
        _Grain("Water grain",2D)="gray"{}
        _RainAmount("Rain",Range(0,1))=1
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Night",Range(0,1))=0
        [HideInInspector] _Gate("Receiving surface",Float)=32
        [HideInInspector] _Mark("Coverage latch",Float)=64
    }
    SubShader{
        Tags{"Queue"="Geometry+465" "RenderType"="Opaque" "DisableBatching"="True"}
        Cull Off
        CGINCLUDE
        #include "NagiSky.cginc"
        #include "Lagoon.cginc"
        #include "Showers.cginc"
        #include "Moored.cginc"
        #include "BayMotion.cginc"
        sampler2D _Mask;
        struct V{
            float4 p:POSITION; float3 n:NORMAL; half4 c:COLOR;
            float2 tags:TEXCOORD0; float2 atlas:TEXCOORD1; float3 light:TEXCOORD2;
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        struct F{
            float4 pos:SV_POSITION; centroid float4 world:TEXCOORD0; centroid half4 paint:TEXCOORD1;
            centroid float2 tex:TEXCOORD2; centroid half3 light:TEXCOORD3;
            UNITY_VERTEX_OUTPUT_STEREO
        };
        F vert(V v){
            F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p=v.p.xyz;
            float3 n=v.n;
            float tag=v.tags.x;
            half3 l=v.light;
            float2 uv=v.atlas;
            #if defined(_TIDAL)
                const float h=tideLine;
                if(abs(v.light.y)>1.5){
                    setSail(p,n,v.tags,v.atlas,v.light.xy,v.light.z);
                    tag=3.; l=half3(.98,.82,.0);uv=-1.;
                }else p=mooredHull(p,tag);
            #else
                const float h=.0038;
            #endif
            float3 eye=_WorldSpaceCameraPos.xyz;
            float eh=max(.012,eye.y-h);
            float dh=p.y-h;
            float3 q=float3(p.x,h-dh,p.z);
            // Keep the hull and post silhouettes geometrically coherent.
            // Ripples modulate the reflected pigment in receiver space below.
            // Reflect the true world vertex separately in each eye. Keep
            // its homogeneous XY/W and sort by 1/W in a temporary depth
            // interval above the receiver. Resolve the true plane immediately
            // afterwards, before translucent objects and the boats' wakes.
            float4 clipPos=UnityWorldToClipPos(q);
            #ifdef _TIDAL
            float bias=.58*smoothstep(.035,.26,eh);
            clipPos.z+=UNITY_MATRIX_P._m23*((h-q.y)/eh+bias);
            #else
            // Only visible wet pixels are admitted by the receiver stencil.
            // Give their reflected geometry its own reciprocal-depth range,
            // independent of camera near / far and the slope of the paving.
            // The exact receiver restores scene depth immediately afterwards.
            float layer=.055*clipPos.w+.193*eh;
            #if defined(UNITY_REVERSED_Z)
                clipPos.z=layer;
            #else
                clipPos.z=clipPos.w-layer*(1.-UNITY_NEAR_CLIP_VALUE);
            #endif
            #endif
            o.pos=clipPos;
            o.world=float4(q,dh);
            half gain=saturate(dot(n,kRay)*.48+.52);
            o.paint=half4(v.c.rgb*(.762+.292*gain),tag);
            o.tex=uv;o.light=l;
            return o;
        }
        half4 depthOnly(F i):SV_Target{
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            clip(i.world.w);
            return 0;
        }
        half4 colour(F i):SV_Target{
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            #ifdef _TIDAL
                const float h=tideLine;
            #else
                const float h=.0038;
            #endif
            float3 eye=_WorldSpaceCameraPos.xyz;
            clip(i.world.w);
            float3 ray=i.world.xyz-eye;
            float2 st=eye.xz+ray.xz*((eye.y-h)/max(.001,-ray.y));
            half angle=saturate(-normalize(ray).y);
            half graze=pow(1.-angle,3.1);
            half3 l=i.light;
            if(i.tex.x>=0.)l=tex2Dlod(_Mask,float4(i.tex,0,0)).rgb;
            half3 c=i.paint.rgb;
            half3 day=c*lerp(half3(.52,.648,.787),half3(1.161,1.116,1.012),l.g)*(.59+.48*l.r);
            half3 evening=c*lerp(half3(.566,.517,.604),half3(1.243,.863,.532),l.g)*(.62+.49*l.r);
            half3 night=c*half3(.19,.28,.438)*(.57+.5*l.r);
            half3 lamp=half3(1.,.621,.29)*l.b*(.17+c*.96);
            half3 result=weather(day,evening+lamp*.65,night+lamp);
            if(abs(i.paint.a-2.)<.2)result=c*half3(1.,.858,.636);
            half opacity;
            #ifdef _TIDAL
                float d=length(st-eye.xz);
                float pixel=max(length(ddx(st)),length(ddy(st)));
                float4 waves=harbourWaves(st,_Time.y,pixel);
                half a=waves.z,b=waves.w;
                half breakup=smoothstep(.21,.73,a*.69+b*.31);
                half sail=step(2.9,i.paint.a)*(1.-step(4.,i.paint.a));
                half distanceFade=1.-smoothstep(27.,76.,d);
                half crest=smoothstep(.266,.584,a*.567+b*.433+.077*sin(st.x*4.+st.y*24.-_Time.y*2.97));
                float range=length(i.world.xz-eye.xz);
                half distantRock=(1.-sail)*smoothstep(31.,55.,range);
                half visibility=lerp(.89,.44,smoothstep(.0,6.,i.world.w))+.085*sail;
                visibility*=lerp(1.,.55*exp2(-i.world.w*.64),distantRock);
                float band=17.*st.y+sin(st.x*2.77-tideLine)+_Time.y*1.62+3.7*b;
                half bandPhase=sin(band)*(1.-smoothstep(.65,2.8,fwidth(band)));
                visibility*=.72+.28*smoothstep(-.67,.22,bandPhase);
                visibility*=lerp(1.,.46+.47*crest,sail*smoothstep(.18,3.46,i.world.w));
                visibility*=1.-sail*(.08+.23*smoothstep(10.,34.,range)+.085*smoothstep(1.,6.,i.world.w));
                opacity=(.246+.422*breakup+.238*crest)*visibility*(.592+.408*graze)*distanceFade;
                // Reflect strongest at grazing angles. The bridge and floats
                // should not stamp flat polygon silhouettes onto the seabed.
                float2 east=(st-float2(14.251,19.747))/float2(4.94,6.69);
                float2 south=(st-float2(2.427,-30.2065))/float2(6.13,5.40);
                half shoal=1.-smoothstep(.72,1.65,min(dot(east,east),dot(south,south)));
                half facing=saturate(angle+.068+.41*(waves.y-.456)+.22*(b-.456));
                half reflectance=pow(1.-facing,4.);
                half shoreFade=smoothstep(.009,.31,i.world.w);
                opacity*=lerp(1.,(.026+.914*reflectance)*(.57+.43*shoreFade),shoal);
                result*=half3(.716,.865,.948);
                result+=weather(half3(.015,.151,.213),half3(.031,.104,.144),half3(.01,.061,.104))*(.57+.36*a);
            #else
                half fill=rainField(st).y*_RainAmount;
                half noise=tex2D(_Grain,st*.69+_Time.y*float2(.006,.011)).b;
                float3 drop=lateRain(st);
                // Rough pavement scatters the oblique high-frequency detail
                // of distant timber. Preserve the core and soften its edge.
                float reach=length(i.world.xyz-float3(st.x,h,st.y));
                half rough=smoothstep(1.6,6.5,reach);
                opacity=fill*(.639+.154*graze+.063*noise)*(1.-.53*drop.z)*(1.-.41*rough);
                opacity*=lerp(.78,1.,smoothstep(.27,.84,fill));
                result=result*half3(.825,.88,.927)+weather(half3(.047,.069,.097),half3(.078,.048,.054),half3(.007,.013,.018));
            #endif
            return half4(showPaint(result),saturate(opacity));
        }
        ENDCG
        Pass{
            ColorMask 0
            ZWrite On ZTest LEqual
            Stencil { Ref [_Gate] ReadMask 96 WriteMask 0 Comp Equal Pass Keep }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment depthOnly
            #pragma target 3.0
            #pragma multi_compile_instancing
            #pragma shader_feature_local _ _TIDAL
            ENDCG
        }
        Pass{
            ZWrite Off ZTest Equal
            Blend SrcAlpha OneMinusSrcAlpha
            // The first visible colour sample sets the other bit. Equal-depth
            // ties cannot blend twice, but WaterEnd can still find the plane.
            Stencil { Ref [_Gate] ReadMask 96 WriteMask [_Mark] Comp Equal Pass Invert }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment colour
            #pragma target 3.0
            #pragma multi_compile_instancing
            #pragma shader_feature_local _ _TIDAL
            ENDCG
        }
    }
    Fallback Off
}
