#include "UnityCG.cginc"
struct AppDepth {
    float4 vertex:POSITION;
    float3 normal:NORMAL;
    float2 uv:TEXCOORD0;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
struct DepthVarying {
    V2F_SHADOW_CASTER;
    float2 uv:TEXCOORD1;
    UNITY_VERTEX_OUTPUT_STEREO
};
#if defined(_BOTANY) || defined(_PORT)
sampler2D _MainTex;
half _Kind;
#endif
DepthVarying walkDepthVertex(AppDepth v){
    DepthVarying o;
    UNITY_SETUP_INSTANCE_ID(v);
    UNITY_INITIALIZE_OUTPUT(DepthVarying,o);
    UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    o.uv=v.uv;
    TRANSFER_SHADOW_CASTER_NORMALOFFSET(o)
    return o;
}
float4 walkDepthFragment(DepthVarying i):SV_Target{
    UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
    #if defined(_BOTANY)
        half4 paint=tex2D(_MainTex,i.uv);
        if(_Kind==7){
            half3 dye=paint.rgb;
            #ifndef UNITY_COLORSPACE_GAMMA
                dye=LinearToGammaSpace(max(.00001h,dye));
            #endif
            half chroma=max(max(dye.r,dye.g),dye.b)-min(min(dye.r,dye.g),dye.b);
            clip(min(paint.a-.794,chroma+.19*(1.-dye.g)-.161));
        }else clip(paint.a-.46);
    #elif defined(_PORT)
        clip(tex2D(_MainTex,i.uv).a-.48);
    #endif
    SHADOW_CASTER_FRAGMENT(i)
}

