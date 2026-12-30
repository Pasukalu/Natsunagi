// Printed seigaiha cotton. Fade the thread at a distance to avoid shimmer.
half weave(float2 p) {
    float2 grid=p*float2(7.4,14.8);
    float j=floor(grid.y);
    float2 q=float2(frac(grid.x+.5*j)-.5,frac(grid.y)*.5);
    float h=sqrt(max(0.,.25-q.x*q.x));
    float2 second=float2(q.x-.5*sign(q.x+.00001),q.y-.5);
    float d=lerp(length(q),length(second),step(h,q.y));
    float aa=clamp(fwidth(d)*.69,.005,.044);
    float r=abs(frac(d*8.+.5)-.5)*.125;
    float ink=(1.-smoothstep(.006,.006+aa,r))*saturate(1.24-aa*26.);
    return ink;
}

float yarn(float d,float w,float aa){
    return 1.-smoothstep(w,w+aa,abs(d));
}
half3 pattern(half3 base,float2 uv,half grain,half kind){
    half3 ivory=half3(1.,.955,.859);
    half3 gold=half3(.975,.771,.476);
    float2 cloth=uv;
    float2 px=abs(ddx(uv))+abs(ddy(uv));
    float aa=max(.00042,max(px.x,px.y)*.72);
    half3 thread=half3(.191,.382,.477);
    if(kind==10 && uv.y> -1.5){
        float2 blocks=uv/float2(.325,.384)+float2(0.,.5);
        float2 d=abs(frac(blocks+.5)-.5)*float2(.325,.384);
        float seam=min(d.x,d.y);
        float running=.5+.5*cos(6.283185*(uv.x+uv.y)*92.);
        half edge=1.-smoothstep(.0004,.0026+aa,seam);
        base*=1.-.125*edge-.071*exp(-seam*82.);
        base+=.116*running*edge*saturate(1.-aa*195.);
        float foot=abs(uv.y-.647);
        float trim=1.-smoothstep(.119,.122+aa,foot);
        float wave=weave(uv*1.11);
        float binding=yarn(foot-.144,.002,aa)+yarn(foot-.121,.003,aa);
        half3 shade=base*half3(.56,.62,.72);
        base=lerp(base,shade,trim*.91);
        base=lerp(base,ivory,wave*(.118+.46*trim));
        base=lerp(base,gold,saturate(binding*.93));
        base+=.23*yarn(foot-.133,.0014,aa)*running*saturate(1.-aa*116.);
        // A scattered five-petal plum blossom, stitched on the foot band.
        float2 cell=float2(uv.x/.253+.5,uv.y-.647);
        float2 q=float2((frac(cell.x)-.5)*.253,cell.y+.028*sin(7.*floor(cell.x)));
        float r=length(q);
        float petal=cos(5.*atan2(q.y,q.x+.000001)+floor(cell.x));
        half bloom=1.-smoothstep(.039,.041+aa,r-.008*petal+.005*petal*petal);
        base=lerp(base,ivory,bloom*.92);
        base=lerp(base,gold,1.-smoothstep(.008,.010+aa,r));
    }else{
        bool fold=kind==10;
        float rose=fold?step(3.5,-uv.y):step(2.,uv.x);
        thread=lerp(thread,half3(.667,.269,.235),rose);
        cloth=fold?float2(uv.x,uv.y+3.+rose):float2((uv.x-4.*rose)*.433,uv.y*.237);
        float x=fold?cloth.y:abs(cloth.x);
        float d=abs(x-(fold?.101:.322));
        float trim=1.-smoothstep(.018,.019+aa,d);
        float piping=yarn(d-.030,.0018,aa)+yarn(d-.037,.0014,aa);
        float along=fold?cloth.x:cloth.y;
        float chevron=abs(frac(along*23.)-.5)*.039-.00975;
        float ribbon=yarn(x-(fold?.101:.322)-chevron,.001,aa);
        base=lerp(base,thread,saturate(trim*.94+piping*.86));
        base=lerp(base,ivory,ribbon*trim*.88);
        base=lerp(base,gold,yarn(d-.016,.001,aa)*.93);
        base*=1.-.071*yarn(d-.042,.0018,aa);
    }
    float2 period=cloth*float2(504.,459.);
    float2 visibility=1.-smoothstep(.16,.59,fwidth(period));
    float2 fibres=sin(6.283185*period)*visibility;
    return base*(.957+.087*grain+.038*fibres.x+.031*fibres.y);
}
