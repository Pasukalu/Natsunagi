#ifndef NAGI_BAY_MOTION
#define NAGI_BAY_MOTION

// Coordinates are expressed in metres in the same frame used by the
// procedural island. Keep these functions identical for the hull and foam.
static const float tideLine=-1.177;

float2 turn2D(float2 p,float angle) {
    float s,c; sincos(angle,s,c);
    return float2(c*p.x-s*p.y,s*p.x+c*p.y);
}
float2 along(float2 p,float2 course) {
    return float2(course.x*p.x-course.y*p.y,course.y*p.x+course.x*p.y);
}
void track(float2 axis,float2 centre,float phase,float rate,out float2 xz,out float2 heading,out float knots) {
    float s,c; sincos(phase,s,c);
    xz=centre+axis*float2(c,s);
    float2 v=axis*float2(-s,c)*rate;
    knots=length(v);
    heading=v/knots;
}
void setSail(inout float3 p,inout float3 n,float2 clock,float2 centre,float2 axis,float rig) {
    float t=_Time.y;
    float a=t*clock.y+clock.x;
    float2 xz,heading;
    float speed;
    track(axis,centre,a,clock.y,xz,heading,speed);
    float wave=dot(xz,float2(.282,.138));
    // The windward side heels with the tack, then responds to the swell.
    float heel=.103*dot(heading,float2(.63,-.777))+.032*sin(1.792*t-wave);
    float pitch=.013*sin(t*2.018+wave)+.01*cos(t*1.089+clock.x);
    float lift=.066*sin(1.934*t+wave)+.026*cos(t*.787+wave);
    if(rig>0. && rig<.8)
        p.z+=rig*(.205*sin(.94*t+wave+.4*p.y)+.071*sin(p.y*2.413-3.48*t+wave));
    else if(rig>=1.)
        p.z+=(rig-1.)*(.106*sin(8.26*t-13.3*rig)+.051*sin(5.85*t+7.31*rig));
    p.yz=turn2D(p.yz,heel);n.yz=turn2D(n.yz,heel);
    p.xy=turn2D(p.xy,pitch);n.xy=turn2D(n.xy,pitch);
    p.xz=xz+along(p.xz,heading);
    n.xz=along(n.xz,heading);
    p.y+=tideLine+lift;
}
#endif
