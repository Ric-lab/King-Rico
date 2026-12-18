Shader "Rico/Enamel" {
Properties { _Tint("Tint",Color)=(1,1,1,1) _Metal("Metal",Float)=0 _Pulse("Pulse",Float)=0 }
SubShader { Tags {"Queue"="Geometry"} Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
struct v2f {float4 pos:SV_POSITION; float3 n:TEXCOORD0; float y:TEXCOORD1;};
float4 _Tint;
float _Metal,_Pulse;
v2f vert(appdata_base v){
 v2f o;o.pos=UnityObjectToClipPos(v.vertex);o.n=UnityObjectToWorldNormal(v.normal);o.y=v.vertex.y;return o;
}
float4 frag(v2f i):SV_Target{
 float3 n=normalize(i.n);
 float3 r=reflect(float3(0,0,1),n);
 float face=saturate(-n.z*.72+n.y*.72);
 float key=saturate(dot(n,normalize(float3(-.32,.78,-.62))));
 float3 col=_Tint.rgb*(.43+.38*face+.19*key+.003*i.y);
 col+=float3(.095,.082,.135)*smoothstep(-12.,55.,i.y);
 float stripe=pow(saturate(1.-abs(r.y-.31)),22.);
 float shine=pow(saturate(dot(r,normalize(float3(-.48,.78,-.4)))),32.);
 float3 metal=_Tint.rgb*(.57+.43*key+.18*sin(8.*r.y)) + float3(.64,.53,.34)*stripe;
 col=lerp(col,metal,_Metal)+shine*.45+stripe*.14+_Pulse*float3(.5,.5,.22);
 return float4(col,1);
}
ENDCG
} } }
