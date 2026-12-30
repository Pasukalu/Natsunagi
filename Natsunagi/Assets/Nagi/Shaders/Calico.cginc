// Coordinates in Mugi's frame. One dynamic draw and no skeleton.
float4 _Stroke;
float3 catLocal(float3 p){return (p-float3(-5.53,.958,-.48))*float3(-1,1,-1);}
void sleeping(inout float3 p,float2 uv){
    float3 q=catLocal(p);
    float breath=sin(2.21*_Time.y)+.21*sin(4.42*_Time.y-.9);
    float part=uv.x;
    float chest=smoothstep(.085,.243,q.y)*smoothstep(-.213,.056,q.z);
    p.y+=.0046*chest*breath;
    float head=1.-smoothstep(-.115,.011,q.z);
    float nod=head*smoothstep(.072,.167,q.y);
    p.y+=nod*(.00175*breath+.012*_Stroke.x);
    p.x+=nod*_Stroke.x*.008;
    if(abs(part-3.)<.5){
        float tip=smoothstep(.238,.358,q.y);
        float flick=pow(saturate(sin(_Time.y*.617)),40.)*sin(21.*_Time.y);
        p.z+=tip*.014*(flick+_Stroke.y);
        p.x+=tip*.013*_Stroke.y;
    }
    if(part>4.5){
        float tail=uv.y*uv.y*uv.y;
        p.y+=tail*(.003+.003*sin(_Time.y*1.89)+.052*_Stroke.x);
        p.z+=tail*(.012*sin(_Time.y*1.14)+.031*_Stroke.y);
    }
}
half3 coat(half3 c,float3 p,float2 uv,half3 n,half3 view){
    float3 q=catLocal(p);
    // The patches wrap over each side without the intersections of
    // additional ellipsoids. Narrow, softly broken edges look like fur.
    float2 st=float2(q.x+.37*q.z,q.y-.62*q.z);
    // Bend the short nap around the cheeks and haunch. Filter the hair
    // breakup before it becomes narrower than one pixel in either eye.
    float span=max(length(ddx(q)),length(ddy(q)));
    float sharp=1.-smoothstep(.0018,.005,span);
    float2 brush=float2(st.x,st.y+.227*st.x*st.x+.046*sin(10.*st.x));
    half4 grain=tex2D(_Grain,st*float2(38.,8.));
    half4 nap=tex2D(_Grain,brush*float2(6.3,33.));
    float dx=.0042*(grain.g-.5)+.0023*sin(st.y*159.+st.x*71.)+.0021*sharp*(nap.b-.5);
    float soft=min(.045,span*1.3);
    half3 orange=half3(.925,.564,.238);
    half3 brown=half3(.248,.194,.171);
    if(abs(uv.x-1.)<.1){
        float a=length((q-float3(.248,.258,.121))*float3(4.36,7.73,5.32));
        float b=length((q-float3(.284,.105,-.067))*float3(9.,9.,7.));
        float d=length((q-float3(-.005,.222,.208))*float3(8.6,9.9,6.2));
        c=lerp(c,orange,1.-smoothstep(.931-soft,1.027+soft,a+dx*12.));
        c=lerp(c,brown,1.-smoothstep(.935-soft,1.031+soft,min(b,d)+dx*10.));
    }
    if(abs(uv.x-2.)<.1){
        float left=q.y+.716*(q.x+.159)-.207+dx;
        float right=q.y-.85*(q.x+.159)-.208+dx;
        float top=smoothstep(.195,.306,q.y);
        c=lerp(c,orange,smoothstep(.001,.004,left)*smoothstep(.012,.042,-q.x-.147+dx)*top);
        c=lerp(c,brown,smoothstep(.001,.004,right)*smoothstep(.0,.036,q.x+.174+dx)*top);
        float crown=q.y-.268+.47*abs(q.x+.158);
        c=lerp(c,orange,(1.-smoothstep(-.199,-.136,q.x))*smoothstep(.01-soft,.022+soft,crown+dx)*smoothstep(.182,.236,q.y));
        c=lerp(c,brown,smoothstep(-.144,-.077,q.x)*smoothstep(.006-soft,.019+soft,crown+dx)*smoothstep(.19,.249,q.y));
    }
    if(uv.x>4.5){
        float u=uv.y+dx*1.9;
        c=lerp(orange,brown,smoothstep(.104,.139,u)*(1.-smoothstep(.333,.364,u))+smoothstep(.585,.614,u)*(1.-smoothstep(.702,.734,u)));
        c=lerp(c,half3(.998,.93,.81),smoothstep(.753,.791,u));
    }
    half fluff=pow(1.-saturate(dot(view,n)),3.);
    half tuft=.966+.071*grain.r+sharp*.118*(nap.g-.5);
    float shade=smoothstep(.003,.046,q.y);
    half velvet=lerp(.76,1.,shade);
    return velvet*(c*tuft+half3(.154,.109,.068)*fluff);
}
