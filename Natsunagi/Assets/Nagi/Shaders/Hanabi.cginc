#ifndef NAGI_HANABI
#define NAGI_HANABI
// The same positions and clocks drive the world-space stars and their
// reflection. Off is negative, including while the scene is being loaded.
float _Hanabi;
float4 _Shell0,_Shell1,_Shell2,_Shell3;
float4 _Hue0,_Hue1,_Hue2,_Hue3;

half3 fireColumn(float4 shell,float4 hue,float2 origin,float2 dir,float above,
                 float reach,float slope,float rough,half facets){
    float t=_Hanabi-shell.w;
    float2 toBurst=shell.xz-origin;
    float front=dot(toBurst,dir);
    float sideways=dot(toBurst,float2(-dir.y,dir.x));
    float bounce=above*(front/max(.03,reach)-1.);
    // A viewer looking across a ripple sees fragments of both the inner
    // stars and the outer shell. Their envelope spreads with the burst.
    float rad=hue.w*(.16+.91*(1.-exp(-1.68*max(0.,t))));
    float horiz=(sideways+slope*31.+rough*5.8)/max(1.7,rad);
    float vert=(bounce-shell.y+1.54*t*t+slope*33.+rough*8.)/max(4.,rad);
    half rain=step(20.,hue.w)+step(114.,shell.w);
    half linger=saturate(rain);
    half seen=saturate(front*.15)*smoothstep(-.03,.115,t)*
        (1.-smoothstep(1.26+.29*linger,2.69+.72*linger,t));
    half mask=exp2(-1.55*horiz*horiz-.46*vert*vert);
    half glitter=smoothstep(.444,.641,facets+.083*rough);
    half lines=glitter*(.56+1.36*smoothstep(.012,.082,abs(slope+rough*.18)));
    half core=exp2(-6.*horiz*horiz-1.3*vert*vert);
    half3 fall=lerp(hue.rgb,half3(1.,.68,.28),.48*linger*smoothstep(.62,1.89,t));
    half3 tint=lerp(fall,half3(1.,.88,.61),.38*core);
    return tint*seen*(mask*(.118+.82*lines)+.23*core*glitter);
}
#endif
