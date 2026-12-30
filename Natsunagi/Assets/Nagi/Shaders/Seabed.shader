Shader "Natsunagi/Seabed" {
    Properties{
        _MainTex("Shingle",2D)="white"{}
        _Grain("Turbulence",2D)="gray"{}
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Dark",Range(0,1))=0
    }
    SubShader{
        Tags{"Queue"="Geometry" "RenderType"="Opaque"}
        Pass{
            Tags{"LightMode"="ForwardBase"}
            CGPROGRAM
            #pragma multi_compile _ SHADOWS_SCREEN
            
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma target 3.0
            #include "NagiSky.cginc"
            #include "Footlight.cginc"
            #include "Lagoon.cginc"
            sampler2D _Grain,_MainTex;
            // Each vertex of an equilateral lattice owns a rotated patch
            // INSIDE the pebble quadrant. A positive barycentric weight
            // guarantees a bounded footprint. There is no mirrored seam.
            half3 beachPatch(float2 delta,float2 id,float2 dx,float2 dy){
                float3 h=frac(float3(id.xyx)*float3(.1031,.1030,.0973));
                h+=dot(h,h.yzx+33.33);
                float3 choice=frac((h.xxy+h.yzz)*h.zyx);
                float a=choice.x*6.283185;
                float2 rot=float2(cos(a),sin(a));
                float2x2 spin=float2x2(rot.x,-rot.y,rot.y,rot.x)*(.169+.038*choice.z);
                float2 uv=.25+(choice.yz-.5)*.051+mul(spin,delta);
                return inPaint(tex2Dgrad(_MainTex,uv,mul(spin,dx),mul(spin,dy)).rgb);
            }
            float2 lattice(float2 ij){return float2(ij.x+.5*ij.y,.8660254*ij.y);}
            half3 shingle(float2 p){
                float2 f=float2(p.x-.57735027*p.y,1.15470054*p.y);
                float2 a=floor(f);
                float2 s=frac(f);
                float upper=step(1.,s.x+s.y);
                float2 b=a+float2(1.,0.),c=a+float2(0.,1.);
                a+=upper;
                float3 w=float3(abs(1.-s.x-s.y),lerp(s,1.-s.yx,upper));
                w*=w;w*=w;
                w/=max(.00001,w.x+w.y+w.z);
                float2 dx=ddx(p),dy=ddy(p);
                half3 stones=beachPatch(p-lattice(a),a,dx,dy)*w.x+
                             beachPatch(p-lattice(b),b,dx,dy)*w.y+
                             beachPatch(p-lattice(c),c,dx,dy)*w.z;
                return saturate((stones-.43)*rsqrt(max(.34,dot(w,w)))+.43);
            }
            struct V{float4 p:POSITION;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 pos:SV_POSITION;float3 p:TEXCOORD0;float4 castPos:TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.p);o.p=mul(unity_ObjectToWorld,v.p).xyz;o.castPos=ComputeScreenPos(o.pos);return o;
            }
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 p=i.p.xz;
                float t=_Time.y;
                float pixel=max(length(ddx(p)),length(ddy(p)));
                float4 water=harbourWaves(p,t,pixel)-.456;
                float2 sandy=p+.039*water.yz+.013*water.zw;
                float4 bank=sin(sandy.x*float4(1.36,-2.74,3.12,1.64)+sandy.y*float4(2.06,1.59,-.44,4.71));
                float2 q=sandy+.154*bank.xy+.056*bank.zw;
                half3 pebble=shingle((sandy+.073*bank.wz)*1.49);
                // Irregular, static shoals of shingle under moving light.
                half4 drift=sin(q.x*float4(3.8,-1.26,5.31,8.84)+q.y*float4(1.04,4.03,-5.14,3.34));
                half sandWeight=smoothstep(-.55,.75,dot(bank,half4(.52,.24,.16,-.19))+
                                         dot(drift,half4(.37,-.43,.23,.17))+.14);
                half fine=tex2D(_Grain,sandy*float2(1.074,1.351)).a-.5;
                half grit=tex2D(_Grain,q*float2(.67,.93)).b-.5;
                half stripe=sin(28.*sandy.x+17.*sandy.y+4.81*drift.y+3.2*bank.x);
                stripe*=1.-smoothstep(.024,.091,pixel);
                half3 sand=half3(.844,.778,.608)+.046*stripe+.074*grit+.091*fine+.03*bank.x;
                half3 scatter=lerp(pebble*half3(1.25,1.24,1.21)+.026,sand,sandWeight);
                half light=sandFocus(p,t,pixel);
                half3 c=scatter*half3(.938,1.026,.995)*(.934+.105*water.z+.087*bank.z)
                        +half3(.306,.354,.271)*light;
                c=weather(c,c*half3(1.128,.799,.603),c*half3(.138,.273,.407)+half3(.009,.033,.068));
                return half4(showPaint(walkShade(c,i.p,1.,i.castPos,_Twilight)),1);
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
