Shader "Natsunagi/Roji"
{
    Properties{
        _MainTex("Granite, moss, shingle, bark",2D)="white"{}
        _Mask("Baked sky, sun and lanterns",2D)="white"{}
        _Grain("Weathering",2D)="gray"{}
        _Kind("Stone / gravel / maple",Float)=0
        _Twilight("Night",Range(0,1))=0
        _Sunset("Evening",Range(0,1))=0
    }
    SubShader{
        Tags{"RenderType"="Opaque" "Queue"="Geometry"}
        Cull Back
        Pass{
            Tags{"LightMode"="ForwardBase"}
            CGPROGRAM
            #pragma multi_compile _ SHADOWS_SCREEN
            
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            #include "Footlight.cginc"
            sampler2D _MainTex, _Grain, _Mask;
            half _Kind;
            struct V{
                float4 p:POSITION; float3 n:NORMAL; half4 color:COLOR;
                float2 uv:TEXCOORD0; float2 lm:TEXCOORD1; half3 light:TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct F{
                float4 pos:SV_POSITION; float3 p:TEXCOORD0;
                half3 normal:TEXCOORD1; float4 uv:TEXCOORD2; half3 light:TEXCOORD3;
                half3 tint:COLOR;
                float4 castPos:TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO
            };
            F vert(V v){
                F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.p);
                o.p=mul(unity_ObjectToWorld,v.p).xyz;
                o.normal=UnityObjectToWorldNormal(v.n);
                o.uv=float4(v.uv,v.lm);o.tint=v.color.rgb;o.light=v.light;
                o.castPos=ComputeScreenPos(o.pos);return o;
            }
            // Mirrored tile coordinates keep the four materials in one texture.
            // Gradients from the unfolded surface avoid bright seams in distant mips.
            half3 tile(float2 uv,float2 origin){
                float2 st=1.-abs(frac(uv*.5)*2.-1.);
                return inPaint(tex2Dgrad(_MainTex,origin+.009+.482*st,ddx(uv)*.482,ddy(uv)*.482).rgb);
            }
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 p=i.p, delta=_WorldSpaceCameraPos-i.p;
                float dist=length(delta);
                half3 view=delta/max(dist,.001);
                half3 n=normalize(i.normal);
                half3 light=i.light;
                if(i.uv.z>=0)light=tex2Dlod(_Mask,float4(i.uv.zw,0,0)).rgb;
                float2 q=p.xz+p.y*float2(.531,.827);
                half3 broad=tex2D(_Grain,q*.237).gba;
                half3 medium=tex2D(_Grain,q*.871+.036*broad.g).gba;
                float2 warp=.058*(broad.xy-.5)+.014*(medium.yx-.5);
                half patches=.57*broad.r+.29*medium.g+.14*medium.r;
                half3 base; half wet=0; half submerged=0;
                half3 velvet=tile(q*.787+warp+float2(.19,.42),float2(.5,.5));
                velvet=lerp(velvet*half3(1.24,1.27,1.12),half3(.372,.463,.109),.18);
                velvet+=half3(.15,.178,.029)*smoothstep(.44,.68,patches);
                if(_Kind<.5){
                    // Natural faces are continuous across cuts of a boulder.
                    half3 weights=pow(abs(n),4.);
                    weights/=max(.001,dot(weights,half3(1,1,1)));
                    float3 st=p*1.23;
                    float2 offset=float2(0.,.5);
                    half3 rock=tile(st.zy+.03*broad.xy,offset)*weights.x
                              +tile(st.xz+.03*broad.yx,offset)*weights.y
                              +tile(st.xy+.03*broad.xy,offset)*weights.z;
                    half3 moss=tile(st.zy*.65+warp,float2(.5,.5))*weights.x
                             +tile(st.xz*.65+warp,float2(.5,.5))*weights.y
                             +tile(st.xy*.65+warp,float2(.5,.5))*weights.z;
                    velvet=moss*half3(.95,.948,.995)+half3(.065,.096,.048);
                    half3 granite=rock*(i.tint*1.07+.258)+i.tint*.259;
                    half lichen=smoothstep(.596,.716,.475*patches+.525*rock.r);
                    granite=lerp(granite,half3(.649,.689,.386),.29*lichen);
                    half cap=saturate(i.uv.x);
                    half cover=smoothstep(.51,.707,patches+.174*medium.r+.385*cap+.072*n.y-.223);
                    half growth=cover*saturate(2.5*cap);
                    base=lerp(granite,velvet,growth*.832);
                    half waterLine=1.-smoothstep(.197,.254,p.y-.024*(medium.g-.5));
                    wet=saturate(i.uv.y*(.29+.82*waterLine));
                    submerged=step(1.35,i.uv.y);
                    base*=lerp(half3(1,1,1),half3(.574,.701,.759),wet);
                }else if(_Kind<1.5){
                    // Shingle follows both paths. Keep contiguous grain across tiles.
                    float2 st=p.xz;
                    half east=abs(st.y+12.965+.158*sin(st.x*2.086))+max(0.,-14.715-st.x);
                    half south=abs(st.x+11.287+.345*sin(st.y*.603))+max(0.,st.y+12.77);
                    half path=min(south,east);
                    half edge=path+.646*(broad.g-.5)+.193*(medium.r-.5);
                    half growth=smoothstep(.477,.972,edge+.13*(velvet.g-.52));
                    half3 stone=tile(mul(float2x2(.958,.286,-.286,.958),st)*.526+warp*.60,float2(0.,0.));
                    half3 gravel=stone*half3(1.089,1.068,.97)+half3(.148,.136,.104);
                    base=lerp(gravel,velvet,growth)*(.854+.312*patches);
                    wet=.116+.163*(1.-growth);
                    float2 lane=(st+float2(14.293,16.417))*float2(1.,1.228);
                    submerged=(p.y>.014 && dot(lane,lane)<3.163)?1.:0.;
                }else{
                    // Branch sweeps carry arc length in v and circumference in u.
                    half3 bark=tile(i.uv.xy,float2(.5,0.));
                    half grain=dot(bark,half3(.416,.419,.165));
                    base=bark*half3(.706,.59,.538)+i.tint*(.38+.307*grain);
                    half root=1.-smoothstep(.114,.583,p.y+.174*(medium.r-.441));
                    half growth=smoothstep(.497,.644,patches+.13*n.y+.133*root+.06*grain-.078);
                    base=lerp(base,velvet*.914,growth*(.166+.716*root));
                    wet=.08+.248*root;
                }
                half sky=saturate(light.r), sunny=smoothstep(.06,.957,light.g);
                half bulb=light.b;
                half side=dot(n,kRay);
                half sun=sunny*smoothstep(-.15,.21,side);
                half fres=pow(1.-saturate(dot(n,view)),3.38);
                half3 refl=reflect(-view,n);
                half shine=pow(saturate(dot(refl,kRay)),52.)*sun;
                half3 bounce=lerp(half3(.699,.662,.578),half3(.812,.927,1.04),.5+.5*n.y);
                half3 shade=bounce*(.644+.399*sky);
                half3 noon=base*lerp(shade,half3(1.126,1.148,.971)+.078*saturate(side),sun);
                noon+=half3(1.,.991,.93)*(.036*sun+.078*bulb);
                noon+=half3(.675,.844,.923)*fres*(.048+.114*wet);
                noon+=half3(1.,.983,.867)*shine*(.054+.255*wet);
                noon*=.544+.456*sky;
                half3 dusk=base*lerp(half3(.719,.63,.65)*(.711+.321*sky),half3(1.218,.975,.786)+.088*saturate(side),sun);
                dusk+=half3(1.,.724,.427)*(sun*(.049+.109*fres)+.237*bulb+shine*(.061+.319*wet));
                dusk*=.658+.342*sky;
                half3 night=base*half3(.192,.279,.429)*(.673+.351*sky+.323*sun);
                night+=half3(.022,.032,.058)+half3(.892,.538,.271)*(base+.157)*bulb;
                night+=half3(.183,.313,.487)*(.161*fres+.107*wet*shine);
                half3 c=weather(noon,dusk,night);
                if(submerged>.5){
                    half a=tex2D(_Grain,p.xz*.814+_Time.y*float2(.058,.026)).b;
                    half b=tex2D(_Grain,p.zx*1.043+_Time.y*float2(-.038,.062)).g;
                    half ripple=1.-smoothstep(.018,.069,abs(a+b-1.026));
                    c=lerp(c*half3(.654,.907,.855),weather(half3(.049,.309,.317),half3(.109,.323,.255),half3(.028,.105,.122)),.335);
                    c+=half3(.267,.515,.454)*ripple*(.108+.167*sun)*(1.-.8*_Twilight);
                }
                half3 air=weather(half3(.731,.858,.891),half3(.98,.765,.747),half3(.084,.129,.246));
                c=lerp(c,air,saturate((dist-5.8)*.0088));
                return half4(showPaint(walkShade(c,i.p,n.y,i.castPos,_Twilight)),1);
            }
            ENDCG
        }
        Pass {
            Name "WALK_DEPTH"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual Blend Off
            Stencil { Ref 0 WriteMask 0 Comp Always Pass Keep }
            CGPROGRAM
            #pragma vertex walkDepthVertex
            #pragma fragment walkDepthFragment
            #pragma multi_compile_shadowcaster
            #pragma multi_compile_instancing
            #pragma target 3.0
            #include "WalkDepth.cginc"
            ENDCG
        }
    }
    Fallback Off
}
