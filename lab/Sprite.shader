// Sprites of the King Rico interface with an optional clip rectangle in world space,
// used for the reel window, the sky canvas, the clipped key sides and the circular
// reveal of the lit SPIN layers (CSS clip-path inset and circle).
Shader "Rico/Sprite" {
Properties { _MainTex("Texture",2D)="white"{} _Clip("Clip x0 y0 x1 y1",Vector)=(-100000,-100000,100000,100000) _Circle("Circle x y r",Vector)=(0,0,1000000,0) }
SubShader { Tags {"Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True"} ZWrite Off Cull Off Blend SrcAlpha OneMinusSrcAlpha
Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
sampler2D _MainTex; float4 _Clip,_Circle;
struct appdata {float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR;};
struct v2f {float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; float2 world:TEXCOORD1;};
v2f vert(appdata v){v2f o;o.pos=UnityObjectToClipPos(v.vertex);o.uv=v.uv;o.color=v.color;o.world=mul(unity_ObjectToWorld,v.vertex).xy;return o;}
fixed4 frag(v2f i):SV_Target{
 fixed4 c=tex2D(_MainTex,i.uv)*i.color;
 float2 w=i.world;
 c.a*=step(_Clip.x,w.x)*step(w.x,_Clip.z)*step(_Clip.y,w.y)*step(w.y,_Clip.w)*step(distance(w,_Circle.xy),_Circle.z);
 return c;
}
ENDCG
} } }
