Shader "Natsunagi/Shoal" {
    Properties {
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Dark",Range(0,1))=0
    }
    SubShader{
        Tags{"Queue"="Geometry+5" "RenderType"="Opaque" "DisableBatching"="True"}
        Cull Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass{
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma target 3.5
            #include "NagiSky.cginc"
            // xz position in metres, curiosity, in-water influence. Independent of head/eye position.
            float4 _UdonNagiVisitor;
            struct V{float4 p:POSITION;half4 c:COLOR;float3 n:NORMAL;float2 uv:TEXCOORD0;
                     float2 lane:TEXCOORD1;float3 center:TEXCOORD2;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 pos:SV_POSITION;half3 c:COLOR;float4 markings:TEXCOORD0;
                     float3 w:TEXCOORD1;half3 normal:TEXCOORD2;UNITY_VERTEX_OUTPUT_STEREO};
            float2 swimPath(float3 home,float lane,float seed,float t){
                float east=step(0.,home.z);
                float spin=1.-2.*fmod(lane,2.);
                float clock=t*(.438+.031*lane)+lane*1.624;
                float a=spin*(clock+.123*sin(clock*1.41)+seed+.068*sin(seed*3.17+clock*1.74));
                float2 wave=float2(cos(a),sin(a));
                float2 extent=float2(.84+.137*sin(seed*2.73),.601+.082*cos(seed*3.1));
                float2 path=wave*extent;
                path.y+=.134*sin(a*2.31+lane)*cos(a);
                if(east>.5)path=float2(path.y,-path.x);
                float2 at=home.xz+path;
                float2 delta=at-_UdonNagiVisitor.xy;
                float len=max(length(delta),.001);
                float2 away=delta/len;
                float idle=_UdonNagiVisitor.z;
                float nearBy=1.-smoothstep(.18,1.35,len);
                float attention=idle*(1.-smoothstep(1.25,2.85,distance(home.xz,_UdonNagiVisitor.xy)));
                // Let a nearby shoal drift into concentric arcs, retaining each member's phase.
                float2 arc=_UdonNagiVisitor.xy+wave*(.51+.112*lane+.048*sin(seed*4.41+a));
                float2 drift=arc-at;
                at+=_UdonNagiVisitor.w*(away*nearBy*(.67-.36*idle)+
                     drift*attention*min(.78,.75/max(.001,length(drift))));
                // Cushion the turn near the buoy cords, ramp and quay.
                float2 lo=east>.5?float2(11.45,15.13):float2(-1.42,-32.98);
                float2 hi=east>.5?float2(17.04,24.38):float2(6.29,-27.39);
                float2 low=max(0.,lo+.34-at),high=max(0.,at-hi+.34);
                return at+low*low/(.34+low)-high*high/(.34+high);
            }
            F vert(V v){
                F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float t=_Time.y, seed=v.uv.x, kind=v.uv.y;
                float3 p=v.p.xyz-v.center;
                float3 w=v.p.xyz,n=v.n;
                half3 c=v.c.rgb;
                o.markings=float4(0,0,kind,0);
                if(kind>=0.){
                    float scale=max(.1,v.lane.x);
                    float lane=v.lane.y;
                    float2 at=swimPath(v.center,lane,seed,t);
                    float2 tang=swimPath(v.center,lane,seed,t+.055)-at;
                    float2 dir=normalize(tang+float2(.000001,0.));
                    float2 side=float2(-dir.y,dir.x);
                    if(kind>9.5){
                        w.xz=at+dir*p.x+side*p.z-float2(.032,.048);
                        w.y=-1.683;
                        o.markings.xy=p.xz/scale;
                        o.pos=UnityWorldToClipPos(w);o.w=w;o.normal=n;o.c=c;
                        return o;
                    }
                    float pace=t*10.7+seed*2.57+lane;
                    float flex=smoothstep(.0,.159,-p.x/scale);
                    float s=sin(pace+p.x*27./scale);
                    o.markings=float4(p.xy/scale,kind,abs(p.z)/scale);
                    p.z+=scale*(.038*flex*s+.0032*sin(pace)*saturate(abs(p.z)/scale*35.-1.));
                    p.y+=.003*cos(pace+seed)*flex;
                    float roll=.14*sin(t*2.6+seed);
                    p.yz=float2(p.y-p.z*roll,p.z+p.y*roll);
                    w.xz=at+dir*p.x+side*p.z;
                    w.y=v.center.y+.028*sin(t*1.32+seed*3.)+p.y;
                    n.xz=dir*n.x+side*n.z;
                    c*=.91+.17*n.y+.075*sin(seed+1.7*t);
                }else{
                    if(kind< -4.5){
                        float pulse=.5+.5*sin(t*1.89+seed*7.);
                        float flare=1.-smoothstep(.04,1.72,distance(_UdonNagiVisitor.xy,v.center.xz));
                        flare*=_UdonNagiVisitor.w*(1.-.84*_UdonNagiVisitor.z);
                        float size=_Twilight*(.2+1.4*pow(pulse,4.)+2.1*flare);
                        w=v.center+p*size;
                        w.xz+=float2(.09*sin(t+seed),.06*cos(t*1.31+seed));
                        w.y+=.019*sin(t*2.+seed);
                        o.markings.w=size;
                    }else if(kind< -3.5){
                        float slide=sin(t*.76+seed);
                        w.xz+=float2(.083,.029)*slide*slide*slide;
                        w.y+=.003*abs(sin(t*9.+seed+p.x*90.));
                    }else if(kind< -1.5){
                        float sway=sin(t*1.59+v.center.x*2.3+v.center.z+seed)+.33*cos(2.7*t+seed);
                        float rise=saturate(p.y/.27);
                        w.xz+=float2(.038,.021)*rise*rise*sway;
                        if(kind< -2.5)w.xz+=.008*sin(t*3.+p.xz*38.+seed)*saturate(p.y/.067);
                    }
                    c*=.71+.27*saturate(n.y+.25)+.12*saturate(p.y*7.);
                }
                o.pos=UnityWorldToClipPos(w);o.w=w;o.normal=n;o.c=c;
                return o;
            }
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 p=i.markings.xy;
                float kind=i.markings.z;
                half3 c=i.c;
                float t=_Time.y;
                if(kind>9.5){
                    float2 delta=(p+float2(.006,0.))*float2(7.,16.);
                    half alpha=.41*(1.-smoothstep(.12,1.,dot(delta,delta)));
                    clip(alpha-.004);
                    return half4(showPaint(half3(.043,.136,.146)),alpha);
                }
                if(kind< -4.5){
                    return half4(showPaint(half3(.28,.94,1.)*min(1.26,i.markings.w)),saturate(i.markings.w));
                }
                float2 water=i.w.xz*float2(14.,19.);
                half light=sin(water.x+1.64*t+sin(water.y*.56))+cos(water.y-.84*t+.7*sin(water.x*.76));
                half sun=.93+.11*smoothstep(.3,1.94,light)+.18*exp(-12.*abs(light-.71));
                if(kind>=0.){
                    float x=p.x+.16*p.y;
                    half body=smoothstep(.005,.012,i.markings.w)*(1.-smoothstep(.055,.069,p.x))*
                              smoothstep(-.102,-.077,p.x);
                    half belt=smoothstep(.49,.9,cos(x*146.));
                    half stripe=1.-smoothstep(.001,.0048,abs(p.y-.006+.003*sin(x*41.)));
                    if(kind>2.5&&kind<3.5)c=lerp(c,half3(.085,.141,.231),belt*body*.93);
                    else if(kind>1.5&&kind<2.5)c=lerp(c,half3(1.,.87,.61),.65*body*belt);
                    else c=lerp(c,half3(.86,1.,.96),body*stripe*.81);
                    float2 scales=p*float2(123.,142.);
                    scales.x+=.5*fmod(floor(scales.y),2.);
                    half seam=1.-smoothstep(.34,.52,length(frac(scales)-.5));
                    c*=1.-.105*body*seam*(1.-smoothstep(.002,.012,fwidth(x)));
                    half3 eye=normalize(_WorldSpaceCameraPos.xyz-i.w);
                    half shine=pow(saturate(dot(normalize(i.normal),normalize(eye+float3(.47,.83,.26)))),18.);
                    c+=body*(.27*shine+.048*stripe)*half3(.73,.96,1.);
                }
                if(kind<-.5&&kind>-1.5){
                    float3 pos=i.w*43.;
                    half grain=.5+.5*sin(pos.x+sin(3.*pos.y)+pos.z*.44)*cos(1.29*pos.z+sin(3.4*pos.x));
                    half film=saturate((i.normal.y+grain-.63)*.97);
                    c=lerp(c,half3(.214,.391,.204)+.098*grain,.33*film);
                    c*=.87+.26*grain;
                }
                c*=sun;
                half3 night=c*half3(.32,.61,.81)+half3(.009,.03,.051);
                if(kind>=0.)night+=half3(.024,.128,.156)*saturate(i.normal.y+.16);
                return half4(showPaint(weather(c,c*half3(1.11,.899,.797),night)),1);
            }
            ENDCG
        }
    }
    Fallback Off
}
