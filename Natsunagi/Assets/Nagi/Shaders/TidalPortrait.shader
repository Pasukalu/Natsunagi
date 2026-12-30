Shader "Natsunagi/Water Portrait" {
    Properties {
        [HideInInspector] _ReflectionTex0("Left eye", 2D) = "black" {}
        [HideInInspector] _ReflectionTex1("Right eye", 2D) = "black" {}
        _Grain("Ripples",2D)="gray"{}
        [HideInInspector] _SurfaceDepth("Depth test", Float) = 8
        _RainAmount("Rain",Float)=1
        _Twilight("Twilight",Float)=0
        _Sunset("Evening",Float)=0
        [HideInInspector] _Gate("Coverage",Float)=64
        [HideInInspector] _Mode("Sea, paving, pond",Float)=0
    }
    SubShader {
        Tags { "Queue"="Geometry+458" "RenderType"="Transparent" "DisableBatching"="True" }
        Cull Back ZWrite Off
        Stencil { Ref [_Gate] ReadMask [_Gate] WriteMask 0 Comp Equal Pass Keep }
        Blend SrcAlpha OneMinusSrcAlpha
        Pass {
            Name "PORTRAIT"
            ZTest [_SurfaceDepth]
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma target 3.0
            #define NAGI_TIDE_PORTRAIT 1
            #include "AvatarReflection.cginc"
            ENDCG
        }
    }
    Fallback Off
}
