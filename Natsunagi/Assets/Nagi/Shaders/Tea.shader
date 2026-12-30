Shader "Natsunagi/Tea" {
    Properties{
        _Twilight("Twilight",Range(0,1))=0
        _Sunset("Sunset",Range(0,1))=0
        _Green("Sencha",Range(0,1))=0
        _Fill("Servings left", Range(0,1))=1
        _Motion("Surface gradient, depth adjustment, wave energy",Vector)=(0,0,0,0)
        _SkyClear("Cumulus",2D)="white"{}
        _SkyDay("Golden hour",2D)="white"{}
        _SkyNight("Starlight",2D)="black"{}
    }
    SubShader{
        Tags{"Queue"="Geometry+10" "RenderType"="Opaque" "DisableBatching"="True"}
        Cull Back
        Pass{
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            float4 _Motion;
            float _Fill,_Green;
            struct Input{float4 p:POSITION;half4 c:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;float3 world:TEXCOORD0;float3 n:TEXCOORD1;float2 disc:TEXCOORD2;half3 tint:COLOR;UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float2 q=v.p.xz/.04925;
                float radius=length(q);
                float E=_Motion.w;
                float t=_Time.y;
                float phase=dot(q,float2(5.1,3.4))-t*9.7;
                float phase2=dot(q,float2(2.2,-6.2))+t*12.33;
                float ring=radius*9.-t*14.2;
                float meniscus=smoothstep(.837,1.,radius);
                float wave=(sin(phase)+sin(phase2)*.48+sin(ring)*.49)*.00191*E;
                // The curved foot narrows close to empty. Clamp the crest to
                // the liquid depth so the disc cannot cut through the porcelain.
                float depth=.064*(_Fill-1.);
                float retain=saturate((_Fill+.045)*2.69);
                v.p.y+=depth+dot(v.p.xz,_Motion.xy)*retain+_Motion.z*_Fill+.00152*meniscus+wave*(1.-radius*.68)*retain;
                float2 radial=q/max(.001,radius);
                float2 d=_Motion.xy*retain+.187*meniscus*radial;
                d+=.029*E*(cos(phase)*float2(5.1,3.4)+cos(phase2)*float2(1.05,-2.97)+cos(ring)*4.41*radial)*(1.-radius*.68);
                o.world=mul(unity_ObjectToWorld,v.p).xyz;
                o.n=UnityObjectToWorldNormal(normalize(float3(-d.x,1.,-d.y)));
                o.disc=q;o.tint=v.c.rgb;
                o.pos=UnityObjectToClipPos(v.p);
                return o;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                clip(_Fill-.006);
                float3 view=normalize(_WorldSpaceCameraPos-i.world);
                float3 n=normalize(i.n);
                float3 reflected=reflect(-view,n);
                half3 sky=paintedSky(reflected);
                float2 q=i.disc;half r=length(q);
                half fres=pow(1.-saturate(dot(view,n)),2.78);
                half glow=smoothstep(-.46,1.13,dot(q,half2(-.68,-.73)));
                half3 c=lerp(half3(.371,.122,.038),i.tint*1.23,glow);
                c+=half3(.204,.109,.033)*(1.-smoothstep(.01,.7,r));
                c=lerp(c,lerp(half3(.229,.337,.046),half3(.697,.752,.211),glow),_Green);
                c*=1.-.42*smoothstep(.773,.99,r);
                c*=weather(half3(1.05,.976,.923),half3(1.,.868,.806),half3(.478,.484,.605));
                c=lerp(c,sky,.13+.62*fres);
                half3 light=weather(half3(1.,.993,.912),half3(1.,.8,.563),half3(.909,.637,.401));
                // Small reflected panes follow the perturbed world normal.
                float2 pane=reflected.xz+float2(.07,-.22);
                float2 uv=abs(pane*float2(3.8,6.5));
                float block=max(uv.x,uv.y);
                float window=(1.-smoothstep(.93,1.,block))*smoothstep(.028,.083,min(uv.x,uv.y));
                c=lerp(c,sky*.812+light*.239,window*.641);
                float glint=smoothstep(.962,.9997,dot(reflected,kRay));
                half rim=smoothstep(.897,.962,r)*(1.-smoothstep(.964,1.,r));
                c+=light*(glint*.889+rim*(.167+.602*glow));
                // A few small air bubbles trapped against the glaze.
                float2 b=q-float2(-.65,.578);
                float bubble=min(abs(length(b)-.058),abs(length(b+float2(.123,.016))-.027));
                c+=light*(1.-smoothstep(.006,.018,bubble))*.575;
                return half4(showPaint(c),1);
            }
            ENDCG
        }
    }
    Fallback Off
}
