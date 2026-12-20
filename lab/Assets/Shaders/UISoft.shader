// Unity UI image of an original texture with the page's CSS on it: filter: blur(sigma) (a Gaussian of the
// whole texture, premultiplied like the browser, so a RawImage showing part of it blurs in its
// neighbours as the page blurs before masking) and a top fade (mask-image: linear-gradient(transparent,
// #000 _Fade)). _Sigma is in texture uv (the blur over the shown width of the image); 0 draws it sharp.
Shader "Rico/UISoft" {
Properties {
 [PerRendererData] _MainTex("Texture",2D)="white"{}
 _Sigma("Blur (uv)",Float)=0 _Fade("Top fade (share of the height)",Float)=0
}
SubShader {
 Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane"}
 Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode] Blend One OneMinusSrcAlpha
 Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
struct appdata_t {float4 vertex:POSITION; float4 color:COLOR; float2 texcoord:TEXCOORD0;};
struct v2f {float4 vertex:SV_POSITION; fixed4 color:COLOR; float2 uv:TEXCOORD0;};
sampler2D _MainTex;float _Sigma,_Fade;
v2f vert(appdata_t v){v2f o;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.texcoord;o.color=v.color;return o;}
float4 Premul(float4 c){return float4(c.rgb*c.a,c.a);}
fixed4 frag(v2f i):SV_Target{
 float4 c;
 if(_Sigma<=0)c=Premul(tex2D(_MainTex,i.uv));
 else{
  // 9 x 9 taps .75 sigma apart reach three standard deviations; bilinear filtering fills between them.
  float step=_Sigma*.75;c=0;float total=0;
  for(int y=-4;y<=4;y++)for(int x=-4;x<=4;x++){
   float2 d=float2(x,y)*step;float w=exp(-dot(d,d)/(2*_Sigma*_Sigma));
   c+=Premul(tex2D(_MainTex,i.uv+d))*w;total+=w;
  }
  c/=total;
 }
 if(_Fade>0)c*=saturate((1-i.uv.y)/_Fade);
 return float4(c.rgb*i.color.rgb,c.a)*i.color.a;
}
ENDCG
 }
}
}
