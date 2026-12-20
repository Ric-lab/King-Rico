// The blurred text-shadow glow of a TextMeshPro text (RicoGlow): the text's coverage, drawn into a
// render texture, blurred across then down by a Gaussian of _Sigma texels (25 taps reaching three standard
// deviations). The second pass keeps only the blurred coverage, as white with that alpha, so the UI
// image showing it tints it with its color (the CSS shadow color and alpha).
Shader "Hidden/RicoTextGlow" {
Properties {
 _MainTex("Coverage",2D)="black"{}
 _Sigma("Sigma (texels)",Float)=6
}
CGINCLUDE
#include "UnityCG.cginc"
sampler2D _MainTex;float4 _MainTex_TexelSize;float _Sigma;
float Gauss(float2 uv,float2 axis){
 float sigma=max(_Sigma,.001),step=sigma*3/12,sum=0,total=0;
 for(int k=-12;k<=12;k++){
  float x=k*step,w=exp(-x*x/(2*sigma*sigma));
  sum+=tex2D(_MainTex,uv+axis*_MainTex_TexelSize.xy*x).a*w;total+=w;
 }
 return sum/total;
}
ENDCG
SubShader {
 Cull Off ZWrite Off ZTest Always
 Pass {
CGPROGRAM
#pragma vertex vert_img
#pragma fragment across
fixed4 across(v2f_img i):SV_Target{return Gauss(i.uv,float2(1,0));}
ENDCG
 }
 Pass {
CGPROGRAM
#pragma vertex vert_img
#pragma fragment down
fixed4 down(v2f_img i):SV_Target{return fixed4(1,1,1,Gauss(i.uv,float2(0,1)));}
ENDCG
 }
}
}
