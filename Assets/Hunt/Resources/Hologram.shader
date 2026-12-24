Shader "Nightfall/Hologram"
{
 // Placement projection: teal when the site is valid, vermilion when blocked.
 Properties { [HDR] _Tint ("Tint",Color)=(.1,1.5,1,1) _Fill ("Fill",Range(0,1))=.3 }
 SubShader {
 Tags { "Queue"="Transparent+5" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
 Pass {
 Tags { "LightMode"="UniversalForward" }
 Blend SrcAlpha OneMinusSrcAlpha
 ZWrite On
 Cull Back
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float4 _Tint; float _Fill;
 CBUFFER_END
 struct In { float3 pos:POSITION; float3 normal:NORMAL; };
 struct Out { float4 p:SV_POSITION; float3 world:TEXCOORD0; float3 normal:TEXCOORD1; };
 Out vert(In v){
  Out o;o.world=TransformObjectToWorld(v.pos);o.p=TransformWorldToHClip(o.world);
  o.normal=TransformObjectToWorldNormal(v.normal);return o;
 }
 half4 frag(Out i):SV_Target{
  float3 n=normalize(i.normal),eye=GetWorldSpaceNormalizeViewDir(i.world);
  float fres=pow(1-saturate(dot(n,eye)),1.7);
  float lit=.42+.58*saturate(dot(n,normalize(float3(.45,.75,-.5))));
  float scan=.8+.2*step(.5,frac(i.world.y*11-_Time.y*.9));
  float sweep=smoothstep(.9,1,sin(i.world.y*2.4-_Time.y*3)*.5+.5);
  float3 c=_Tint.rgb*(lit*.6*scan+fres*1.25+sweep*.55);
  return half4(c,saturate(_Fill+lit*.24+fres*.6+sweep*.2));
 }
 ENDHLSL
 }
 }
}
