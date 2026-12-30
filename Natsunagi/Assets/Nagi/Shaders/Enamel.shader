Shader "Natsunagi/Enamel"
{
    Properties
    {
        _MainTex("Print",2D)="white"{}
        _Mask("Sky • sun • paper lanterns",2D)="white"{}
        _Grain("Cedar and clouds",2D)="gray"{}
        _RainAmount("Rain",Range(0,1))=0
        _Draw("Slide",Range(0,1))=0
        _BedLight("Lanterns",Range(0,1))=1
        _Kind("Finish",Float)=0
        _Gust("Local chime impulse",Vector)=(0,0,0,0)
        _Stroke("Pet",Vector)=(0,0,0,0)
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Twilight", Range(0,1))=0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull", Float)=2
    }
    SubShader
    {
        Tags{"RenderType"="Opaque" "Queue"="Geometry" "DisableBatching"="True"}
        Cull [_Cull]
        Pass
        {
            Tags{"LightMode"="ForwardBase"}
            CGPROGRAM
            #pragma multi_compile _ SHADOWS_SCREEN
            
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma shader_feature_local _ _STAMP _BOTANY _EMIT _DISTANT _PORT _WINDOW _KILN _FABRIC _RAIN _RIDGE _CALICO _QUILT _QUAY _BLADE
            #pragma shader_feature_local _ _HAND
            #include "NagiSky.cginc"
            #include "Footlight.cginc"
            #include "Moored.cginc"
            sampler2D _MainTex, _Mask;
            #ifndef _RAIN
            sampler2D _Grain;
            #endif
            #ifdef _QUAY
            #include "Masonry.cginc"
            #endif
            #ifdef _CALICO
            #include "Calico.cginc"
            #endif
            #ifdef _QUILT
            #include "Linen.cginc"
            #endif
            half _Kind,_Draw,_BedLight;
            float4 _Gust;
            #ifdef _RAIN
            #include "Showers.cginc"
            #endif
            #include "Suzumi.cginc"
            struct Input{
                float4 p:POSITION;
                float3 n:NORMAL;
                half4 col:COLOR;
                float2 uv:TEXCOORD0;
                float2 lm:TEXCOORD1;
                float3 light:TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Inter{
                float4 pos:SV_POSITION;
                half4 col:COLOR;
                float4 uv:TEXCOORD0;
                half3 light:TEXCOORD1;
                half3 n:TEXCOORD2;
                float3 p:TEXCOORD3;
                float4 castPos:TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO
            };
            Inter vert(Input v)
            {
                Inter o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p=mul(unity_ObjectToWorld,v.p).xyz;
                #ifdef _CALICO
                sleeping(p,v.uv);
                #endif
                p=mooredHull(p,_Kind);
                #ifdef _STAMP
                if(_Kind==8){
                    float3 anchor=v.light;
                    float phase=dot(anchor.xz,float2(.691,1.715));
                    float u=_Time.y*2.61+phase;
                    float windKick=_Gust.w*saturate(1.-distance(_Gust.xyz,anchor)*.38);
                    float theta=.154+.267*sin(u)+.186*sin(1.32*u+.14)+.121*cos(_Time.y*3.891)+.84*windKick;
                    float cs=cos(theta),sn=sin(theta);
                    float3 offset=p-anchor;
                    p=anchor+float3(cs*offset.x-sn*offset.y,sn*offset.x+cs*offset.y,offset.z);
                }
                #endif
                #if defined(_BLADE)
                float sway=sin(dot(p.xz,float2(.94,1.21))-_Time.y*1.54)+.43*sin(_Time.y*2.46-p.z*1.47+p.y);
                float flutter=_Kind==43?saturate(v.uv.x)*sin(dot(p,float3(3.7,-2.2,4.1))+3.8*_Time.y)*.014:0;
                p+=float3(.018*sway,flutter+.005*sway,.009*sway);
                #elif defined(_BOTANY)
                float wind=sin(p.x*2+p.z*1.72+_Time.y*.65)*.009+sin(p.z*1.3-_Time.y*1.09)*.006;
                p.x+=wind*min(2.6,max(0.,p.y));
                #elif defined(_FABRIC)
                float push=sin(_Time.y*1.59+p.x*.73+p.z*.42)*.024+sin(7.*v.uv.x+2.56*_Time.y)*.007;
                if(_Kind==51||_Kind==52){
                    float lift=v.uv.y*v.uv.y;
                    p.z+=push*lift*.65;
                    p.x+=.005*sin(_Time.y*1.16+p.x)*lift;
                }else if(_Kind==41||_Kind==42){
                    float3 along=(_Kind==41)?float3(1,0,0):float3(0,0,1);
                    float3 depth=(_Kind==41)?float3(0,0,1):float3(-1,0,0);
                    p+=along*v.lm.y*_Draw+depth*(.38*push*smoothstep(.13,1.,v.uv.y));
                }else p+=UnityObjectToWorldNormal(v.n)*push*smoothstep(.61,1.,v.uv.y);

                #endif
                if(_Kind==46 && v.uv.y>=9.){
                    float phase=v.uv.y;
                    float gust=sin(_Time.y*1.816-phase)+.423*sin(_Time.y*2.73-phase*.61);
                    float flex=v.uv.x*(.011+.034*gust);
                    float leaf=sin(dot(p,float3(7.3,5.2,2.9))-_Time.y*4.21)*v.uv.x;
                    p+=float3(flex,-abs(flex)*.134+.006*leaf,.56*flex+.004*leaf);
                }
                o.pos=UnityWorldToClipPos(p);o.p=p;
                o.uv=float4(v.uv,v.lm);o.n=UnityObjectToWorldNormal(v.n);
                o.col=v.col;o.light=_Kind==8?half3(.97,.46,.49):v.light;
                o.castPos=ComputeScreenPos(o.pos);return o;
            }
            half4 frag(Inter i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 base=i.col.rgb;
                float3 toEye=_WorldSpaceCameraPos-i.p;
                float dist=length(toEye);
                half3 view=toEye/max(.001,dist);
                half3 n=normalize(i.n);
                half3 key=kRay;
                half3 c;
                #if defined(_STAMP) || defined(_BOTANY)
                    #ifdef _STAMP
                    half4 printCol=tex2Dbias(_MainTex,float4(i.uv.xy,0,-.37));
                    #else
                    half4 printCol=tex2D(_MainTex,i.uv.xy);
                    #endif
                    #ifdef _BOTANY
                        if(_Kind==7){
                            half3 dye=inPaint(printCol.rgb);
                            half chroma=max(max(dye.r,dye.g),dye.b)-min(min(dye.r,dye.g),dye.b);
                            clip(min(printCol.a-.794,chroma+.19*(1.-dye.g)-.161));
                        } else clip(printCol.a-.46);
                    #endif
                    base*=inPaint(printCol.rgb);
                #endif
                #ifdef _PORT
                    half4 samplePort=tex2D(_MainTex,i.uv.xy);
                    clip(samplePort.a-.48);
                    half3 coast=inPaint(samplePort.rgb);
                    half windows=smoothstep(.768,.96,coast.r)*smoothstep(.133,.3,coast.r-coast.b);
                    half fade=saturate((dist-36.)*.0043+.11);
                    half value=dot(coast,half3(.25,.61,.14));
                    half3 evening=lerp(half3(.304,.275,.398),half3(.984,.676,.516),value)+.22*(coast-value);
                    evening=lerp(evening,half3(.814,.576,.627),fade*.58);
                    half3 midnight=half3(.047,.083,.189)+value*half3(.108,.157,.231);
                    midnight+=windows*half3(.55,.279,.082);
                    half3 clear=lerp(coast*half3(.902,.989,.992),half3(.579,.759,.902),fade*.84);
                    c=weather(clear,evening,midnight);
                #elif defined(_EMIT)
                    c=base*lerp(.99,.938,_Twilight);
                    if(i.p.x<-4.17 && i.p.x>-7.55 && i.p.z<-1.2 && i.p.z>-5.75)
                        c*=lerp(weather(half3(.72,.69,.62),half3(.51,.46,.39),half3(.13,.156,.216)),half3(1,1,1),_BedLight);
                    if(_Kind==32){
                        half eave=smoothstep(.57,.98,i.uv.y);
                        half sky=smoothstep(.19,.72,i.uv.y-.14*i.uv.x);
                        half3 reflected=lerp(half3(.172,.277,.296),half3(.614,.776,.845),sky);
                        half3 lit=lerp(half3(1.,.703,.345),half3(1.,.902,.61),i.uv.y);
                        c=base*weather(reflected*(1.-eave*.373),lerp(lit,reflected,.235),lit*(1.-.115*eave));
                    }
                    c+=half3(.038,.026,.007)*_Sunset;
                    c+=.068*pow(saturate(1-abs(dot(view,n))),3);
                #elif defined(_RIDGE)
                    float3 q=i.p;
                    float2 bend=tex2D(_Grain,q.xz*.011).gb-.48;
                    half grove=step(i.uv.x,-6.);
                    float3 uvw=q*lerp(.041,.171,grove)+float3(.017*bend.x,.035*bend.y,.021*bend.x);
                    half3 weight=abs(n)*abs(n);weight/=max(.001,weight.x+weight.y+weight.z);
                    half3 crown=tex2D(_MainTex,uvw.zy).rgb*weight.x+tex2D(_MainTex,uvw.xz).rgb*weight.y+tex2D(_MainTex,uvw.xy).rgb*weight.z;
                    half3 farTrees=tex2D(_MainTex,uvw.xz*.422+float2(.21,-.59)*uvw.y).rgb;
                    half slope=saturate(dot(n,key)*.66+.36);
                    half shade=.38*slope+.438*crown.r+.324*crown.g+.26*farTrees.r+.25*farTrees.g-.407;
                    half sun=smoothstep(.29,.83,shade);
                    half3 cold=half3(.067,.197,.218);
                    half3 leaf=lerp(cold,base*half3(.898,.943,.928),sun);
                    half broad=tex2D(_Grain,float2(q.x*.032+.009*q.y,q.z*.034-.021*q.y)).r;
                    half valley=saturate(.31+.41*slope+.33*broad);
                    leaf=lerp(half3(.081,.227,.212),leaf,valley);
                    leaf*=.732+.29*crown.r+.132*crown.g+.132*farTrees.g;
                    leaf+=half3(.098,.096,.032)*smoothstep(.682,.934,shade)*(.224+.78*crown.b);
                    half rock=tex2D(_Grain,float2(q.x*.64+q.z*.581,q.y)*.137).g;
                    half3 cliff=lerp(half3(.112,.201,.214),half3(.658,.634,.494),saturate(.25*rock+.46*farTrees.r+.26*slope));
                    half edge=smoothstep(-.74,1.97,q.y+.757*crown.g-.896*rock);
                    leaf=lerp(cliff,leaf,max(edge,grove));
                    half fleck=smoothstep(.36,.71,crown.g*.64+farTrees.r*.36+.12*(rock-.5));
                    leaf*=lerp(half3(.79,.86,.91),half3(1.15,1.12,.99),fleck);
                    leaf=lerp(leaf,half3(.683,.711,.644),.56*(1.-smoothstep(-1.15,-.69,q.y))*(.2+crown.r));
                    half haze=saturate(.049+smoothstep(17.,158.,dist)*.43+smoothstep(92.,296.,dist)*.414+.115*(1.-smoothstep(-.58,7.,q.y)));
                    half3 noon=lerp(leaf,lerp(half3(.328,.554,.685),half3(.659,.804,.927),smoothstep(69.,229.,dist)),haze);
                    half value=saturate(dot(leaf,half3(.25,.6,.15)));
                    half depth=smoothstep(40.,202.,dist);
                    half veil=.07+.50*depth+.11*(1.-smoothstep(-.58,8.,q.y));
                    half3 dusk=lerp(half3(.166,.177,.295),half3(.56,.446,.486),value);
                    dusk+=half3(.24,.116,.039)*smoothstep(.39,.81,value)*saturate(.54+.46*n.y);
                    dusk=lerp(dusk,half3(.891,.609,.614),veil);
                    half3 night=lerp(half3(.018,.046,.108),half3(.096,.166,.268),value);
                    night=lerp(night,half3(.155,.226,.436),veil*.87);
                    c=weather(noon,dusk,night);
                #elif defined(_DISTANT)
                    half facing=dot(n,key)*.5+.5;
                    half patina=tex2D(_Grain,i.p.xz*.21+i.p.y*float2(.086,.197)).g;
                    half3 day=base*lerp(half3(.53,.657,.739),half3(1.073,1.069,.993),facing)*(.886+.183*patina);
                    half3 night=base*half3(.13,.2,.373);
                    c=weather(day,day*half3(1.1,.985,.923),night);
                    half haze=saturate((dist-30)*.00395+.139);
                    half3 h=weather(half3(.638,.794,.892),half3(.98,.796,.78),half3(.15,.219,.438));
                    c=lerp(c,h,haze*.844);
                    UNITY_BRANCH if(i.uv.x>25.){
                        float z=i.uv.x-30.;
                        float2 bond=float2(z/.52,i.uv.y/.223);
                        bond.x+=.5*frac(floor(bond.y)*.5)*2.;
                        float2 seam=abs(frac(bond)-.5);
                        float2 aa=min(.46,fwidth(i.uv.xy)*float2(1.1,2.5));
                        half2 grout=smoothstep(float2(.483,.464)-aa,float2(.493,.49)+aa,seam);
                        half stone=.81+.18*frac(dot(floor(bond),float2(.731,.389)))-.25*max(grout.x,grout.y);
                        float4 d=z-float4(.03,1.765,3.93,6.34);
                        half glow=dot(exp2(-d*d*2.7),half4(.97,.84,.68,.49))+.29*exp2(-3.*(z-8.87)*(z-8.87));
                        float2 off=i.p.xy-float2(7.23,2.67);
                        glow*=exp2(-dot(off,off)*.53);
                        half depth=exp2(-.58*max(z,0.));
                        half3 bounce=weather(half3(.50,.458,.394),half3(.55,.35,.261),half3(.097,.135,.21));
                        c=half3(.027,.044,.073)+stone*(bounce*depth+half3(.695,.441,.209)*glow);
                    }
                #elif defined(_BLADE)
                    // Painted leaf veins, fine rim transmission and cool shaded backs.
                    float2 q=i.uv.xy;
                    half sun=saturate(dot(n,key)*.54+.46);
                    half patch=sin(i.p.x*5.1+i.p.y*2.5+i.p.z)*cos(i.p.z*3.3+i.p.x*.4);
                    half exposure=smoothstep(.26,.85,.83*sun+.26*patch+.08*(i.p.y-2.6));
                    half3 clear=base*lerp(half3(.64,.76,.85),half3(1.16,1.11,.85),exposure);
                    if(_Kind==43){
                        half keel=1.-smoothstep(.002,.012+min(.12,fwidth(q.y)),abs(q.y));
                        half vein=1.-smoothstep(.01,.047,abs(frac((q.x-abs(q.y)*.64)*5.+.5)-.5));
                        half glint=pow(1.-saturate(abs(dot(n,view))),3.);
                        clear+=half3(.18,.166,.043)*((keel+vein*.45)*(1.-smoothstep(1.5,4.7,dist))+.346*glint*exposure);
                        clear+=half3(.103,.075,.014)*pow(saturate(dot(-view,key)),4.);
                    }
                    half3 dusk=clear*half3(1.22,.857,.61)+half3(.055,.027,.016);
                    half3 night=clear*half3(.163,.267,.46)+half3(.015,.027,.058);
                    c=weather(clear,dusk,night);
                    c=lerp(c,weather(half3(.62,.801,.942),half3(.974,.698,.67),half3(.079,.128,.248)),saturate((dist-10.)*.008));
                #elif defined(_BOTANY)
                    half cool=saturate(.66-i.p.y*.096);
                    c=base*lerp(half3(1.,1.015,.913),half3(.782,.89,.957),cool);
                    c+=half3(.016,.02,.018);
                    c=lerp(c,half3(.607,.835,.89),.76*saturate((dist-9.)*.009));
                    c=lerp(c,c*half3(1.128,1.002,.858),_Sunset);
                    c=lerp(c,c*half3(.204,.291,.442)+half3(.015,.021,.042),_Twilight);
                    half grove=smoothstep(36.,60.,dist);
                    half v=dot(base,half3(.26,.6,.14));
                    half mist=smoothstep(40.,202.,dist);
                    half3 duskLeaves=lerp(half3(.208,.19,.309)+v*half3(.399,.318,.23),half3(.843,.574,.616),.07+.5*mist);
                    half3 darkLeaves=lerp(half3(.028,.053,.122)+v*half3(.086,.119,.173),half3(.151,.219,.418),.07+.44*mist);
                    c=lerp(c,duskLeaves,grove*_Sunset);
                    c=lerp(c,darkLeaves,grove*_Twilight);
                #elif defined(_WINDOW)
                    // A moving sky reflection in the cobalt carriage windows.
                    float3 reflected=reflect(-view,n);
                    reflected.y=max(.01,reflected.y*.527+.165);
                    half3 clouds=paintedSky(normalize(reflected));
                    half above=smoothstep(1.35,2.18,i.p.y);
                    half slide=smoothstep(.003,.062,abs(frac((i.p.z+i.p.x)*.92+i.p.y*.36)-.24));
                    c=lerp(base*half3(.38,.434,.558),clouds,.176+above*.367+(1.-slide)*.107);
                    c=lerp(c,c*half3(.57,.676,.799),_Twilight);
                #else
                    half3 light=i.light;
                    #ifdef _HAND
                        light=half3(.955,.694,.229);
                        float2 bay=abs(i.p.xz-float2(-2.,-11.62))-float2(4.12,.434);
                        half shadeShop=1.-smoothstep(.02,.42,max(bay.x,bay.y));
                        light=lerp(light,half3(.942,.301,.205),shadeShop);
                        // Moving props are excluded from the baked shop lighting.
                        // Ease from street light to the covered counter behind each door.
                        float2 workshop=abs(i.p.xz-float2(-3.64,-17.17))-float2(4.99,2.04);
                        half inside=1.-smoothstep(-.36,.28,max(workshop.x,workshop.y));
                        light=lerp(light,half3(.79,.121,.145),inside);
                        if(i.p.x<-4.17&&i.p.x>-7.55&&i.p.z<-1.2&&i.p.z>-5.75)
                            light=half3(.856,.071,.044);
                    #else
                        if(i.uv.z>=0) light=tex2Dlod(_Mask,float4(i.uv.zw,0,0)).rgb;
                    #endif
                    #ifndef _STAMP
                        half4 grain=tex2D(_Grain,i.uv.xy);
                        #ifdef _QUAY
                        base=masonry(i.p,i.uv.xy,n,base,_Kind);
                        #endif
                        #ifdef _QUILT
                        base=pattern(base,i.uv.xy,grain.a,_Kind);
                        #endif
                        #ifdef _CALICO
                        base=coat(base,i.p,i.uv.xy,n,view);
                        #endif
                        if(_Kind==1){
                            half3 wood=inPaint(tex2D(_MainTex,i.uv.xy*float2(1.19,.621)).rgb);
                            half grainL=dot(wood,half3(.371,.471,.158));
                            half sunbleach=smoothstep(.61,.8,grainL);
                            half wear=smoothstep(.12,.777,grain.b);
                            base*=.356+grainL*.993+grain.r*.233+wear*.094;
                            base+=half3(.066,.05,.024)*sunbleach;
                        }
                        if(_Kind==2) base*=.915+grain.a*.157;
                        // Arc length and a continuous cross-section angle on
                        // laid cord. Fade the fibres before they alias at a
                        // distance. A single mesh carries all three strands.
                        UNITY_BRANCH if(i.uv.z< -6.5 && (_Kind==0 || _Kind==6)){
                            float lay=3.*(i.uv.x-i.uv.y);
                            float across=fwidth(lay);
                            float twist=6.2831853*lay;
                            half ridge=cos(twist+.071*sin(4.18879*i.uv.x));
                            half split=smoothstep(-.994,-.483,ridge);
                            half detail=1.-smoothstep(.17,.59,across);
                            half grainLine=sin(6.2831853*(lay*6.+i.uv.x*2.)+.48*sin(twist));
                            half strands=(.727+.311*split+.078*ridge+.067*sin(twist))*
                                (1.+.059*grainLine*(1.-smoothstep(.029,.104,across)));
                            base*=lerp(.976,strands,detail);
                            base+=half3(.051,.042,.023)*detail*smoothstep(.47,.996,ridge);
                        }
                        #ifdef _KILN
                            half onBlue=step(.63,base.r);
                            half3 brush=inPaint(tex2D(_MainTex,i.uv.xy).rgb);
                            half motif=saturate((1.-brush.r)*1.077);
                            half3 blue=half3(.13,.264,.601);
                            half3 china=half3(1.,.984,.939);
                            base=lerp(lerp(china,blue,motif),lerp(half3(.141,.299,.645),china,motif),onBlue);
                        #endif
                        #ifdef _FABRIC
                            if(_Kind>50.){
                                base=shopTextile(base,i.uv.xy,_Kind);
                            }else{
                            half corner=smoothstep(.935,.959,i.uv.y);
                            half stripe=1.-smoothstep(.001,.0035,abs(i.uv.y-.916));
                            base=lerp(base,half3(.427,.542,.763),.75*corner+.52*stripe);
                            if(_Kind>40){
                                float hem=abs(i.uv.y-.962);
                                float wave=abs(i.uv.y-.88-.009*cos(i.uv.x*88.));
                                half trim=1.-smoothstep(.001,.003,min(hem,wave));
                                base=lerp(base,half3(.205,.378,.54),trim*.78);
                                base*=.926+.057*grain.g;
                            if(_Kind>40)light=half3(.878,.239,.048);
                            }
                            }
                        #endif
                        if(_Kind>=53 && _Kind<=57)base=smallCraft(base,i.uv.xy,_Kind,n,view);
                        if(_Kind==46 && i.uv.z< -1.5){
                            float s=abs(i.uv.w);
                            if(i.uv.z> -3.5){
                                // Paired veins follow the folded surface.
                                float u=-2.-i.uv.z;
                                float side=abs(frac((u-s*.101-s*s*.063)*7.36+.5)-.5);
                                half vein=1.-smoothstep(.013,.046+fwidth(side),side);
                                half rib=1.-smoothstep(.008,.026+fwidth(s)*.93,s);
                                half edge=smoothstep(.89,1.,s);
                                base*=.875+.124*u+.096*grain.g+.073*edge;
                                base+=half3(.23,.246,.091)*(rib*.74+vein*.33*(1.-s))*smoothstep(.03,.17,u);
                                // The rain beads follow a leaf's own coordinates,
                                // even when the blade bends or the head turns.
                                float seed=frac(i.uv.y*4.57);
                                float2 bead=(float2(u,i.uv.w)-float2(.29+.39*seed,seed<.42?-.44:.39))*float2(28.,11.);
                                half r2=dot(bead,bead);
                                half aa=clamp(fwidth(r2),.024,.92);
                                half dew=(1.-smoothstep(.69-aa,.99+aa,r2))*(1.-smoothstep(.14,.91,aa));
                                half glint=1.-smoothstep(.009,.198+aa*.18,dot(bead+float2(.26,.29),bead+float2(.26,.29)));
                                base=lerp(base,base*half3(.75,.91,.984)+.093+.21*r2+.46*glint,dew*.81);
                            }else{
                                half u=saturate(-i.uv.z-4.);
                                half radial=.5+.5*cos(16.*s/(.43+.65*u));
                                half vein=radial*radial*(1.-smoothstep(.08,.54,fwidth(s)));
                                base=lerp(base*half3(.842,.807,.984),base*1.073,u);
                                base+=half3(.068,.067,.052)*vein*smoothstep(.13,.48,u);
                                base+=half3(.07,.062,.041)*smoothstep(.75,1.,max(s,u));
                            }
                        }
                        if(_Kind==3){
                            base*=.847+grain.b*.151+grain.a*.104;
                            half4 salt=tex2D(_Grain,i.p.xz*.713);
                            base*=.889+salt.b*.156+salt.a*.075;
                        }
                    #endif
                    half ao=saturate(light.r);
                    half sunny=lerp(light.g,smoothstep(.025,.978,light.g),.64);
                    half bulb=light.b;
                    // Local light control only affects the sleeping alcove.
                    if(i.p.x<-4.17 && i.p.x>-7.55 && i.p.z<-1.2 && i.p.z>-5.75)
                        bulb*=lerp(.044,1.,_BedLight);
                    half top=n.y*.5+.5;
                    half inc=dot(n,key);
                    half bright=smoothstep(-.165,.314,inc);
                    half cast=sunny*bright;
                    half rim=pow(1-saturate(abs(dot(n,view))),3.6);
                    half3 bounce=lerp(half3(.724,.661,.635),half3(.776,.857,1.038),top);
                    // A little warm bounce under the eaves keeps stained cedar
                    // readable at noon. Contact areas stay dark.
                    half3 openSky=bounce*(.629+.438*ao)+half3(.034,.016,.009)*(1.-top)*ao;
                    half3 noon=base*lerp(openSky,half3(1.117,1.079,.989)+.073*saturate(inc),cast);
                    noon+=cast*half3(.041,.037,.019);
                    noon+=bulb*half3(.092,.067,.037);
                    noon*=lerp(.525,1.,ao);
                    noon+=half3(.046,.052,.075)*(1.-ao);
                    noon+=half3(.172,.192,.192)*rim*(.14+.64*cast);
                    half3 evening=base*lerp(half3(.703,.616,.664)*(.727+.303*ao),
                        half3(1.179,1.014,.822)+.119*saturate(inc),cast);
                    half3 gleam=half3(1,.76,.469);
                    evening+=gleam*cast*(.058+.171*rim);
                    evening+=bulb*(base*half3(.23,.128,.063)+half3(.047,.033,.009));
                    evening*=lerp(.629,1.,ao);
                    evening+=half3(.052,.048,.129)*(1.-ao);
                    half3 night=base*(half3(.228,.312,.521)*(.54+.38*top+.16*cast));
                    night+=half3(.022,.025,.061);
                    night+=bulb*(base*half3(.88,.551,.263)+half3(.168,.091,.033));
                    night*=lerp(.626,1.,ao);
                    night+=rim*half3(.021,.036,.066);
                    #ifdef _STAMP
                        noon=lerp(noon,base,.419);
                        evening=lerp(evening,base,.31);
                        night+=base*.09;
                    #else
                        half3 refl=reflect(-view,n);
                        half rDot=dot(refl,key);
                        half cone=min(.068,fwidth(rDot)*.55);
                        half flash=smoothstep(.977-cone,.9996+cone,rDot)*(.024/(.024+cone));
                        half porcelain=(_Kind==4 || _Kind==5 || _Kind==55 || _Kind==57)?1.:0.;
                        half spec=flash*lerp(_Kind==0?.21:.052,.567,porcelain)*cast;
                        half cloud=smoothstep(.498,.91,refl.y)*.087;
                        half specStrip=(1.-smoothstep(.026,.084,abs(refl.y-.45)))*.161;
                        half shine=(cloud+specStrip+.202*rim)*porcelain;
                        if(_Kind==55||_Kind==57||_Kind==4)shine=(cloud*.65+.087*rim+.047*smoothstep(.12,.96,refl.y)+.09*flash);
                        if(_Kind==53 || _Kind==54 || _Kind==56)shine=(.083*rim+.028*flash+.032*cloud);
                        noon+=half3(.721,.88,1.)*shine+half3(1.,.957,.806)*spec;
                        evening+=gleam*(shine*.787+spec);
                        night+=half3(.332,.457,.737)*shine+half3(.643,.444,.297)*spec;
                    #endif
                    c=weather(noon,evening,night);
                    #ifdef _RAIN
                        if(n.y>.88 && abs(i.p.y)<.08)
                            c=wetStone(c,i.p,view,ao,cast,grain);
                    #endif
                    half3 air=weather(half3(.728,.829,.925),half3(.98,.765,.747),half3(.084,.129,.246));
                    half mist=saturate((dist-5.8)*.0088);
                    #ifdef _QUAY
                        // Match sea cliffs to the aerial perspective of the wooded slopes.
                        if(_Kind>23.5){
                            mist=lerp(mist,.34*smoothstep(12.,145.,dist)+.66*smoothstep(105.,285.,dist),smoothstep(12.,46.,dist));
                            air=weather(half3(.39,.595,.72),half3(.85,.632,.59),half3(.07,.113,.19));
                        }
                    #endif
                    c=lerp(c,air,mist);
                #endif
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
            #pragma shader_feature_local _ _BOTANY _PORT
            #include "WalkDepth.cginc"
            ENDCG
        }
    }
    Fallback Off
}
