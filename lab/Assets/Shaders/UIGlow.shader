// Unity UI elliptical radial gradient (CSS radial-gradient, interpolated premultiplied like the
// browser): three premultiplied colors _C0 at the center, _C1 at _Stops.x and _C2 from _Stops.y on,
// over the ellipse _Shape (center and radii in the rect, from its top-left). _Light applies the CSS
// filters brightness(x) then saturate(y). The image alpha fades it (CanvasGroup included).
Shader "Rico/UIGlow" {
Properties {
 [PerRendererData] _MainTex("Unused (UI)",2D)="white"{}
 _C0("Center",Color)=(1,1,1,1) _C1("Middle",Color)=(1,1,1,1) _C2("Edge",Color)=(0,0,0,0)
 _Stops("Middle, edge",Vector)=(.5,1,0,0) _Shape("Center xy, radii zw",Vector)=(.5,.5,.5,.5) _Light("Brightness, saturate",Vector)=(1,1,0,0)
}
SubShader {
 Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent"}
 Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode] Blend One OneMinusSrcAlpha
 Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
struct appdata_t {float4 vertex:POSITION; float4 color:COLOR; float2 texcoord:TEXCOORD0;};
struct v2f {float4 vertex:SV_POSITION; fixed4 color:COLOR; float2 uv:TEXCOORD0;};
float4 _C0,_C1,_C2,_Stops,_Shape,_Light;
v2f vert(appdata_t v){v2f o;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.texcoord;o.color=v.color;return o;}
fixed4 frag(v2f i):SV_Target{
 float r=length((float2(i.uv.x,1-i.uv.y)-_Shape.xy)/_Shape.zw);
 float4 c=r<_Stops.x?lerp(_C0,_C1,r/_Stops.x):lerp(_C1,_C2,saturate((r-_Stops.x)/max(1e-4,_Stops.y-_Stops.x)));
 float3 u=saturate((c.a>1e-4?c.rgb/c.a:0)*_Light.x);
 float s=_Light.y;
 u=saturate(float3(dot(u,float3(.213+.787*s,.715-.715*s,.072-.072*s)),
                   dot(u,float3(.213-.213*s,.715+.285*s,.072-.072*s)),
                   dot(u,float3(.213-.213*s,.715-.715*s,.072+.928*s))));
 return fixed4(u*c.a,c.a)*i.color.a;
}
ENDCG
 }
}
}
