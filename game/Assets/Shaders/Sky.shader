// The park sky: an unlit gradient on the cyclorama behind the stages, light at the horizon and deeper blue up high.
Shader "KR/Sky" {
    Properties {
        _Bottom ("Horizon", Color) = (0.78,0.92,1,1)
        _Top ("Zenith", Color) = (0.25,0.6,1,1)
        _Y0 ("Horizon height", Float) = 1
        _Y1 ("Zenith height", Float) = 16
    }
    SubShader {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Cull Off
        Pass {
            Name "Sky"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Bottom, _Top; float _Y0, _Y1;
            CBUFFER_END
            struct A { float4 positionOS : POSITION; };
            struct V { float4 positionCS : SV_POSITION; float y : TEXCOORD0; };
            V vert (A i) { V o; float3 w = TransformObjectToWorld(i.positionOS.xyz); o.positionCS = TransformWorldToHClip(w); o.y = w.y; return o; }
            half4 frag (V i) : SV_Target {
                float t = saturate((i.y - _Y0) / (_Y1 - _Y0));
                return half4(lerp(_Bottom.rgb, _Top.rgb, smoothstep(0, 1, t)), 1);
            }
            ENDHLSL
        }
    }
}
