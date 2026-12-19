// Shared parts of Rico/UIBlur: the grabbed screen and a 15-tap Gaussian along one axis that reaches
// three standard deviations, with weights summing to one.
#ifndef RICO_BLUR_INCLUDED
#define RICO_BLUR_INCLUDED
sampler2D _RicoBack;float4 _RicoBack_TexelSize;
float4 _Tint;float _Blur;
struct appdata_t {float4 vertex:POSITION; float4 color:COLOR; float2 texcoord:TEXCOORD0;};
struct v2f {float4 pos:SV_POSITION; float4 grab:TEXCOORD0; float alpha:TEXCOORD1;};
v2f vert(appdata_t v){v2f o;o.pos=UnityObjectToClipPos(v.vertex);o.grab=ComputeGrabScreenPos(o.pos);o.alpha=v.color.a;return o;}
float4 Gauss(sampler2D tex,float2 uv,float2 texel){
 float sigma=max(_Blur,.001),step=sigma*3/7;
 float4 sum=0;float total=0;
 for(int k=-7;k<=7;k++){
  float x=k*step,w=exp(-x*x/(2*sigma*sigma));
  sum+=tex2D(tex,uv+texel*x)*w;total+=w;
 }
 return sum/total;
}
#endif
