Shader "Nightfall/Cloak"
{
 // Refractive skin for the local player's own cloaked units.
 Properties {
  [HDR] _Rim ("Rim",Color)=(.35,1.5,1.9,1)
  _Bend ("Refraction",Float)=.03
  _Appear ("Appear",Range(0,1))=1
 }
 SubShader {
 Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
 Pass {
 Tags { "LightMode"="UniversalForward" }
 ZWrite On
 Cull Back
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float4 _Rim; float _Bend,_Appear;
 CBUFFER_END
 struct In { float3 pos:POSITION; float3 normal:NORMAL; };
 struct Out { float4 p:SV_POSITION; float3 world:TEXCOORD0; float3 normal:TEXCOORD1; };
 Out vert(In v){
  Out o;o.world=TransformObjectToWorld(v.pos);o.p=TransformWorldToHClip(o.world);
  o.normal=TransformObjectToWorldNormal(v.normal);return o;
 }
 half4 frag(Out i):SV_Target{
  float3 n=normalize(i.normal),eye=GetWorldSpaceNormalizeViewDir(i.world);
  float3 vn=TransformWorldToViewDir(n);
  float ripple=sin(i.world.y*21-_Time.y*5.3)*.5+sin(dot(i.world.xz,float2(13,9))+_Time.y*3.7)*.5;
  float2 uv=GetNormalizedScreenSpaceUV(i.p)+vn.xy*_Bend*_Appear*(1+.35*ripple);
  float3 back=SampleSceneColor(uv);
  float fres=pow(1-saturate(dot(n,eye)),2.6);
  float band=smoothstep(.93,1,sin(i.world.y*2.6-_Time.y*2.1)*.5+.5);
  float flash=saturate(1-_Appear);
  float3 c=back*(.9+.06*ripple)+_Rim.rgb*(fres*(.62+.2*ripple)+band*.16+flash*1.8);
  return half4(c,1);
 }
 ENDHLSL
 }
 }
}
