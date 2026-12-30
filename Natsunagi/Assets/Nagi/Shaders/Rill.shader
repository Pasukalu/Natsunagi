Shader "Natsunagi/Rill" {
 Properties { _Twilight("Night",Float)=0 _Sunset("Evening",Float)=0 }
 SubShader {
  Tags { "Queue"="Transparent-8" "RenderType"="Transparent" }
  ZWrite Off Blend SrcAlpha OneMinusSrcAlpha Cull Back
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #pragma multi_compile_instancing
   #include "NagiSky.cginc"
   struct In {float4 p:POSITION; float3 n:NORMAL; float2 u:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct Out {float4 pos:SV_POSITION; float3 w:TEXCOORD0; half3 n:TEXCOORD1; float3 u:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO};
   Out vert(In a){
      Out o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
      float3 p=mul(unity_ObjectToWorld,a.p).xyz;
      float3 n=UnityObjectToWorldNormal(a.n);
      float t=_Time.y, y=a.u.y, s=a.u.x*6.2831853;
      float alpha=1;
      if(y>2.){
          float f=frac(t*(2.36+frac(a.u.x*7.1)*1.45)+y);
          float r=lerp(.013,.056,frac(5.72*a.u.x))*f;
          p.xz+=float2(cos(s),sin(s))*r;
          p.y+=f*(1.-f)*(.026+.112*frac(3.41*a.u.x))-.002;
          alpha=smoothstep(0.,.2,f)*(1.-smoothstep(.66,.99,f));
      } else {
          float run=38.*y-t*22.;
          p+=n*(.00059*sin(run+3.*s)+.00049*sin(run*1.56-2.*s)+.0006*cos(run*.65));
          p.xz+=float2(sin(y*17.-t*9.),cos(y*13.-t*8.))*.00125*y;
          alpha=1.-smoothstep(.988,1.012,y);
      }
      o.w=p; o.n=n; o.u=float3(s,y,alpha);o.pos=UnityWorldToClipPos(p);
      return o;
   }
   half4 frag(Out i):SV_Target {
      UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
      float s=i.u.x, y=i.u.y,t=_Time.y;
      float phase=36.*y-t*21.;
      float f=sin(phase+2.*s)+.55*cos(1.7*phase-3.*s);
      half3 v=normalize(_WorldSpaceCameraPos-i.w);
      half3 n=normalize(i.n+float3(.072*sin(phase+s),f*.086,.082*cos(1.34*phase-s)));
      half3 refl=reflect(-v,n);
      half edge=pow(1.-saturate(dot(n,v)),2.4);
      half glint=smoothstep(.81,.995,dot(refl,half3(.36,.75,-.55)));
      half streak=1.-smoothstep(.012,.145,abs(refl.x+.43+.113*f));
      half sky=smoothstep(-.32,.69,refl.y+.27*f);
      half3 pool=lerp(half3(.09,.401,.426),half3(.64,.91,.954),sky);
      half shimmer=.5+.5*sin(s*4.+y*4.+.61*f);
      half bead=y>2.?1.:0.;
      half gloss=saturate(.66*edge+.58*glint+.38*streak+.22*shimmer+.55*bead);
      half3 c=lerp(pool,half3(.966,1.,.997),gloss);
      c=weather(c,c*half3(1.,.89,.746),c*half3(.43,.6,.77));
      return half4(showPaint(c),i.u.z*saturate(.227+.18*sky+.493*gloss+.12*bead));
   }
   ENDCG
  }
 }
 Fallback Off
}
