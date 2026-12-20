// Additive glow for coin trails, sparkles and soft light spots. The shape is drawn from the quad's UVs.
// _Shape: 0 soft dot, 1 streak (bright at u = 1, fading to u = 0), 2 four-point sparkle,
// 3 ribbon (soft across v only, for trails whose vertex colors fade them along their length).
Shader "KR/Glow" {
    Properties {
        _Color ("Color (HDR)", Color) = (1,0.8,0.3,1)
        _Shape ("Shape", Float) = 0
        _Softness ("Softness", Range(0.5,8)) = 2
    }
    SubShader {
        Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" }
        Blend One One
        ZWrite Off
        Cull Off
        Pass {
            Name "Glow"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Color; half _Shape, _Softness;
            CBUFFER_END
            struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; };
            struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; };
            V vert (A i) { V o; o.positionCS = TransformObjectToHClip(i.positionOS.xyz); o.uv = i.uv; o.color = i.color; return o; }
            half4 frag (V i) : SV_Target {
                float2 p = i.uv * 2 - 1;
                half a;
                if (_Shape < 0.5) a = pow(saturate(1 - length(p)), _Softness);
                else if (_Shape < 1.5) a = pow(saturate(i.uv.x), _Softness) * pow(saturate(1 - abs(p.y)), 1.5);
                else if (_Shape > 2.5) a = pow(saturate(1 - abs(p.y)), _Softness);
                else {
                    float2 q = abs(p);
                    a = saturate(1 - length(p)) * 0.6 + pow(saturate(1 - q.x * 7) * saturate(1 - q.y), 2) + pow(saturate(1 - q.y * 7) * saturate(1 - q.x), 2);
                    a = pow(saturate(a), _Softness * 0.5);
                }
                return half4(_Color.rgb * i.color.rgb * a * i.color.a, 0);
            }
            ENDHLSL
        }
    }
}
