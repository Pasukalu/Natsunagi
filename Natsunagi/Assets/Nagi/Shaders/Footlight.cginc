#ifndef NAGI_FOOTLIGHT
#define NAGI_FOOTLIGHT
#include "AutoLight.cginc"
// Screen-space main-light shadows include visible avatars and objects with
// ShadowsOnly renderers. The painted world light remains independent.
float4 _UdonNagiSoleA;
float4 _UdonNagiSoleB;
inline half soleContact(float3 p,float4 sole) {
    float3 d=p-sole.xyz;
    float r=max(.026,sole.w);
    return saturate(1.-dot(d.xz,d.xz)/(r*r))*saturate(1.-abs(d.y)/(.10+.43*r))*step(.01,sole.w);
}
inline half3 walkShade(half3 paint,float3 p,half up,float4 shadow,half night) {
    half cast=0.;
    #if defined(SHADOWS_SCREEN)
        cast=1.-unitySampleShadow(shadow);
    #else
        // A short penumbra remains on clients without a shadow atlas.
        float4 root=.5*(_UdonNagiSoleA+_UdonNagiSoleB);
        float2 disp=p.xz-root.xz;
        float rad=max(.04,root.w);
        float2 proj=float2(dot(disp,float2(.53,.848))+.93*rad,dot(disp,float2(.848,-.53)))/rad;
        cast=.44*saturate(1.-dot(proj*proj,float2(.17,.46)))*step(.01,root.w)*saturate(1.-abs(p.y-root.y)*3.1)*saturate(up);
    #endif
    half nearGround=max(soleContact(p,_UdonNagiSoleA),soleContact(p,_UdonNagiSoleB))*saturate(up*1.66);
    half amount=max(.33*nearGround,.50*cast*(1.-.58*night));
    return paint*(1.-half3(1.,.92,.77)*amount);
}
#endif
