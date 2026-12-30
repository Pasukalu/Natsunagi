            #include "NagiSky.cginc"
            #include "Showers.cginc"
            sampler2D _ReflectionTex0, _ReflectionTex1;
            float4 _ReflectionTex0_TexelSize;
            half _Mode;
            #if defined(NAGI_TIDE_PORTRAIT)
            float4 _UdonNagiVisitor;
            float shallows(float2 q){
                // The two clear sand beds and their ramp aprons, in world metres.
                float2 a=abs(q-float2(14.251,19.747))-float2(3.127,4.944);
                float2 b=abs(q-float2(2.427,-30.2065))-float2(4.158,3.1265);
                float2 east=abs(q-float2(10.54,20.837))-float2(.741,.88);
                float2 south=abs(q-float2(5.611,-26.39))-float2(.87,.817);
                float2 west=abs(q-float2(-1.132,-26.738))-float2(.68,.917);
                float edge=min(min(max(a.x,a.y),max(b.x,b.y)),min(max(east.x,east.y),min(max(south.x,south.y),max(west.x,west.y))));
                return 1.-smoothstep(.04,1.27,edge);
            }
            #endif
            struct V {float4 vertex:POSITION;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct F {float4 pos:SV_POSITION;float4 uv:TEXCOORD0;float3 w:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
            F vert(V v){
                F o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_OUTPUT(F,o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos=UnityObjectToClipPos(v.vertex);
                o.uv=ComputeNonStereoScreenPos(o.pos);
                o.w=mul(unity_ObjectToWorld,v.vertex).xyz;
                return o;
            }
            half4 frag(F i):SV_Target {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                // The SDK supplies independent textures for each eye. Discard its
                // fallback texture when mirrors are unavailable.
                clip(_ReflectionTex0_TexelSize.z-12.);
                float2 q=i.w.xz;
                if(_Mode>1.5){
                    float2 ellipse=(q-float2(-14.293,-16.417))/float2(1.901,1.544);
                    clip(1.-dot(ellipse,ellipse));
                }
                float3 look=_WorldSpaceCameraPos-i.w;
                float distanceToWater=length(look);
                float cosine=saturate(look.y/max(distanceToWater,.001));
                float2 uv=i.uv.xy/i.uv.w;
                float t=_Time.y;
                float2 a=tex2D(_Grain,q*float2(.68,1.52)+float2(.033,-.083)*t).gb;
                float2 b=tex2D(_Grain,q.yx*float2(1.03,.66)+float2(-.063,.028)*t).bg;
                float2 ripple=(a+.53*b-.765);
                #if defined(NAGI_TIDE_PORTRAIT)
                float clearBay=shallows(q);
                // Project the submerged ray to the sand 50 cm below the surface.
                // Reduce only the portion that looks through the local wader.
                float2 segment=-look.xz*(.50/max(.025,look.y));
                float2 delta=_UdonNagiVisitor.xy-q;
                float2 nearest=delta-segment*saturate(dot(delta,segment)/max(dot(segment,segment),.0001));
                float overlap=(1.-smoothstep(.115,.315,length(nearest)))*_UdonNagiVisitor.w*clearBay;
                // Limit displacement near the contact line and avoid wrapping across the frame.
                float2 edgeUV=min(uv,1.-uv);
                float edgeFade=smoothstep(.001,.019,min(edgeUV.x,edgeUV.y));
                float amt=lerp(.014,.0046,clearBay)*(1.-.94*overlap)*edgeFade;
                float aspectScale=abs(UNITY_MATRIX_P._m00)/max(.01,abs(UNITY_MATRIX_P._m11));
                uv+=ripple*float2(aspectScale,1.)*amt*saturate(3.4/max(.12,distanceToWater));
                uv=clamp(uv,.5*_ReflectionTex0_TexelSize.xy,1.-.5*_ReflectionTex0_TexelSize.xy);
                #else
                float amt=_Mode<1.5?.0012:.0077;
                uv+=ripple*float2(.58,1.)*amt*saturate(3.4/max(.12,distanceToWater));
                #endif
                half4 pixel=unity_StereoEyeIndex==0?tex2D(_ReflectionTex0,uv):tex2D(_ReflectionTex1,uv);
                clip(pixel.a-.012);
                half3 paint=inPaint(pixel.rgb);
                half along=pow(1.-cosine,2.);
                half coverage;
                if(_Mode<.5){
                    coverage=(.54+.31*along)*(.9+.17*a.y);
                    #if defined(NAGI_TIDE_PORTRAIT)
                    // Shallow water transmits most incident light when viewed from above.
                    // Preserve the silhouette at grazing angles, with a softer night floor.
                    half grazing=along*along;
                    half shallowWeight=lerp(.115,.084,_Twilight)+.142*along+.59*grazing;
                    coverage=lerp(coverage,shallowWeight*(.94+.11*a.y),clearBay);
                    coverage*=1.-.84*overlap;
                    #endif
                    paint=paint*half3(.82,.92,.98)+half3(.012,.063,.087)*(1.-_Twilight);
                }else if(_Mode<1.5){
                    coverage=(.55+.21*along)*saturate(rainField(q).y*1.19);
                    paint=paint*half3(.86,.89,.94)+half3(.034,.049,.06)*(1.-_Twilight);
                }else{
                    coverage=.4+.31*along;
                    paint=paint*half3(.79,.93,.89)+half3(.027,.066,.055)*(1.-_Twilight);
                }
                coverage*=1.-smoothstep(11.,20.,distanceToWater);
                return half4(showPaint(paint),saturate(coverage*pixel.a));
            }
