// CSS backdrop-filter: blur() under a tinted layer, as the material of a Unity UI image that covers
// the view (tony.js veil, the park modal shade). Built-in pipeline, canvas in Screen Space - Camera:
// the first pass blurs the grabbed screen across, the second blurs that down and lays the tint over
// it, then mixes with the untouched screen by the image alpha (the CSS opacity of the whole layer).
// _Blur is the CSS standard deviation in screen pixels (design px times the canvas scale).
Shader "Rico/UIBlur" {
Properties {
 [PerRendererData] _MainTex("Unused (UI)",2D)="white"{}
 _Tint("Tint (color and alpha over the blur)",Color)=(0,0,0,.5)
 _Blur("Blur sigma (screen px)",Float)=8
}
SubShader {
 Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane"}
 Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode]
 GrabPass {"_RicoBack"}
 Pass {
  Blend Off
CGPROGRAM
#pragma vertex vert
#pragma fragment across
#include "UnityCG.cginc"
#include "RicoBlur.cginc"
fixed4 across(v2f i):SV_Target{return Gauss(_RicoBack,i.grab.xy/i.grab.w,float2(_RicoBack_TexelSize.x,0));}
ENDCG
 }
 GrabPass {}
 Pass {
  Blend Off
CGPROGRAM
#pragma vertex vert
#pragma fragment down
#include "UnityCG.cginc"
#include "RicoBlur.cginc"
sampler2D _GrabTexture;float4 _GrabTexture_TexelSize;
fixed4 down(v2f i):SV_Target{
 float2 uv=i.grab.xy/i.grab.w;
 float3 blurred=Gauss(_GrabTexture,uv,float2(0,_GrabTexture_TexelSize.y)).rgb;
 float3 layer=lerp(blurred,_Tint.rgb,_Tint.a);
 return fixed4(lerp(tex2D(_RicoBack,uv).rgb,layer,i.alpha),1);
}
ENDCG
 }
}
}
