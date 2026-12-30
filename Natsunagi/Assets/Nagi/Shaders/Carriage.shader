Shader "Natsunagi/Carriage" {
    Properties{
        _SkyClear("Cumulus",2D)="white"{}
        _SkyDay("Golden hour",2D)="white"{}
        _SkyNight("Starlight",2D)="black"{}
        _Twilight("Twilight",Range(0,1))=0
        _Sunset("Sunset",Range(0,1))=0
    }
    SubShader{
        Tags{"Queue"="Transparent-10" "RenderType"="Transparent" "DisableBatching"="True"}
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite Off Cull Off
        Pass{
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "NagiSky.cginc"
            struct Input{float4 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Inter{float4 pos:SV_POSITION;float3 world:TEXCOORD0;half3 normal:TEXCOORD1;half2 uv:TEXCOORD2;UNITY_VERTEX_OUTPUT_STEREO};
            Inter vert(Input v){
                Inter o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.world=mul(unity_ObjectToWorld,v.p).xyz;
                o.normal=UnityObjectToWorldNormal(v.n);
                o.uv=v.uv;
                o.pos=UnityObjectToClipPos(v.p);
                return o;
            }
            half4 frag(Inter i):SV_Target{
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 view=normalize(_WorldSpaceCameraPos-i.world);
                float3 n=normalize(i.normal);
                float3 reflected=reflect(-view,n);
                reflected.y=clamp(.258+reflected.y*.628,0.,.899);
                half3 reflection=paintedSky(normalize(reflected));
                // Train panes have outward-facing normals. The viewer's
                // side, not the pane's fixed position, controls the coating.
                half external=smoothstep(-.04,.06,dot(view,n));
                half fres=pow(1.-saturate(dot(view,n)),3.);
                half x=frac(i.uv.x-.34*i.uv.y+.06*view.z);
                half spec=1.-smoothstep(.048,.055,abs(x-.223));
                spec+=1.-smoothstep(.014,.017,abs(x-.317));
                half3 c=lerp(half3(.164,.299,.499),reflection,.324+.44*i.uv.y);
                c+=spec*half3(.124,.143,.192)*(1.-_Twilight*.66);
                half alpha=lerp(.024,.258,external)+fres*lerp(.129,.421,external)+spec*lerp(.028,.065,external);
                return half4(showPaint(c),saturate(alpha));
            }
            ENDCG
        }
    }
    Fallback Off
}
