// Unity UI ring for the prize spray (circus-aaa-fx.js arc strokes): the image rect is the outer
// circle and _Stroke the line width over the radius. Color and fade come from the image color.
Shader "Rico/UIRing" {
Properties { [PerRendererData] _MainTex("Unused (UI)",2D)="white"{} _Stroke("Stroke / radius",Range(0,1))=.1 }
SubShader {
 Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent"}
 Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode] Blend SrcAlpha OneMinusSrcAlpha
 Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
struct appdata_t {float4 vertex:POSITION; float4 color:COLOR; float2 texcoord:TEXCOORD0;};
struct v2f {float4 vertex:SV_POSITION; fixed4 color:COLOR; float2 uv:TEXCOORD0;};
float _Stroke;
v2f vert(appdata_t v){v2f o;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.texcoord;o.color=v.color;return o;}
fixed4 frag(v2f i):SV_Target{
 // In 128 px of the old ring texture: outer edge at 64, inner edge at 64 - stroke, 1 px soft.
 float d=length(i.uv*128-64),q=_Stroke*64;
 float a=saturate(64-d)*saturate(d-(64-q)+1);
 return fixed4(i.color.rgb,i.color.a*a);
}
ENDCG
 }
}
}
