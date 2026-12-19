// Placas CSS da interface (selo de prêmio, x2) desenhadas em vetor (distância assinada), em pixels
// de projeto, como material de uma Image da UI: o retângulo da Image tem 24 px a mais de cada lado.
// _Mode 0: retângulo arredondado · 1: elipse · 2: halo de prêmio · 3: moeda com engrenagem.
Shader "Rico/UIPlate" {
Properties {
 [PerRendererData] _MainTex("Unused (UI)",2D)="white"{}
 _Size("Size px",Vector)=(100,40,0,0) _Radius("Radius",Float)=20 _Border("Border",Float)=2 _Lip("Lip",Float)=3
 _Top("Top",Color)=(1,1,1,1) _Mid("Mid",Color)=(1,1,1,1) _Bot("Bottom",Color)=(1,1,1,1) _MidStop("Mid stop",Float)=.5
 _Edge("Border color",Color)=(1,.8,.2,1) _LipColor("Lip color",Color)=(.6,.35,.05,1) _Shine("Inner top light",Float)=.8
 _Shade("Drop shadow",Float)=.4 _Mode("Mode",Float)=0 _Radial("Radial",Float)=0
 _Ring("Border as a ring only",Float)=0 _Ellipse("Radial 2: center and radii px",Vector)=(0,0,1,1)
}
SubShader { Tags {"Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True"} ZWrite Off Cull Off Lighting Off ZTest [unity_GUIZTestMode] Blend SrcAlpha OneMinusSrcAlpha
Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
float4 _Size,_Top,_Mid,_Bot,_Edge,_LipColor,_Ellipse;
float _Radius,_Border,_Lip,_MidStop,_Shine,_Shade,_Mode,_Radial,_Ring;
struct appdata_t {float4 vertex:POSITION; float4 color:COLOR; float2 texcoord:TEXCOORD0;};
struct v2f {float4 pos:SV_POSITION; float2 p:TEXCOORD0; float alpha:TEXCOORD1;};
// The quad is 24 px larger than the plate on each side, room for lip and shadow.
v2f vert(appdata_t v){v2f o;o.pos=UnityObjectToClipPos(v.vertex);o.p=(v.texcoord.xy-.5)*(_Size.xy+48)*float2(1,-1);o.alpha=v.color.a;return o;}
float box(float2 p,float2 b,float r){float2 q=abs(p)-b+r;return length(max(q,0))+min(max(q.x,q.y),0)-r;}
float shape(float2 p,float2 half){
 if(_Mode==1||_Mode==3){float k=min(half.x,half.y);return (length(p/half)-1)*k;}
 return box(p,half,min(_Radius,min(half.x,half.y)));
}
float4 over(float4 back,float4 front){float a=front.a+back.a*(1-front.a);return float4((front.rgb*front.a+back.rgb*back.a*(1-front.a))/max(a,1e-4),a);}
float gear(float2 p,float r){
 float a=atan2(p.y,p.x),teeth=smoothstep(-.25,.25,cos(a*8));
 float outer=length(p)-r*(.78+.22*teeth);
 return max(outer,-(length(p)-r*.36));
}
float4 frag(v2f i):SV_Target{
 float2 half=_Size.xy*.5,p=i.p;
 float aa=.75;
 if(_Mode==2){
  float t=length(p/half);
  float a=t<.4?0:t<.64?lerp(0,.133,(t-.4)/.24):t<.84?lerp(.133,.333,(t-.64)/.2):lerp(.333,0,saturate((t-.84)/.16));
  float3 c=t<.64?float3(1,.827,.302):float3(1,.757,.227);
  return float4(c,a*i.alpha);
 }
 float4 col=0;
 float shadow=shape(p-float2(0,_Lip+5),half);
 col=over(col,float4(.04,.02,.09,_Shade*(1-smoothstep(-6,10,shadow))));
 float lip=shape(p-float2(0,_Lip),half);
 col=over(col,float4(_LipColor.rgb,_LipColor.a*(1-smoothstep(-aa,aa,lip))));
 float d=shape(p,half);
 float face=d+_Border;
 // _Ring 1: the border is only the band outside the face (a translucent face shows no gold under it).
 col=over(col,float4(_Edge.rgb,_Edge.a*(1-smoothstep(-aa,aa,d))*(_Ring>0?smoothstep(-aa,aa,face):1)));
 // _Radial 2: CSS radial-gradient(rx ry at cx cy), in px from the plate center (y down).
 float t=_Radial>1?length((p-_Ellipse.xy)/_Ellipse.zw):_Radial>0?length((p-float2(0,-half.y*.4))/(half*float2(1.2,1.8))):(p.y+half.y)/(2*half.y);
 float3 g=t<_MidStop?lerp(_Top.rgb,_Mid.rgb,saturate(t/_MidStop)):lerp(_Mid.rgb,_Bot.rgb,saturate((t-_MidStop)/(1-_MidStop)));
 float ga=t<_MidStop?lerp(_Top.a,_Mid.a,saturate(t/_MidStop)):lerp(_Mid.a,_Bot.a,saturate((t-_MidStop)/(1-_MidStop)));
 float inner=1-smoothstep(-aa,aa,face);
 float light=_Shine*(1-smoothstep(0,2.2,abs(shape(p-float2(0,1.6),half-_Border)+.9)))*step(p.y,-half.y*.2);
 g=lerp(g,float3(1,1,1),light);
 col=over(col,float4(g,ga*inner));
 if(_Mode==3){
  float gd=gear(p,min(half.x,half.y)*.62);
  col=over(col,float4(.42,.18,.02,1-smoothstep(-aa,aa,gd)));
 }
 col.a*=i.alpha;
 return col;
}
ENDCG
} } }
