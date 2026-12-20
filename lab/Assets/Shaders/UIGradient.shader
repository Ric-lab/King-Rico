// Unity UI CSS gradient: four stops (_C0.._C3, premultiplied like the browser interpolates them, at the
// positions in _Stops; before the first and after the last the end colors hold). _Mode 0 is
// linear-gradient top to bottom; 1 is radial-gradient(ellipse) with its default size (farthest-corner,
// the box's half sizes times the square root of two). _Clip 1 cuts it to the box's ellipse
// (border-radius: 50%), antialiased over _Soft screen pixels (a filter: blur on that edge).
// _Box is the box's share of the quad on each side, so a quad larger than its box leaves room for that
// edge (a tiny circle still covers the pixels it touches). The image color tints it and fades it.
Shader "Rico/UIGradient" {
Properties {
 [PerRendererData] _MainTex("Unused (UI)",2D)="white"{}
 _C0("Stop 0",Color)=(1,1,1,1) _C1("Stop 1",Color)=(1,1,1,1) _C2("Stop 2",Color)=(1,1,1,1) _C3("Stop 3",Color)=(1,1,1,1)
 _Stops("Positions",Vector)=(0,.33,.66,1) _Box("Box share of the quad xy",Vector)=(1,1,0,0)
 _Mode("0 linear, 1 radial",Float)=0 _Clip("Ellipse clip",Float)=0 _Soft("Clip edge (px)",Float)=1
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
float4 _C0,_C1,_C2,_C3,_Stops,_Box;float _Mode,_Clip,_Soft;
v2f vert(appdata_t v){v2f o;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.texcoord;o.color=v.color;return o;}
float4 Ramp(float t){
 if(t<=_Stops.x)return _C0;
 if(t<=_Stops.y)return lerp(_C0,_C1,(t-_Stops.x)/max(1e-5,_Stops.y-_Stops.x));
 if(t<=_Stops.z)return lerp(_C1,_C2,(t-_Stops.y)/max(1e-5,_Stops.z-_Stops.y));
 if(t<=_Stops.w)return lerp(_C2,_C3,(t-_Stops.z)/max(1e-5,_Stops.w-_Stops.z));
 return _C3;
}
fixed4 frag(v2f i):SV_Target{
 // Position in the box: -1..1 across, y down like the page.
 float2 p=float2(i.uv.x-.5,.5-i.uv.y)*2/_Box.xy;
 float e=length(p);
 float t=_Mode<.5?p.y*.5+.5:e/1.41421356;
 float4 c=Ramp(t);
 if(_Clip>.5){float w=max(fwidth(e),1e-5)*max(_Soft,.5);c*=saturate((1-e)/(2*w)+.5);}
 return float4(c.rgb*i.color.rgb,c.a)*i.color.a;
}
ENDCG
 }
}
}
