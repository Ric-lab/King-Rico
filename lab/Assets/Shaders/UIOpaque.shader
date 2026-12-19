// Unity UI image of a rendered texture shown as opaque: the color comes from the texture, the alpha
// from the image only (the dice table: its render texture holds the 3D scene's alpha, not coverage).
Shader "Rico/UIOpaque" {
Properties {
 [PerRendererData] _MainTex("Texture",2D)="white"{}
 _StencilComp("Stencil Comparison",Float)=8 _Stencil("Stencil ID",Float)=0 _StencilOp("Stencil Operation",Float)=0
 _StencilWriteMask("Stencil Write Mask",Float)=255 _StencilReadMask("Stencil Read Mask",Float)=255
 _ColorMask("Color Mask",Float)=15
}
SubShader {
 Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane"}
 Stencil {Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask]}
 Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode] Blend SrcAlpha OneMinusSrcAlpha ColorMask [_ColorMask]
 Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 2.0
#include "UnityCG.cginc"
sampler2D _MainTex;float4 _MainTex_ST;
struct appdata_t{float4 vertex:POSITION;float2 texcoord:TEXCOORD0;fixed4 color:COLOR;};
struct v2f{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;fixed4 color:COLOR;};
v2f vert(appdata_t v){v2f o;o.pos=UnityObjectToClipPos(v.vertex);o.uv=TRANSFORM_TEX(v.texcoord,_MainTex);o.color=v.color;return o;}
fixed4 frag(v2f i):SV_Target{return fixed4(tex2D(_MainTex,i.uv).rgb*i.color.rgb,i.color.a);}
ENDCG
 }
}
}
