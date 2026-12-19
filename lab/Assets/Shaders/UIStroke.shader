// Unity UI stroke of an SVG path drawn up to a length (RicoStroke): core line of half width _Half
// with round caps, over a CSS drop-shadow glow (gaussian sigma = blur / 2). Mesh UV0 holds the
// arc length and the signed distance across the path, _Len the drawn length and _Total the
// length of the closed path, all in SVG units.
Shader "Rico/UIStroke" {
Properties {
 [PerRendererData] _MainTex("Unused (UI)",2D)="white"{}
 _Core("Line",Color)=(1,.973,.659,1) _Glow("Glow",Color)=(1,.878,.427,1) _Half("Half width",Float)=1.75 _Sigma("Glow sigma",Float)=1.5 _Len("Drawn length",Float)=0 _Total("Closed path length",Float)=1000000
}
SubShader {
 Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent"}
 Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode] Blend SrcAlpha OneMinusSrcAlpha
 Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
#include "UnityUI.cginc"
#pragma multi_compile_local _ UNITY_UI_CLIP_RECT
struct appdata_t {float4 vertex:POSITION; float4 color:COLOR; float2 texcoord:TEXCOORD0;};
struct v2f {float4 vertex:SV_POSITION; fixed4 color:COLOR; float2 uv:TEXCOORD0; float4 world:TEXCOORD1;};
fixed4 _Core,_Glow; float _Half,_Sigma,_Len,_Total; float4 _ClipRect;
v2f vert(appdata_t v){v2f o;o.world=v.vertex;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.texcoord;o.color=v.color;return o;}
float erf1(float x){float s=sign(x);x=abs(x);float t=1/(1+.3275911*x);
 float y=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*exp(-x*x);return s*y;}
fixed4 frag(v2f i):SV_Target{
 if(_Len<=0)discard;
 float dx=max(0,max(-i.uv.x,i.uv.x-_Len));
 // The whole closed path has no caps: its two ends join.
 if(_Len>=_Total){if(i.uv.x<0||i.uv.x>_Total)discard;dx=0;}
 float d=sqrt(dx*dx+i.uv.y*i.uv.y);
 float aa=max(fwidth(d),1e-4);
 float core=saturate((_Half-d)/aa+.5);
 float k=.70710678/_Sigma;
 float g=_Glow.a*saturate(.5*(erf1((d+_Half)*k)-erf1((d-_Half)*k)));
 float a=core*_Core.a+g*(1-core*_Core.a);
 float3 rgb=(_Core.rgb*core*_Core.a+_Glow.rgb*g*(1-core*_Core.a))/max(a,1e-4);
 float alpha=a*i.color.a;
 #ifdef UNITY_UI_CLIP_RECT
 alpha*=UnityGet2DClipping(i.world.xy,_ClipRect);
 #endif
 return fixed4(rgb*i.color.rgb,alpha);
}
ENDCG
 }
}
}
