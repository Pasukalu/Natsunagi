#ifndef NAGI_LAGOON
#define NAGI_LAGOON
// Crossed wave trains in metres. All uses share a single clock and the
// phase depends only on world position (including the two VR eye views).
// The surfaces never amplify a compressed 4x4 texel block into a caustic.
float4 harbourWaves(float2 p,float t,float pixel){
    float4 swell=sin(p.x*float4(1.43,-2.68,3.87,.83)+p.y*float4(2.17,1.44,1.13,-4.21)
                     +t*float4(-.83,.61,-1.07,.94));
    p+=.068*swell.zw+.039*swell.yx;
    float4 chop=sin(p.x*float4(4.1,-6.12,8.54,5.8)+p.y*float4(9.45,7.39,-5.71,14.32)
                    +t*float4(-1.68,1.24,-1.36,-1.77)+swell.ywxz);
    p+=.018*chop.zw;
    float4 ripple=sin(p.x*float4(17.1,-9.38,21.5,15.28)+p.y*float4(23.8,31.7,-14.6,37.16)
                    +t*float4(-2.63,2.02,1.86,-3.17)+.94*chop.wxyz);
    float4 fine=sin(p.x*float4(26.1,-24.1,32.2,49.4)+p.y*float4(63.7,85.14,-51.92,92.11)
                    +t*float4(-3.29,3.56,2.77,-4.25)+.68*ripple.zxwy);
    fine*=1.-smoothstep(.01,.047,pixel);
    ripple*=1.-smoothstep(.027,.115,pixel);
    chop*=1.-smoothstep(.09,.33,pixel);
    return .456+float4(dot(swell,float4(.127,.088,.061,.043)),
                       dot(chop,float4(.098,.079,.058,.042))+.044*swell.y,
                       dot(ripple,float4(.084,.078,.063,.041))+.051*chop.z,
                       dot(fine,float4(.108,.072,.065,.057))+.063*ripple.w);
}
// Two non-aligned, changing curvatures give sharp focus at intersections
// and softer arcs between them. Use pixel footprints to integrate the ridges.
half sandFocus(float2 p,float t,float pixel){
    float4 bend=sin(p.x*float4(4.73,-3.71,6.38,1.72)+p.y*float4(3.17,6.86,-2.43,-5.03)
                   +t*float4(-.96,1.14,.77,-.82));
    p+=.077*bend.xy+.061*bend.wz;
    float4 a=p.x*float4(11.31,-8.58,5.97,16.98)+p.y*float4(7.14,13.22,-16.95,5.13)
             +t*float4(-1.39,1.55,.81,-.97)+.58*bend.ywxz;
    float4 v=sin(a);
    float2 arc=float2(v.x+.57*v.z+.34*v.y,v.y+.49*v.w-.41*v.x);
    float2 width=clamp(fwidth(arc)*.48,.008,.61);
    float2 band=1.-smoothstep(.021-width,.179+width,abs(arc));
    band*=.118/(.118+width*.48);
    float focus=dot(band,float2(.68,.56))+.32*band.x*band.y;
    focus*=.64+.26*bend.z+.18*v.w;
    return focus*(1.-smoothstep(.066,.21,pixel));
}
#endif
