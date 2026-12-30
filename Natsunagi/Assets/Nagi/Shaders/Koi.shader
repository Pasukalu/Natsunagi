Shader "Natsunagi/Koi"
{
    Properties{
        _Twilight("Night",Range(0,1))=0
        _Sunset("Evening",Range(0,1))=0
        _Feast("Feeding clock",Float)=-1
        _Grain("Sun dapples",2D)="gray"{}
    }
    SubShader{
        Tags{"Queue"="Geometry+8" "RenderType"="Opaque" "DisableBatching"="True"}
        Cull Off
        Pass{
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            #include "Feeding.cginc"
            sampler2D _Grain;float _Feast;
            struct V{float4 p:POSITION;float3 n:NORMAL;float2 lane:TEXCOORD0;half4 color:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F{float4 p:SV_POSITION;float3 w:TEXCOORD0;half3 c:COLOR;float4 skin:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float id=v.lane.x;
                float tail=v.lane.y;
                float t=_Time.y;
                float2 center=float2(-14.293,-16.417);
                float3 w=mul(unity_ObjectToWorld,v.p).xyz;
                float2 body=w.xz-center;
                float age=max(0.,_Feast);
                float draw=smoothstep(.31,4.3,age)*(1.-smoothstep(8.,13.,age));
                o.skin=float4(body.x,body.y,id,dot(v.color.rgb,float3(1,1,1))<.001?1.:0.);
                if(id>=10.){
                    float j=id-10.;
                    float now=age-j*.052;
                    float bite=mealTime(j);
                    float fish=fmod(j,5.);
                    float2 target=mealSpot(j,t-age);
                    float k=saturate(now/.71);
                    float take=smoothstep(bite-.24,bite,age);
                    float swallowed=smoothstep(bite,bite+.105,age);
                    float size=step(0.,now)*(1.-swallowed);
                    float3 rel=(w-float3(center.x,.112,center.y))*size;
                    float2 drift=float2(sin(j+now*3.),cos(j+now*2.))*.009;
                    target=lerp(target+drift,koiMouth(fish,t),take);
                    w.xz=center+lerp(float2(2.097,.19),target,k)+rel.xz;
                    w.y=lerp(.914,.211,k)+1.476*k*(1.-k)+.002*sin(now*10.+j)*(1.-take)-.006*take-.008*swallowed+rel.y;
                    o.w=w;o.p=UnityWorldToClipPos(w);
                    o.c=v.color.rgb*(.83+.16*v.n.y);
                    return o;
                }
                // Phase-offset orbits, all analytic and local to the spectator.
                // Two inner fish travel in the opposite direction to the outer group.
                float spin=id<2.?-1.:1.;
                // The two lanes shrink about the same moving centre. Arc-length
                // mapping bends the spine around its own lane rather than cutting
                // across the next fish when the shoal approaches the food.
                float theta=koiAngle(id,t);
                float scale=id<2.?lerp(.511+.071*cos(2.*theta+id),.271,draw):lerp(1.029+.10*cos(2.*theta+id),.641,draw);
                float phase=t*6.346+id*2.-tail*4.135+.65*draw*sin(t*8.);
                float axis=theta+spin*body.x/scale;
                float2 radial=float2(cos(axis),sin(axis));
                float2 orbit=radial*float2(1.,.844)*(scale-spin*(body.y+tail*tail*.064*sin(phase)));
                w.xz=center+float2(.667,.13)*draw+orbit;
                if(w.y>.0615)w.y+=.007*sin(t*1.745+id)-id*.003+draw*(.027+.011*sin(t*4.+id)+.021*smoothstep(.035,.208,body.x));
                // Lift the head only at the matching morsel, with a short suction stroke.
                float first=mealTime(id);
                float visit=clamp(floor((age-first)/1.30+.5),0.,id<3.5?2.:1.);
                float delta=age-first-1.30*visit;
                float rise=smoothstep(-.43,-.045,delta)*(1.-smoothstep(.065,.415,delta));
                float len=koiLength(id);
                float lip=.112-.003*len+.007*sin(t*1.745+id)-id*.003+draw*(.027+.011*sin(t*4.+id)+.021*smoothstep(.035,.208,.212*len));
                if(w.y>.075)
                    w.y+=(.205-lip)*rise*smoothstep(-.066,.205,body.x/len);
                o.w=w;o.p=UnityWorldToClipPos(w);
                o.c=v.color.rgb*(.74+.26*saturate(v.n.y));
                return o;
            }
            half4 frag(F i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half wave=tex2D(_Grain,i.w.xz*.265+_Time.y*float2(-.017,.029)).b;
                half3 coat=i.c;
                if(i.skin.w>.5){
                    float2 st=i.skin.xy;
                    float id=floor(i.skin.z+.5);
                    float u=st.x*54.+id*18.;
                    float v=st.y*91.+id*15.;
                    float blotch=sin(.82*u+cos(v*.69))+.56*cos(u*.71+v)+.33*sin(2.*u-1.38*v)+.16*cos(u*4.+v*3.25);
                    float mask=smoothstep(-.091,.073,blotch);
                    float cap=length((st-float2(.136,0.))*float2(1.,1.32));
                    if(id<.5) mask=max(mask*(1.-smoothstep(.054,.083,st.x)),1.-smoothstep(.031,.036,cap));
                    half3 ivory=half3(.993,.958,.858);
                    half3 red=half3(.989,.252,.085);
                    if(id>2.5 && id<3.5){ivory=half3(.99,.748,.239);red=half3(.961,.576,.142);}
                    coat=lerp(ivory,red,(id==1.||id==4.)?1.-mask:mask);
                    if(id==2.||id==4.)coat=lerp(coat,half3(.103,.164,.173),smoothstep(.751,.997,cos(1.28*u+.38*v)+.39*sin(1.61*v+u)));
                    float2 cell=st*float2(102.,116.);
                    cell.x+=.5*floor(cell.y);
                    float scales=1.-smoothstep(.015,.11,abs(length(frac(cell)-.5)-.39));
                    coat*=.944+.056*scales*(1.-smoothstep(.08,.149,st.x));
                    coat+=.066*exp(-abs(st.y)*102.);
                }
                half3 c=coat*(.819+.159*wave+.17*smoothstep(.62,.75,wave));
                c=lerp(c,half3(.09,.354,.292),.114);
                return half4(showPaint(weather(c,c*half3(1.03,.86,.616),c*half3(.423,.418,.38))),1);
            }
            ENDCG
        }
    }
    Fallback Off
}
