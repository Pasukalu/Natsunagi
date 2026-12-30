#ifndef NAGI_MOORED
#define NAGI_MOORED

// The stern, the copper nameplate, and the short ends of both mooring
// lines share one rigid motion. At the bollards the rope weight is zero.
float3 mooredHull(float3 p,half kind)
{
    float3 result=p;
    bool aboard=kind==6.;
    #ifdef _STAMP
        aboard=aboard || (kind==0. && p.z<-23.55 && p.z>-26.95 && p.x>-11.3 && p.x<-.98);
    #endif
    UNITY_BRANCH if(aboard)
    {
        const float3 anchor=float3(-6.72,-1.156,-25.139);
        float3 v=p-anchor;
        float h=_Time.y;
        float heave=.064*sin(h*1.434+1.29)+.021*sin(h*2.133-.73);
        float pitch=.019*sin(1.426*h-.27)+.006*sin(h*2.133+.5);
        float roll=.043*sin(1.789*h+.03)+.011*cos(1.434*h);
        float yaw=.0094*sin(.519*h);
        float2 a=float2(cos(roll),sin(roll));
        v.yz=float2(dot(v.yz,float2(a.x,-a.y)),dot(v.yz,a.yx));
        a=float2(cos(pitch),sin(pitch));
        v.xy=float2(dot(v.xy,float2(a.x,-a.y)),dot(v.xy,a.yx));
        a=float2(cos(yaw),sin(yaw));
        v.xz=float2(dot(v.xz,float2(a.x,-a.y)),dot(v.xz,a.yx));
        v+=float3(.039*sin(.773*h),heave,.077*sin(.631*h-1.99));
        // The gangplank is pinned to the dock. Limit motion at its hinge and the standing deck.
        float weight=smoothstep(.0,1.0,(-22.94-p.z)/.87)*.098;
        result=lerp(p,v+anchor,weight);
    }
    return result;
}
#endif
