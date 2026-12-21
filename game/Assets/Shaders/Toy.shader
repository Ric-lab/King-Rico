// King Rico toy look: art-directed light instead of physical bounce.
// Lit side takes the warm key; the shadow side keeps its color, tinted cool (never grey or black).
// Vertex color R = baked ambient occlusion, G = height inside the object (both from Blender).
Shader "KR/Toy" {
    Properties {
        _BaseColor ("Base", Color) = (1,1,1,1)
        _ShadeColor ("Shadow tint", Color) = (0.62,0.55,0.86,1)
        _AOColor ("Occlusion tint", Color) = (0.36,0.24,0.58,1)
        _AOStrength ("Occlusion strength", Range(0,1)) = 0.85
        _GradBottom ("Gradient at the base", Color) = (0.82,0.76,0.92,1)
        _GradAmount ("Gradient amount", Range(0,1)) = 0.5
        _Wrap ("Light wrap", Range(0,1)) = 0.3
        _Ambient ("Ambient", Range(0,1)) = 0.22
        _RimColor ("Rim (a = strength)", Color) = (1,0.92,0.82,0.35)
        _RimPower ("Rim power", Range(0.5,8)) = 3
        _Spec ("Specular", Range(0,3)) = 0.25
        _Gloss ("Gloss", Range(2,512)) = 48
        _Reflect ("Reflection", Range(0,2)) = 0
        [HideInInspector] _SrcBlend ("Source blend", Float) = 1
        [HideInInspector] _DstBlend ("Destination blend", Float) = 0
        [HideInInspector] _WriteDepth ("Depth write", Float) = 1
        _GlassOpacity ("Glass opacity", Range(0,1)) = 1
        _SilverFilm ("Silver iridescence", Range(0,1)) = 0
        _EmissionColor ("Emission", Color) = (0,0,0,1)
        _UseVC ("Use vertex color", Float) = 1
    }
    SubShader {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor, _ShadeColor, _AOColor, _GradBottom, _RimColor, _EmissionColor;
            half _AOStrength, _GradAmount, _Wrap, _Ambient, _RimPower, _Spec, _Gloss, _Reflect, _UseVC, _SilverFilm, _GlassOpacity;
        CBUFFER_END
        struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; half4 color : COLOR; };
        ENDHLSL

        Pass {
            Name "ForwardLit"
            Blend [_SrcBlend] [_DstBlend]
            ZWrite [_WriteDepth]
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Varyings { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; float3 normalWS : TEXCOORD1; half4 color : COLOR; };

            Varyings vert (Attributes i) {
                Varyings o;
                VertexPositionInputs p = GetVertexPositionInputs(i.positionOS.xyz);
                o.positionCS = p.positionCS; o.positionWS = p.positionWS;
                o.normalWS = TransformObjectToWorldNormal(i.normalOS);
                o.color = i.color;
                return o;
            }

            half4 frag (Varyings i) : SV_Target {
                float3 n = normalize(i.normalWS);
                float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS);
                Light L = GetMainLight(TransformWorldToShadowCoord(i.positionWS));
                half ao = _UseVC > 0.5 ? i.color.r : 1;
                half g = _UseVC > 0.5 ? i.color.g : 1;

                half3 base = _BaseColor.rgb * lerp(1, lerp(_GradBottom.rgb, 1, g), _GradAmount);
                half ndl = dot(n, L.direction);
                half lit = smoothstep(0, 1, saturate((ndl + _Wrap) / (1 + _Wrap)));
                lit *= lerp(0.15, 1, L.shadowAttenuation);
                half3 col = lerp(base * _ShadeColor.rgb, base * L.color, lit);
                col += base * SampleSH(n) * _Ambient;
                col *= lerp(1, lerp(_AOColor.rgb, 1, ao), _AOStrength);

                float3 h = normalize(L.direction + v);
                col += _Spec * pow(saturate(dot(n, h)), _Gloss) * L.color * L.shadowAttenuation;
                if (_Reflect > 0) col += _Reflect * base * GlossyEnvironmentReflection(reflect(-v, n), 0.3, 1);
                half fr = pow(1 - saturate(dot(n, v)), _RimPower);
                col += _RimColor.rgb * fr * _RimColor.a * lerp(0.4, 1, ao);
                // View-dependent film on silver inclusions only. No animation clock or extra texture.
                if (_SilverFilm > 0) {
                    half angle = 1 - saturate(dot(n, v));
                    half shift = smoothstep(.18,.51,angle);
                    half3 film = lerp(half3(.41,1.06,1.23), half3(.85,.51,1.24), shift);
                    film = lerp(film, half3(1.30,.62,.94), smoothstep(.51,.90,angle));
                    half sheen = .58 + .38 * shift + .2 * smoothstep(.1,.69,reflect(-v,n).y);
                    col *= sheen * lerp(half3(1,1,1), film, _SilverFilm * smoothstep(0,.135,angle));
                }
                col += _EmissionColor.rgb;
                return half4(col, lerp(_GlassOpacity, 1, fr));
            }
            ENDHLSL
        }

        Pass {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0 Cull Back
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            float4 vert (Attributes i) : SV_POSITION {
                float3 p = TransformObjectToWorld(i.positionOS.xyz);
                float3 n = TransformObjectToWorldNormal(i.normalOS);
                float4 c = TransformWorldToHClip(ApplyShadowBias(p, n, _LightDirection));
                #if UNITY_REVERSED_Z
                    c.z = min(c.z, UNITY_NEAR_CLIP_VALUE);
                #else
                    c.z = max(c.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                return c;
            }
            half4 frag () : SV_Target { return 0; }
            ENDHLSL
        }

        Pass {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 vert (Attributes i) : SV_POSITION { return TransformObjectToHClip(i.positionOS.xyz); }
            half frag () : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
