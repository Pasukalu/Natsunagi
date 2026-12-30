Shader "Natsunagi/Inland Sea"
{
    Properties{
        _SkyClear("Cumulus",2D)="white"{}
        _SkyDay("Golden hour",2D)="white"{}
        _SkyNight("Starlight",2D)="black"{}
        _Grain("Wave bands",2D)="gray"{}
        _StepA("Footfall A",Vector)=(0,0,10,0)
        _StepB("Footfall B",Vector)=(0,0,10,0)
        [HideInInspector] _Hanabi ("Show clock", Float) = -1
        [HideInInspector] _Shell0 ("Burst A", Vector) = (0,0,0,-10)
        [HideInInspector] _Shell1 ("Burst B", Vector) = (0,0,0,-10)
        [HideInInspector] _Shell2 ("Burst C", Vector) = (0,0,0,-10)
        [HideInInspector] _Shell3 ("Burst D", Vector) = (0,0,0,-10)
        [HideInInspector] _Hue0 ("Shell A", Vector) = (0,0,0,0)
        [HideInInspector] _Hue1 ("Shell B", Vector) = (0,0,0,0)
        [HideInInspector] _Hue2 ("Shell C", Vector) = (0,0,0,0)
        [HideInInspector] _Hue3 ("Shell D", Vector) = (0,0,0,0)
        _Sunset("Sunset",Range(0,1))=0
        _Twilight("Twilight", Range(0,1))=0
    }
    SubShader{
        Tags{"RenderType"="Opaque" "Queue"="Geometry+456" "DisableBatching"="True"}
        Cull Off
        Blend SrcAlpha OneMinusSrcAlpha
        Stencil { Ref 64 WriteMask 96 Comp Always Pass Replace }
        Pass{
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            #include "Lagoon.cginc"
            #include "Hanabi.cginc"
            sampler2D _Grain;
            float4 _StepA,_StepB;
            float footfall(float2 q,float4 stepData){
                float t=stepData.z;
                float d=length(q-stepData.xy);
                float x=d-.61*t;
                return (1.-smoothstep(.006,.036,abs(x))) * saturate(1.-t*.93) * stepData.w
                    + (1.-smoothstep(.006,.028,abs(x+.119))) * saturate(.62-t*.63)*stepData.w;
            }
            struct Input{float4 p:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;float3 p:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.p);o.p=mul(unity_ObjectToWorld,v.p).xyz;return o;
            }
            float edge(float2 p,float2 d){
                p=abs(p)-d;
                return length(max(0.,p))+min(max(p.x,p.y),0.);
            }
            // Distance from the actual waterline. Piers are only dimmed,
            // while waves break against solid walls, rocks and abutments.
            float littoral(float2 q,half noise){
                float coast=edge(q-float2(-.824,-.5),float2(8.22,7.49));
                coast=min(coast,edge(q-float2(9.081,-7.8925),float2(1.708,15.5125)));
                coast=min(coast,edge(q-float2(-4.748,-15.42),float2(12.132,7.425)));
                coast=min(coast,edge(q-float2(2.362,-24.949),float2(1.733,2.122)));
                // Two bridge bents, then the curved seawall of the far village.
                coast=min(coast,edge(float2(q.x-9.003,abs(q.y+32.705)-3.1),float2(1.841,.515)));
                float x=q.x-9.003;
                float seawall=max(abs(x)-23.91,q.y+41.985+.014*x*x);
                coast=min(coast,seawall+.83*noise);
                float2 cap=q-float2(-31.,75.);
                float2 ellipse=float2(.927*cap.x+.375*cap.y,-.375*cap.x+.927*cap.y);
                coast=min(coast,length(ellipse*float2(.608,1.))-8.27+1.52*noise);
                return coast;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 ray=i.p-_WorldSpaceCameraPos;
                float dist=length(ray);
                ray=ray/max(.001,dist);
                float2 q=i.p.xz;
                float2 st=float2(dot(q,float2(kSun.y,-kSun.x)),dot(q,kSun));
                float t=_Time.y;
                float2 drift=float2(.0041,.015);
                half angle=saturate(-ray.y);
                half horizon=smoothstep(52.,211.,dist);
                half resolve=1.-smoothstep(19.,76.,dist);
                // Long capillary bands over a rolling swell. Independent
                // headings keep the effect from reading as a scrolling tile.
                half r0=tex2D(_Grain,st*float2(.0092,.0235)+t*drift*.46).g;
                half r1=tex2D(_Grain,st*float2(.024,.109)-t*drift*.663+.079*r0).b;
                half r2=tex2D(_Grain,q*float2(.086,.157)+t*drift.yx+.068*r1).g;
                half r3=tex2D(_Grain,st*float2(.093,.519)-t*drift*1.312+.036*r2).b;
                // Crossfade to continuous, world-space waves within wading
                // distance. Never threshold block-compressed noise near feet.
                float pixel=max(length(ddx(q)),length(ddy(q)));
                float nearField=1.-smoothstep(12.,37.,dist);
                UNITY_BRANCH if(nearField>0.){
                    float4 resolved=lerp(float4(r0,r1,r2,r3),harbourWaves(q,t,pixel),nearField);
                    r0=resolved.x;r1=resolved.y;r2=resolved.z;r3=resolved.w;
                }
                half swell=sin(.346*st.x+2.378*st.y+4.26*r0-.775*t);
                half ripple=sin(1.76*st.x+7.24*st.y+3.4*r1-.97*t);
                half waves=.386*r1+.214*r2+.248*r0+.152*r3+.035*swell+.013*resolve*ripple;
                half chop=waves-.44;
                half high=r3-.44;
                float coast=littoral(q,r0-.438);
                half shoal=1.-smoothstep(.54,8.9,coast+.84*swell+3.51*chop);
                half depth=saturate(.65*shoal+.68*smoothstep(.126,.745,angle));
                half3 clearSea=lerp(half3(.046,.337,.528),half3(.069,.666,.725),depth);
                half3 duskSea=lerp(half3(.133,.337,.579),half3(.162,.579,.677),depth);
                half3 nightSea=lerp(half3(.031,.104,.229),half3(.032,.201,.276),depth);
                half3 sea=weather(clearSea,duskSea,nightSea);
                // Subtle transparent blue shadows below intermittent crests.
                half waveBands=.52*smoothstep(.294,.465,waves)+.48*smoothstep(.47,.565,waves);
                sea*=.844+.238*waveBands+.254*chop+.13*(r0-.44);
                half3 reflection=normalize(half3(ray.x+.115*chop,angle+.028+.264*chop+.053*high,ray.z-.08*chop));
                half3 sky=paintedSky(reflection);
                half fresnel=pow(saturate(1-angle),3.7);
                half contrast=saturate(.128+.354*fresnel+.225*chop+.086*(_Sunset+_Twilight));
                half3 c=lerp(sea,sky*half3(.829,.942,1.),contrast);
                // Airy cyan along submerged edges and fine silver glancing
                // ridges, kept narrow when looking down from the wharf.
                half whisker=1.-smoothstep(.008,.061+fwidth(waves),abs(waves-.514+.068*swell));
                half3 gleam=weather(half3(.203,.356,.314),half3(.437,.236,.172),half3(.036,.145,.194));
                c+=gleam*whisker*(.19+.24*shoal)*smoothstep(.373,.633,r2)*resolve;

                float2 direction=normalize(ray.xz+float2(.00001,0.));
                half sx=dot(direction,kSun);
                half sun=smoothstep(.824,1.,sx);
                half core=sun*sun;core=core*core*core;
                // A soft solar corridor, thin intermittent bright crests, and a
                // few sharp points of light. Fade subpixel crests with distance.
                half facets=r1*.42+r3*.35+r2*.23+.021*swell;
                half aa=clamp(fwidth(facets)*.39,.024,.156);
                half sparkle=smoothstep(.623-aa,.638+aa,facets+.059*core-.024*angle);
                half streak=smoothstep(.515,.623,facets+core*.125-.028*r0);
                half3 solar=weather(half3(.795,.919,1.),half3(1.,.681,.358),half3(.338,.464,.842));
                c=lerp(c,solar,core*streak*(.157+.37*_Sunset));
                c+=solar*sun*(.037+.152*streak+.124*_Sunset);
                half3 glint=weather(half3(.883,.993,1.),half3(1.,.837,.558),half3(.248,.438,.552));
                c+=glint*sparkle*(.31+.706*sun)*(.27+.73*resolve);
                half edgeLight=smoothstep(.672,.764,r3+.126*r2)*smoothstep(.449,.683,r1+.1*swell);
                c+=glint*edgeLight*(.137+.114*sun)*resolve;

                // Local shelter, moving lace around the tide line, and refracted
                // strokes in the exceptionally clear water right by the stairs.
                float pier=edge(q-float2(3.945,12.3),float2(1.288,5.367));
                pier=min(pier,edge(q-float2(3.945,19.876),float2(2.927,2.111)));
                pier=min(pier,edge(q-float2(-6.649,12.803),float2(3.668,2.528)));
                pier=min(pier,edge(q-float2(-4.417,8.613),float2(1.039,1.671)));
                pier=min(pier,edge(q-float2(8.769,-32.976),float2(2.197,9.77)));
                // Project the lookout roof and stairs onto the water.
                float west=edge(q-float2(-14.21,-28.49),float2(2.23,1.68));
                west=min(west,edge(q-float2(-14.323,-24.74),float2(.91,2.08)));
                pier=min(pier,west);
                float2 maru=q-float2(-6.72,-25.139);
                maru.y-=.08749*maru.x+.077*sin(.631*t-1.99);
                float boat=length(maru*float2(.259,1.))-.982;
                pier=min(pier,boat);
                half shadow=1.-smoothstep(-.49,1.711,min(coast,pier)+.711*chop);
                c*=lerp(half3(1,1,1),half3(.38,.627,.731),shadow*.873);
                half waterLight=1.-smoothstep(.019,.075+min(.052,pixel),abs((r1-r2)+.254*high));
                c+=waterLight*half3(.059,.125,.104)*depth*resolve*(1.-.75*_Twilight);
                float bank=min(coast,boat+.072);
                float surge=.29+.162*sin(1.551*t+4.931*r0)+.071*swell+.633*chop;
                float delta=bank-surge+.186*high;
                half stroke=1.-smoothstep(.018,.126,abs(delta));
                half lace=(1.-smoothstep(.008,.081,abs(delta-.271-.494*chop)))*.43;
                half backwash=saturate(.54-delta*.764)*smoothstep(.214,.61,r2+.194*high);
                half froth=saturate((stroke+lace)*smoothstep(.283,.599,r1+.269*high)+backwash*.66);
                half3 foam=weather(half3(.792,.986,.991),half3(1.,.833,.646),half3(.204,.411,.578));
                c=lerp(c,foam,froth*.943);

                // Approximate a broken, view-correct reflection of the tower.
                // Height is derived by reflecting the line of sight in the water.
                float2 toBeacon=float2(-31.,75.)-_WorldSpaceCameraPos.xz;
                float forward=dot(toBeacon,direction);
                float across=dot(toBeacon,float2(-direction.y,direction.x));
                float reach=length(i.p.xz-_WorldSpaceCameraPos.xz);
                float above=max(.02,_WorldSpaceCameraPos.y-i.p.y);
                float altitude=above*(forward/max(.05,reach)-1.);
                float mirrored=altitude+chop*12.+high*2.;
                float offset=abs(across+chop*22.+high*3.28);
                half inside=smoothstep(4.5,6.3,mirrored)*(1.-smoothstep(16.4,18.9,mirrored));
                half tower=(1.-smoothstep(1.03,2.32,offset))*inside*smoothstep(.33,.581,r1+.16*high);
                half3 stripes=lerp(half3(.979,.844,.683),half3(.843,.302,.197),1.-smoothstep(.46,1.04,abs(abs(mirrored-10.5)-2.31)));
                c=lerp(c,stripes,tower*(.386-.271*_Twilight));
                half beacon=(1.-smoothstep(.211,3.469,offset))*smoothstep(6.,15.,mirrored)*(1.-smoothstep(18.,25.,mirrored));
                c+=half3(1.,.708,.32)*beacon*smoothstep(.471,.596,facets)*(.116+.418*_Sunset+.607*_Twilight);
                UNITY_BRANCH if(_Hanabi>=0.){
                    half3 echoes=fireColumn(_Shell0,_Hue0,_WorldSpaceCameraPos.xz,direction,above,reach,chop,high,facets);
                    echoes+=fireColumn(_Shell1,_Hue1,_WorldSpaceCameraPos.xz,direction,above,reach,chop,high,facets);
                    echoes+=fireColumn(_Shell2,_Hue2,_WorldSpaceCameraPos.xz,direction,above,reach,chop,high,facets);
                    echoes+=fireColumn(_Shell3,_Hue3,_WorldSpaceCameraPos.xz,direction,above,reach,chop,high,facets);
                    c+=echoes*(1.-.68*shadow)*_Twilight;
                }
                // Tide around Akari's apron resolves into broken strips at distance.
                float2 cape=q-float2(-31.,75.);
                float2 local=float2(dot(cape,float2(.92718,.37461)),dot(cape,float2(-.37461,.92718)));
                float contour=length(local*float2(.59,1.))-8.87;
                float surgeRock=contour+chop*2.8+.14*swell+.34*sin(local.x*2.+t*.86);
                half cove=1.-smoothstep(-.54,2.06,surgeRock);
                half whitewater=(1.-smoothstep(.05,.62+fwidth(contour)*.32,abs(surgeRock-.17)))*smoothstep(.31,.61,r1+.21*high);
                c=lerp(c,c*half3(.61,1.09,.948)+foam*.046,cove*.9);
                c=lerp(c,foam,.54*whitewater);
                half3 rim=weather(half3(.415,.646,.86),half3(.824,.731,.765),half3(.141,.211,.379));
                c=lerp(c,rim,horizon*.669);
                float basin=edge(q-float2(14.251,19.747),float2(3.127,4.944));
                basin=min(basin,edge(q-float2(2.427,-30.2065),float2(4.158,3.1265)));
                basin=min(basin,edge(q-float2(10.54,20.837),float2(.741,.88)));
                basin=min(basin,edge(q-float2(5.611,-26.39),float2(.87,.817)));
                basin=min(basin,edge(q-float2(-1.132,-26.738),float2(.68,.917)));
                basin+=.347*sin(q.x*1.82)+.316*sin(q.y*2.51)+.451*(r0-.5);
                half clear=1.-smoothstep(-.635,1.15,basin);
                half alpha=1.;
                if(clear>0.){
                    // A raking ray can pass through a shallow patch but miss
                    // the sand completely. This depth-writing pass precedes
                    // the skybox, so never blend with an unfilled background.
                    // Project onto the two sand quads in shallows.py, fading
                    // to opaque water just inside their 2.09 m skirts.
                    float2 bed=q+ray.xz*(.509/max(.001,angle));
                    float rimA=edge(bed-float2(14.251,19.747),float2(5.205,7.034));
                    float rimB=edge(bed-float2(2.427,-30.2065),float2(6.248,5.2165));
                    clear*=1.-smoothstep(-.84,-.055,min(rimA,rimB));
                    half rings=footfall(q,_StepA)+footfall(q,_StepB);
                    half3 shore=weather(half3(.065,.56,.727),half3(.131,.49,.548),half3(.047,.233,.319));
                    c=lerp(c,shore,.39*clear*angle);
                    c+=glint*(.067*waterLight+.105*whisker)*clear*nearField*saturate(.57+chop*2.);
                    c+=rings*foam*.79;
                    alpha=lerp(1.,saturate(.254+.706*pow(1.-angle,2.6)+.18*chop+.22*sparkle+.46*rings),clear);
                    if(ray.y>0.){
                        c=lerp(c,shore,.43);alpha=.53;
                    }
                }
                return half4(showPaint(c),alpha);
            }
            ENDCG
        }
    }
    Fallback Off
}
