#ifndef NAGI_MASONRY
#define NAGI_MASONRY
// Quay and Ishi contain four murals each. Take derivatives before folding
// to avoid a line of blurred mips on the stone edges.
half3 squareSample(float2 st,float2 corner){
    float2 t=1.-abs(frac(st*.5)*2.-1.);
    return inPaint(tex2Dgrad(_MainTex,corner+.008+t*.484,ddx(st)*.484,ddy(st)*.484).rgb);
}
half3 masonry(float3 p,float2 uv,half3 n,half3 color,half kind){
    float2 face=abs(n.z)>abs(n.x)?p.xy:p.zy;
    if(abs(n.y)>.738)face=p.xz;
    half3 d;
    if(kind<20.5){
        float2 wallUV=face*float2(.293,.397)+float2(.23,.15);
        half3 blocks=squareSample(wallUV,float2(0,.5));
        d=blocks*1.17+.019;
        half tide=smoothstep(-1.054,-.38,p.y+.095*blocks.g);
        half alga=smoothstep(.553,.748,tex2D(_Grain,face*.833).b)*(1.-tide);
        d=lerp(d*half3(.412,.612,.598),d,tide)+half3(.044,.14,.022)*alga;
    }else if(kind<21.5){
        half3 shard=squareSample(p.xz*.784,float2(0,0));
        half body=tex2D(_Grain,p.xz*.423).g;
        d=(.665+.38*body)*shard+half3(.017,.013,.007);
    }else if(kind<22.5){
        d=squareSample(face*.633,float2(.5,0))*.98+.02;
        d*=.66+.34*smoothstep(-1.08,-.43,p.y);
    }else if(kind<23.5){
        // Overlapping roof tiles all face downhill. Match the UV pitch to
        // the eave tiles instead of mirroring the direction of drainage.
        half3 roof=inPaint(tex2Dgrad(_MainTex,float2(.505,.519)+frac(uv)*float2(.49,.451),ddx(uv)*.46,ddy(uv)*.46).rgb);
        d=roof*1.16+.046;
    }else{
        half3 w=pow(abs(n),4.);
        w/=max(.001,dot(w,half3(1,1,1)));
        float3 xyz=p*(uv.x< -1.5?1.27:.51);
        half3 rock=squareSample(xyz.zy,float2(0,.5))*w.x+squareSample(xyz.xz,float2(0,.5))*w.y+squareSample(xyz.xy,float2(0,.5))*w.z;
        half3 moss=squareSample(p.xz*.37+p.y*.146,float2(.5,.5));
        half2 weathering=tex2D(_Grain,p.xz*.256+p.y*.041).gb;
        half mix=smoothstep(.48,.73,weathering.y+.184*n.y-.133);
        d=lerp(rock*1.05,moss*1.32,mix*.72*smoothstep(-.65,1.53,p.y));
        if(uv.x< -1.5){
            // Rounded submerged pebbles share the skerry material but keep
            // their mineral colours and fine banding through half a metre of surf.
            half fine=tex2D(_Grain,p.xz*4.7+p.y*1.84).g;
            half patina=tex2D(_Grain,p.zy*1.639+fine*.093).b;
            half band=sin(dot(p,float3(21.,39.,63.))+patina*5.+.69*fine);
            half vein=smoothstep(.89,.998,band)*(1.-smoothstep(.33,1.39,fwidth(band)));
            if(uv.x> -2.5){
                d=(.659+.37*rock+.24*fine)*half3(.997,.991,.97);
                d+=half3(.155,.117,.065)*vein;
                d*=.70+.3*smoothstep(-.03,.27,uv.y);
            }else{
                half algae=smoothstep(.44,.87,.41*patina+.59*fine+.25*n.y);
                d=lerp(rock*1.04,moss*1.27,algae*.57);
                d=d*(.88+.198*patina+.18*fine)+vein*.069;
                d*=lerp(half3(.59,.79,.81),half3(1.,1.,.95),smoothstep(-1.272,-.794,p.y+.121*rock.r));
            }
        }else{
            half strata=weathering.x;
            half dry=smoothstep(-1.16,-.36,p.y+.21*(rock.r-.5)+.18*(strata-.5));
            d*=lerp(half3(.34,.53,.58),half3(.86,.9,.92),dry);
            d*=.72+.24*saturate(n.y+.27)+.23*strata;
        }
    }
    return d*color;
}
#endif

