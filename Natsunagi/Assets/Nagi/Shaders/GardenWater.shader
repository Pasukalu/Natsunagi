Shader "Natsunagi/Garden Water"
{
    Properties{
        _Twilight("Night",Range(0,1))=0
        _Sunset("Evening",Range(0,1))=0
        _RainMap("Leaf canopy",2D)="gray"{}
        _Grain("Ripple",2D)="gray"{}
        _Feast("Feeding clock",Float)=-1
        _Bowl("Small basin",Float)=0
        _Impact("Jet centre",Vector)=(0,0,0,0)
    }
    SubShader{
        Tags{"Queue"="Transparent-12" "RenderType"="Transparent"}
        ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass{
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            #include "Feeding.cginc"
            sampler2D _Grain,_RainMap;
            half _Bowl;float _Feast;float4 _Impact;
            struct V{float4 p:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 p:SV_POSITION;float3 w:TEXCOORD0;float2 uv:TEXCOORD1;float2 food[5]:TEXCOORD2;UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p=UnityObjectToClipPos(v.p);o.w=mul(unity_ObjectToWorld,v.p).xyz;o.uv=v.uv;
                [unroll] for(int j=0;j<5;j++)
                    o.food[j]=_Feast>0.?mealSpot(j*3.,_Time.y-_Feast):float2(0.,0.);
                return o;
            }
            half3 canopy(float2 q,float index){
                float2 offset=float2(fmod(index,2.),floor(index*.5));
                return inPaint(tex2Dlod(_RainMap,float4((q+offset)*float2(.5,.25),0,.68)).rgb);
            }
            float2 rippleBase(float2 p,float t){return sin(p*23.+t*2.1)+.5*cos(p.yx*35.-t*1.9);}
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 v=normalize(_WorldSpaceCameraPos-i.w);
                float t=_Time.y;
                float2 delta=i.w.xz-_Impact.xy;
                float raw=length(delta);
                float2 unitDir=delta/max(.002,raw);
                float2 q=delta*lerp(1.,2.12,_Bowl);
                float d=length(q);
                float broken=dot(rippleBase(i.w.xz,t),unitDir);
                float phase=d*lerp(67.,52.,_Bowl)-t*8.32+.33*broken+.30*sin(t*2.71);
                float fade=exp(-3.98*d)*smoothstep(.003,.026,raw);
                float angle=phase;
                float ring=(sin(phase)+.32*sin(phase*1.64+t*2.49+.64*broken))*fade;
                float2 ripple=tex2D(_Grain,i.w.xz*.435+t*float2(.021,-.029)).gb-.5;
                float splash=0.;
                if(_Feast>0. && _Bowl<.5){
                    float2 uvFood=i.w.xz-float2(-14.293,-16.417);
                    [unroll] for(int j=0;j<5;j++){
                        float a=j*3.;
                        float2 offset=i.food[j];
                        float life=_Feast-.71-a*.052;
                        float lambda=length(uvFood-offset)-life*.25;
                        float crest=exp(-abs(lambda)*73.);
                        splash+=crest*step(0.,life)*(1.-smoothstep(.18,1.37,life));
                        float nibble=_Feast-mealTime(a);
                        splash+=.68*exp(-abs(length(uvFood-offset)-.019-.23*nibble)*99.)*step(0.,nibble)*(1.-smoothstep(.07,.58,nibble));
                    }
                    float radial=length(uvFood-float2(.667,.13));
                    splash+=.123*exp(-radial*2.7)*max(0.,sin(radial*57.-_Feast*6.))*smoothstep(2.,3.,_Feast)*(1.-smoothstep(7.,10.,_Feast));
                }
                ripple+=splash*.38;
                float2 gradients=ripple*.083+ring*.077*unitDir;
                float3 n=normalize(float3(gradients.x,1.,gradients.y));
                float3 dir=reflect(-v,n);
                float2 centre=lerp(float2(-14.293,-16.417),float2(-15.533,-12.931),_Bowl);
                float3 look=dir;
                look.y=max(.016,look.y);
                look.xz+=(i.w.xz-centre)*lerp(.252,.483,_Bowl);
                float2 oct=look.xz/dot(abs(look),1.);
                float2 uv=float2(oct.x+oct.y,oct.x-oct.y)*.484375+.5;
                half3 env=weather(canopy(uv,_Bowl),canopy(uv,2.+_Bowl),canopy(uv,4.+_Bowl));
                half3 tint=weather(half3(.04,.47,.417),half3(.25,.493,.376),half3(.042,.185,.228));
                half3 c=lerp(tint,env,.718);
                float churn=1.-smoothstep(.006,.036,raw+.003*broken);
                float aerate=tex2D(_Grain,delta*7.6+float2(.04,-.32)*t).g;
                half foam=.184*smoothstep(.771,.998,cos(angle))*fade+.47*splash+churn*(.39+.56*aerate);
                foam+=.31*(1.-smoothstep(.001,.004,abs(raw-.019-.004*sin(t*12.+broken))));
                c=lerp(c,tint,.13*_Bowl);
                c+=half3(.21,.32,.35)*saturate(ring)*.39;
                half fres=pow(1.-saturate(dot(n,v)),2.622);
                c+=half3(.638,.933,.931)*foam;
                c+=smoothstep(.986,.999,dot(kRay,dir))*(1.-_Twilight)*.823;
                c+=smoothstep(.69,.91,length(i.uv-.5)*2.)*.022;
                return half4(showPaint(c),saturate(.231+fres*.591+foam*.57+.072*_Bowl));
            }
            ENDCG
        }
    }
    Fallback Off
}
