#ifndef NAGI_SKY
#define NAGI_SKY
#include "UnityCG.cginc"
sampler2D _SkyClear, _SkyDay, _SkyNight;
half _Twilight,_Sunset;
static const float2 kSun=float2(.52992,.848048);
static const half3 kRay=half3(.485,.416,.769);
half3 inPaint(half3 linearRGB)
{
    #ifdef UNITY_COLORSPACE_GAMMA
    return linearRGB;
    #else
    return LinearToGammaSpace(max(.00001h,linearRGB));
    #endif
}
half3 showPaint(half3 c)
{
    #ifdef UNITY_COLORSPACE_GAMMA
    return saturate(c);
    #else
    return GammaToLinearSpace(saturate(c));
    #endif
}
half3 weather(half3 daylight,half3 evening,half3 night){
    return daylight+(evening-daylight)*_Sunset+(night-daylight)*_Twilight;
}
// Move in angular space before folding the painted panorama. Multiplying
// UV velocity by the view heading used to stop the banks at the side of
// the platform. Both taps now move downwind, including across the folds.
float2 skyLongitude(float2 yaw,float front,float reverse){
    float2 a=abs(yaw);
    return .5+sign(yaw)*(min(a,1.317)*front-max(a-1.317,0.)*reverse);
}
half3 cloudBank(sampler2D painting,float2 u,float height,float weight){
    half3 a=inPaint(tex2D(painting,float2(u.x,height)).rgb);
    half3 b=inPaint(tex2D(painting,float2(u.y,height)).rgb);
    return lerp(a,b,weight);
}
half3 paintedSky(float3 dir)
{
    float angle=atan2(dot(dir.xz,float2(kSun.y,-kSun.x)),dot(dir.xz,kSun)+.000001);
    float a=abs(angle);
    float elev=asin(clamp(dir.y,-1.,1.));
    float v=elev*1.156+.006;
    // Same clock for both eyes, sky, windows, puddles and sea. A tap only
    // wraps while its contribution and the derivative of its weight are zero.
    float2 phase=frac(_Time.y/28.+float2(.5,0.))-.5;
    float w=smoothstep(0.,.5,abs(phase.x));
    float bank=smoothstep(.042,.244,v)*(1.-smoothstep(.732,.98,v));
    float sunsetSun=smoothstep(.057,.18,length(float2(angle*.81,v-.105)));
    float trail=1.-smoothstep(.68,.79,v)*smoothstep(.32,.55,angle);
    float nightEdge=1.-smoothstep(.137,.203,v-.29*smoothstep(.42,1.37,a));
    float moon=smoothstep(.061,.138,length(float2(angle*.86,v-.227)));
    half3 dusk=0.,night=0.;
    UNITY_BRANCH if(_Sunset>0.){
        float2 du=skyLongitude(angle-phase*(.133*bank*sunsetSun*trail),.377,.161);
        dusk=cloudBank(_SkyDay,du,saturate(v),w);
    }
    UNITY_BRANCH if(_Twilight>0.){
        float2 nu=skyLongitude(angle-phase*(.112*bank*nightEdge*moon),.377,.161);
        night=cloudBank(_SkyNight,nu,saturate(v),w);
    }
    half back=smoothstep(2.78,3.14,a);
    half top=smoothstep(.79,1.02,v);
    half3 reverseSky=lerp(half3(1,.721,.638),half3(.145,.472,.815),smoothstep(-.08,.68,v));
    half3 darkSky=lerp(half3(.188,.285,.57),half3(.024,.049,.185),smoothstep(-.07,.71,v));
    dusk=lerp(dusk,reverseSky,back);
    night=lerp(night,darkSky,back);
    dusk=lerp(dusk,half3(.092,.309,.654),top);
    night=lerp(night,half3(.016,.032,.116),top);
    // Keep high cloud edges crisp. Azimuth is eased near each join, then the
    // reverse sky dissolves in a lighter bank of haze instead of doubling the sun.
    float h=saturate(elev*1.28+.027);
    // Cross-fade two bounded translations. Both travel in the same
    // direction. The inactive sample resets at zero weight and zero slope.
    // Only painted cloud detail travels. Sun, haze and projection stay fixed.
    float speed=smoothstep(.059,.246,h)*(1.-smoothstep(.745,.956,h));
    // The high, thin vapour trail crosses the bright gap above the sun.
    // It belongs to the upper painting. Keep it single during bank blends.
    speed*=1.-smoothstep(.49,.708,h)*(1.-smoothstep(.19,.52,a));
    float2 sampleU=skyLongitude(angle-phase*(.152*speed),.3755,.293);
    half3 clearSky=cloudBank(_SkyClear,sampleU,h,w);
    half3 distant=lerp(half3(.754,.899,.994),half3(.08,.409,.772),smoothstep(.0,.68,h));
    clearSky=lerp(clearSky,distant,smoothstep(2.72,3.14,a));
    clearSky=lerp(clearSky,half3(.035,.265,.661),smoothstep(.84,1.,h));
    // Cyan in the clear belts, warm unbleached whites on the cloud tops.
    half blue=saturate((clearSky.b-clearSky.r)*1.24);
    clearSky.g+=blue*.026;
    clearSky.b*=.988-blue*.011;
    clearSky.r+=.027+.021*smoothstep(.46,.93,clearSky.r);
    float solar=length(dir-float3(.48294,.41572,.77067));
    float glow=.083/(.14+solar*1.41);
    clearSky+=half3(.72,.79,1.)*glow*glow*1.11;
    clearSky+=half3(1.,.936,.793)*(.42*exp(-solar*42.)+(1.-smoothstep(.012,.014,solar)));
    clearSky=lerp(clearSky,half3(.784,.913,.97),.65*(1.-smoothstep(-.025,.082,elev)));
    return weather(clearSky,dusk,night*.845);
}
#endif
