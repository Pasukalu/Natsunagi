#ifndef SUZUMI_INCLUDED
#define SUZUMI_INCLUDED
// All motifs live on the surface that carries them. Filter widths are in
// projected pixels, including when a shop is seen at a grazing angle.
float clothStroke(float sd, float h){
    float aa=max(.00009, fwidth(sd)*.63);
    return 1.-smoothstep(h-aa,h+aa,abs(sd));
}
half3 shopTextile(half3 base, float2 uv, half kind){
    float x=uv.x, v=uv.y;
    float edge=min(x,1.-x);
    float fold=1.-smoothstep(.012,.023,edge);
    half dye=0.;
    float weave=tex2D(_Grain,uv*float2(2.,4.5)).a;
    base*=.9+.16*weave-.107*fold;
    if(kind==51){
        float2 p=float2((x-.5)*.498,v*1.325);
        float d=abs(p.x)+abs(frac((p.y-.286)/.327+.5)-.5)*.327;
        float centre=abs(p.x)+abs(p.y-.613);
        float band=smoothstep(.116,.155,p.y)*(1.-smoothstep(1.068,1.095,p.y));
        float sign=clothStroke(d-.112,.007)+.57*clothStroke(d-.094,.0016);
        sign+=.74*clothStroke(centre-.024,.0034);
        float hem=1.325-p.y;
        float stripe=clothStroke(hem-.024,.0038)+clothStroke(hem-.036,.0019)+clothStroke(hem-.111,.0028);
        float wave=hem-.067-.013*cos(18.84956*x);
        stripe+=.91*clothStroke(wave,.003)+.64*clothStroke(wave-.014,.0017);
        dye=.94*saturate(max(band*sign,stripe));
    }else{
        float h=(1.-v)*.323;
        dye=.97*saturate(clothStroke(h-.018,.0021)+clothStroke(h-.031,.003));
        float2 p=float2((x-.5)*.531,h-.153);
        float ang=atan2(p.y,p.x+.00001);
        float d=length(p);
        float blossom=clothStroke(d-.037+.008*cos(5.*ang),.0028);
        blossom+=.74*clothStroke(d-.009,.002);
        dye=max(dye,.94*saturate(blossom+clothStroke(d-.06,.0026)));
    }
    base=lerp(base,half3(.989,.937,.813)*(.909+.155*weave),dye);
    base*=1.-.095*(1.-smoothstep(.026,.069,v))-.07*smoothstep(.976,1.,v);
    return base;
}
half3 smallCraft(half3 base,float2 st,half kind,half3 n,half3 view){
    half rim=pow(1.-saturate(dot(n,view)),2.);
    float2 grainUV=st*float2(4.,1.7);
    half4 noise=tex2D(_Grain,grainUV);
    if(kind==53){
        // Tiny pits, highlight on the rounded shoulder, darker at the calyx.
        half pore=tex2D(_Grain,st*float2(2.,6.)).a;
        base*=.945+.103*pore+.039*noise.g;
        base+=half3(.024,.034,.006)*smoothstep(.1,.9,n.y)+half3(.114,.088,.019)*rim;
    }else if(kind==54){
        half fleck=tex2D(_Grain,st.yx*float2(.19,2.75)).r;
        float stria=cos(6.28318*(st.x*49.+.04*sin(st.y*8.)));
        base*=.842+.27*fleck+.061*noise.b+.02*stria*(1.-smoothstep(.003,.01,fwidth(st.x)));
        base+=half3(.046,.055,.015)*smoothstep(.19,.94,n.y);
    }else if(kind==55){
        float tall=step(1.5,st.y)-step(3.5,st.y);
        float wide=step(3.5,st.y);
        float x=st.x,h=st.y-2.*tall-4.*wide;
        float w=sin(18.85*x+.38*sin(12.566*x));
        float flow=h+.012*sin(37.699*x)+.005*noise.b;
        base*=.936+.068*noise.b+.06*noise.a;
        half navy=step(base.r,.55);
        half3 ink=lerp(half3(.085,.266,.498),half3(.978,.895,.703),navy);
        float slip=clothStroke(flow-.212,.009)+clothStroke(h-.879,.013);
        float bands=clothStroke(h-.156,.016)+clothStroke(h-.929,.006);
        float ratio=1.+1.74*tall;
        float2 p=float2(frac(x*6.+.5)-.5,(h-.523-.065*w)*ratio);
        float theta=atan2(p.y,p.x+.00001);
        float flower=length(p)-.149+.041*cos(theta*5.);
        half petalLine=clothStroke(flower,.016)+clothStroke(length(p)-.046,.018);
        float curl=clothStroke(flow-.281-.034*w,.016);
        float trace=clothStroke(h-.702-.057*sin(37.699*x),.015);
        float arc=length(float2(p.x*1.16,(h-.36)*1.44));
        float sea=clothStroke(arc-.504,.017)+clothStroke(arc-.39,.022)+clothStroke(arc-.267,.014);
        sea*=smoothstep(.33,.37,h)*(1.-smoothstep(.74,.82,h));
        half motif=lerp(petalLine+.81*trace,sea,wide);
        base=lerp(base,ink,saturate(.81*slip+.83*bands+motif+.86*curl));
        base+=.038*smoothstep(.6,.81,noise.g);
    }else if(kind==56){
        base*=.962+.063*noise.a+.042*noise.b;
        base+=.039*rim;
    }else{
        base+=half3(.083,.037,.018)*noise.a+.053*rim;
    }
    return base;
}
#endif
