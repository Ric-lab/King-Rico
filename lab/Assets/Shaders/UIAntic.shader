// Unity UI layer of the third reel anticipation (.park-antic-fx in ui/park/spin-v7.css): a vertical
// gradient from _Edge to _Mid between 30% and 70% and back, under an inset box shadow of color
// _Glow. _Shadow holds the CSS box (x, y), the blur and the spread, all in CSS px; the gaussian of a
// CSS blur has sigma = blur / 2. The image color multiplies the result.
Shader "Rico/UIAntic" {
Properties {
 [PerRendererData] _MainTex("Unused (UI)",2D)="white"{}
 _Edge("Edge",Color)=(1,.925,.518,.4) _Mid("Middle",Color)=(1,.682,.149,.078) _Glow("Inset shadow",Color)=(1,.8,.251,.6)
 _Shadow("Box w, h, blur, spread",Vector)=(126,384,23,4)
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
fixed4 _Edge,_Mid,_Glow; float4 _Shadow,_ClipRect;
v2f vert(appdata_t v){v2f o;o.world=v.vertex;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.texcoord;o.color=v.color;return o;}
// Abramowitz-Stegun 7.1.26, |error| < 1.5e-7.
float erf1(float x){float s=sign(x);x=abs(x);float t=1/(1+.3275911*x);
 float y=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*exp(-x*x);return s*y;}
float phi(float z){return .5*(1+erf1(z*.70710678));}
fixed4 frag(v2f i):SV_Target{
 float2 box=_Shadow.xy;float sig=max(_Shadow.z*.5,1e-3),sp=_Shadow.w;
 float2 p=float2(i.uv.x,1-i.uv.y)*box;
 // Premultiplied gradient (CSS interpolates premultiplied colors).
 float f=p.y/box.y;float k=f<.3?1-f/.3:f<.7?0:(f-.7)/.3;
 float4 e=float4(_Edge.rgb*_Edge.a,_Edge.a),m=float4(_Mid.rgb*_Mid.a,_Mid.a);
 float4 bg=lerp(m,e,k);
 // The shadow is everything outside the box shrunk by the spread, blurred: 1 - blurred hole.
 float hx=phi((p.x-sp)/sig)-phi((p.x-(box.x-sp))/sig),hy=phi((p.y-sp)/sig)-phi((p.y-(box.y-sp))/sig);
 float a=_Glow.a*saturate(1-hx*hy);
 float4 c=float4(_Glow.rgb*a,a)+bg*(1-a);
 float alpha=c.a*i.color.a;
 #ifdef UNITY_UI_CLIP_RECT
 alpha*=UnityGet2DClipping(i.world.xy,_ClipRect);
 #endif
 return fixed4(c.rgb/max(c.a,1e-4)*i.color.rgb,alpha);
}
ENDCG
 }
}
}
