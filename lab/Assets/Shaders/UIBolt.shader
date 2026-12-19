// Unity UI Good Luck bolt (ui/park/goodluck-energy.js boltLayers + strike): the sprite's grey level l
// makes a halo in the image color, pow(l, .65) x 1.12, and a white core above l = .78; the two add
// (canvas 'lighter', .95 and .92 of the envelope in the image alpha) and the result is screened over
// the page (mix-blend-mode: screen), so the sprite's black background leaves the page untouched.
Shader "Rico/UIBolt" {
Properties { [PerRendererData] _MainTex("Bolt (grey)",2D)="black"{} }
SubShader {
 Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent"}
 Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode] Blend OneMinusDstColor One
 Pass {
CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
struct appdata_t {float4 vertex:POSITION; float4 color:COLOR; float2 texcoord:TEXCOORD0;};
struct v2f {float4 vertex:SV_POSITION; fixed4 color:COLOR; float2 uv:TEXCOORD0;};
sampler2D _MainTex;
v2f vert(appdata_t v){v2f o;o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.texcoord;o.color=v.color;return o;}
fixed4 frag(v2f i):SV_Target{
 float l=tex2D(_MainTex,i.uv).r;
 float3 outer=l<=.01?0:min(1,i.color.rgb*pow(l,.65)*1.12);
 float core=l<=.78?0:pow((l-.78)/.22,.9);
 return fixed4(min(1,(outer*.95+core*.92)*i.color.a),1);
}
ENDCG
 }
}
}
