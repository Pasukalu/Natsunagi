Shader "Natsunagi/Hanabi" {
    Properties {
        _Sunset("Sunset", Range(0,1))=0
        _Twilight("Twilight", Range(0,1))=0
        [HideInInspector] _Hanabi ("Show clock", Float) = -1
        [HideInInspector] _Shell0 ("Burst A", Vector) = (0,0,0,-10)
        [HideInInspector] _Shell1 ("Burst B", Vector) = (0,0,0,-10)
        [HideInInspector] _Shell2 ("Burst C", Vector) = (0,0,0,-10)
        [HideInInspector] _Shell3 ("Burst D", Vector) = (0,0,0,-10)
        [HideInInspector] _Hue0 ("Shell A", Vector) = (0,0,0,0)
        [HideInInspector] _Hue1 ("Shell B", Vector) = (0,0,0,0)
        [HideInInspector] _Hue2 ("Shell C", Vector) = (0,0,0,0)
        [HideInInspector] _Hue3 ("Shell D", Vector) = (0,0,0,0)
    }
    SubShader {
        Tags { "Queue"="Transparent+26" "RenderType"="Transparent" "DisableBatching"="True" }
        Cull Off ZWrite Off Blend One One
        Pass {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "Hanabi.cginc"
            struct app {
                float4 p:POSITION;
                float3 direction:NORMAL;
                float2 q:TEXCOORD0;
                float2 group:TEXCOORD1;
                float3 trail:TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct v2f {
                float4 pos:SV_POSITION;
                half2 uv:TEXCOORD0;
                half3 glow:TEXCOORD1;
                half2 shape:TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            float3 star(float3 velocity,float t,float seed,float tail){
                float3 p=velocity*(1.116*(1.-exp(-1.716*t)));
                p.x+=.592*t*t+tail*tail*(seed-.3);
                p.y-=1.714*t*t+tail*tail*1.62;
                p.z+=.263*t*t;
                return p;
            }
            float3 ascent(float3 center,float t,float lane){
                float k=saturate(1.+t*.755);
                float3 p=center;
                p.y=lerp(-1.09,center.y,k*(1.58-.58*k));
                // Rockets share a narrow launching raft during the lateral fan salvos.
                float fan=smoothstep(59.,61.,_Hanabi);
                p.x-=(1.-k)*(center.x-4.)*lerp(.22,.71,fan);
                p.z+=fan*(1.-k)*(.78*(94.-center.z));
                p.x+=sin(k*11.+lane)*.147*k*(1.-k);
                return p;
            }
            v2f vert(app v) {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f,o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float lane=v.group.x, family=v.group.y;
                float4 shell=lane<.5?_Shell0:(lane<1.5?_Shell1:(lane<2.5?_Shell2:_Shell3));
                float4 hue=lane<.5?_Hue0:(lane<1.5?_Hue1:(lane<2.5?_Hue2:_Hue3));
                float t=_Hanabi-shell.w;
                // Cull entire inactive lanes before calculating trajectories.
                o.pos=float4(-3,-3,2,1);
                if(t< -1.34 || t>3.52 || hue.w<.01)return o;
                float k=v.trail.x, a=v.trail.y, b=v.trail.z;
                float2 q=float2(v.q.x,v.q.y*2.-1.);
                float3 right=UNITY_MATRIX_V[0].xyz, up=UNITY_MATRIX_V[1].xyz;
                float3 p;
                half3 rgb=hue.rgb;
                half energy=0.,ribbon=0.,haze=0.;
                float width;
                const half3 amber=half3(1.,.651,.243);
                const half3 cream=half3(1.,.908,.643);
                if(family>3.5){
                    if(t<0.||t>2.8)return o;
                    // Very diffuse coloured light in maritime haze.
                    width=hue.w*(.53+.97*saturate(t));
                    energy=(.39*exp(-4.*t)+.088)*(1.-smoothstep(.55,2.5,t));
                    p=shell.xyz+float3(1.,-1.,0.)*t;
                    haze=1.;
                } else if(family>2.5){
                    float delay=k*.0165;
                    float u=t-delay;
                    if(u>0.||u< -1.32)return o;
                    p=ascent(shell.xyz,u,lane)+v.direction*(delay*.805);
                    p.y-=delay*delay*2.12;
                    rgb=lerp(cream,amber,saturate(delay*4.));
                    width=k<.5?.714:(.137+.226*a)*(1.-delay*.69);
                    energy=k<.5?2.8:(.69+.86*b)*(1.-delay)*(1.-delay);
                } else {
                    bool ring=family>1.5;
                    bool inner=family>.5 && !ring;
                    bool finale=shell.w>=90.;
                    bool fan=shell.w>=60.&&!finale;
                    bool brocade=shell.w>=30.&&shell.w<60.;
                    bool canopy=hue.w>20.;
                    bool willow=finale?(canopy||shell.w>114.):(canopy||(!fan&&lane>2.5));
                    bool comet=fan && abs(shell.x-4.)>22.;
                    bool goldRain=willow&&shell.w>108.;
                    // The pistil opens behind the outer stars. Reuse the ring particles
                    // for a five-petal bloom, a silver halo, or falling gold.
                    if(inner)t-=.184+.073*a;
                    if(ring)t-=willow?.59:(lane<1.5?.31:.045);
                    if(t<0.)return o;
                    float life=ring?1.58+.37*a:(inner?1.02+.81*a:(willow?2.68+.82*a:1.62+1.04*a));
                    if(t>life)return o;
                    float3 dir=v.direction;
                    // Fibonacci spheres for peonies, plus a tilted ring that
                    // can be seen edge on from the fishing harbour.
                    float speed=ring?1.164:(inner?.322+.304*b:.82+.223*b);
                    if(willow&&!inner)dir.y=.31+.77*dir.y;
                    if(comet&&!inner&&!ring){
                        // An outward-facing bouquet on each end of the sweep.
                        dir.y=.24+.85*dir.y;
                        dir.x+=sign(shell.x-4.)*.22;
                    }
                    if(brocade&&!inner&&!ring){
                        // Azimuthal clusters, lit in the shell's own colour.
                        speed*=.895+.111*cos(8.*atan2(dir.y,dir.x));
                    }
                    if(ring){
                        float az=atan2(dir.y,dir.x);
                        if(willow){
                            speed=.71+.129*sin(7.*az);
                            dir=float3(cos(az),.38+.11*cos(7.*az),sin(az));
                        }else if(fan){
                            speed=.73+.14*sin(6.*az);
                            dir.z=.29*sin(az*3.);
                        }else if(brocade&&lane>1.5){
                            float rollAngle=.41*sign(shell.x-4.);
                            float v=az+rollAngle;
                            dir=float3(cos(v),sin(v),.405*cos(az*2.));
                            speed=.864+.147*cos(az*2.);
                        }else if(lane<.5){
                            speed=.54+.154*cos(5.*az-1.57);
                            dir.z=.26*sin(az*5.);
                        }else if(lane<1.5){
                            speed=.742;
                            dir.yz=float2(.69*dir.y+.35*dir.x,.72*dir.y);
                        }
                    }
                    float3 velocity=dir*(hue.w*speed);
                    if(inner)rgb=lane<.5?half3(1.,.26,.16):(lane<1.5?cream:(lane<2.5?amber:half3(1.,.93,.74)));
                    if(ring)rgb=willow?amber:(lane<.5?half3(1.,.71,.87):(lane<1.5?half3(.73,.94,1.):cream));
                    if(inner){
                        if(finale)rgb=lerp(cream,hue.rgb,.42);
                        if(fan)rgb=lerp(hue.rgb,cream,.68);
                        rgb=lerp(cream,rgb,smoothstep(.12,.64,t));
                    }
                    if(!ring && !inner)rgb=lerp(rgb,cream,.13*smoothstep(.12,.94,b));
                    float fade=smoothstep(.018,.158,t)*(1.-smoothstep(life*.545,life,t));
                    float twinkle=.73+.27*cos(13.7*t+a*71.+sin(b*21.+t*9.66));
                    energy=fade*(.91+.924*b)*lerp(1.,twinkle,saturate(t-.22));
                    width=(.306+.217*a)*(inner?.84:1.);
                    if(!inner&&!ring){
                        half3 ember=willow?half3(1.,.57,.18):lerp(hue.rgb,cream,.58);
                        rgb=lerp(rgb,ember,smoothstep(.44,.83,t/life));
                    }
                    if(goldRain&&!inner){
                        rgb=lerp(rgb,lerp(amber,cream,.42+.23*a),smoothstep(.27,1.31,t));
                        energy*=1.+.32*smoothstep(.45,1.56,t);
                    }
                    if(k<.5){
                        p=shell.xyz+star(velocity,t,a,0.);
                        energy*=1.96;
                        width*=1.+.21*exp(-3.*t);
                        rgb=lerp(rgb,cream,.28*exp(-4.*t));
                    } else if(k<4.5){
                        float span=ring?.167:(inner?.421:(willow?1.76:(comet?1.206:.921)));
                        float n=ring?1.:(inner?3.:4.);
                        float ageA=(k-1.)*span/n, ageB=k*span/n;
                        if(t<=ageA)return o;
                        float3 p0=star(velocity,t-ageA,a,ageA);
                        float3 p1=star(velocity,max(0.,t-ageB),a,min(t,ageB));
                        float3 edge=p0-p1;
                        float2 tangent=float2(dot(edge,right),dot(edge,up));
                        float size=length(tangent);
                        float2 axis=float2(-tangent.y,tangent.x)/max(.00001,size);
                        float roll=lerp(ageB,ageA,v.q.y)/span;
                        width=(inner?.114:.174)*(1.-roll*.562)*(.78+.44*a);
                        p=shell.xyz+lerp(p1,p0,v.q.y)+width*q.x*(axis.x*right+axis.y*up);
                        // Shape the trail continuously between segments.
                        energy*=saturate(size*7.)*pow(saturate(1.-roll),1.29)*.66*saturate(t*2.38);
                        rgb=lerp(rgb,amber,roll*(willow?.986:.51));
                        ribbon=1.;
                    } else {
                        float delay=(k-4.72+.77*b)*(willow?.475:.302);
                        if(t<=delay)return o;
                        p=shell.xyz+star(velocity,t-delay,a,delay)+dir.yzx*(delay*.312);
                        // Outer stars seed three curling fragments in the closing salvos.
                        // These are the same three glitter quads used earlier in each trail.
                        float branch=6.2831853*(k-5.)/3.+a*5.39;
                        float split=smoothstep(.47,1.98,t);
                        if(finale){
                            p+=float3(cos(branch),sin(branch)-.41,sin(branch+.62))*(.058*hue.w*split);
                            width*=.88;
                        }else width*=.73;
                        rgb=lerp(amber,cream,b);
                        energy*=.359+.871*pow(abs(sin(8.13*t+7.59*k+53.23*a)),4.);
                    }
                }
                // Keep falling embers above the physical waterline.
                if(family<2.5)energy*=smoothstep(-1.14,.95,p.y);
                if(ribbon<.5)p+=width*(q.x*right+q.y*up);
                o.pos=UnityWorldToClipPos(p);
                o.uv=q;
                o.shape=half2(ribbon,haze);
                o.glow=max(0.,rgb*rgb*energy);
                return o;
            }
            half4 frag(v2f i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half d=dot(i.uv,i.uv);
                half w=lerp(d,i.uv.x*i.uv.x,i.shape.x);
                half soft=exp2(-5.6*w);
                half sharp=exp2(-39.*w);
                half glow=lerp(.31*soft+1.47*sharp,soft,i.shape.y);
                return half4(i.glow*glow,0.);
            }
            ENDCG
        }
    }
    Fallback Off
}
