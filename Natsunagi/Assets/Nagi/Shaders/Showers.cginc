#ifndef NAGI_SHOWERS
#define NAGI_SHOWERS
// All three passes use the same world-space field. Never let a stone's
// chart, a per-tile random tint or the mortar gap decide the water level.
sampler2D _Grain;
half _RainAmount;
half2 rainField(float2 p)
{
    // Continuous, world-locked domain warp. Blend off-axis taps across the
    // texel grid before forming the waterline to avoid the angular hard lip.
    float2 r=float2(.847*p.x-.532*p.y,.532*p.x+.847*p.y);
    float2 flow=tex2D(_Grain,r*.161+.346).gb-.47;
    float2 fine=tex2D(_Grain,p*.337-r*.064).gb-.47;
    float2 q=p+.238*flow+.069*fine;
    float2 uv=q*float2(.075,.094)+.12;
    half4 broad=tex2D(_Grain,uv)*.5+.25*(tex2D(_Grain,uv+float2(.0021,.0013))+tex2D(_Grain,uv-float2(.0021,.0013)));
    half4 islands=tex2D(_Grain,q*float2(.176,.233)+broad.g*.088);
    half detail=tex2D(_Grain,r*.641+fine*.027).b;
    float level=broad.b*.581+islands.g*.312+broad.g*.167+.043*(detail-.452)+.026*fine.x;
    // Pools collect along the curb and below the eaves, including one
    // at the seaward bend, with small, irregular islands of dry stone.
    float2 quay=(p-float2(-10.86,-21.547))*float2(.381,1.34);
    float2 lane=(p-float2(-3.64,-13.02))*float2(.433,1.08);
    float2 post=(p-float2(4.384,-1.776))*float2(.841,.286);
    float bowl=min(dot(quay,quay),min(dot(lane,lane),dot(post,post)));
    level+=.105*(1.-smoothstep(.14,1.24,bowl));
    // Feather the lip in screen space to prevent sparkling thin edges.
    half w=clamp(fwidth(level)*.92,.002,.026);
    return half2(smoothstep(.36,.546,level),smoothstep(.497-w,.569+w,level));
}
half3 wetStone(half3 c,float3 p,half3 eye,half ao,half sun,half4 grit){
    half2 wet=rainField(p.xz);
    c*=.927+.105*grit.a;
    c*=lerp(half3(1,1,1),half3(.623,.682,.712),wet.x*(1.-sun*.27)*.83);
    c+=half3(.085,.136,.158)*wet.x*(1.-saturate(eye.y))*(.47+.53*ao)*(1.-.69*_Twilight);
    return c;
}
// An isolated late drop, with two damped, expanding capillary rings.
// The phase and impact point are different under each section of eaves.
float3 lateRain(float2 p){
    float2 cell=p*.94;
    float2 id=floor(cell);
    float seed=frac(dot(id,float2(.381966,.71829)));
    float2 q=frac(cell)-.5+.22*(frac(seed*float2(5.37,7.27))-.5);
    float t=frac(_Time.y*.172+seed*5.679);
    float r=length(q);
    float u=r-t*1.72;
    float wave=sin(131.*u)*(1.-smoothstep(.014,.079,abs(u+.012)))*
        smoothstep(.0,.023,t)*(1.-smoothstep(.022,.203,t))*(1.-smoothstep(.314,.382,r));
    return float3(q*wave/max(r,.012),abs(wave));
}
#endif
