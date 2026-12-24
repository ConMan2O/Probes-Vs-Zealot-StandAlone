Shader "Nightfall/Glimmer"
{
 // An enemy under a cloak, as the Zealot sees it: the ground behind it bends, and a thin sheen runs along its edges.
 // _Faint is set per unit: low at rest, higher when it moves or comes near.
 Properties { [HDR] _Rim ("Rim",Color)=(.50,.62,.74,1) _Faint ("Clarity",Range(0,1.2))=.4 }
 SubShader {
 Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
 Pass {
 Tags { "LightMode"="UniversalForward" }
 ZWrite On
 Cull Back
 HLSLPROGRAM
 #pragma target 4.5
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
 float4 _Rim; float _Faint;
 struct In { float3 pos:POSITION; float3 normal:NORMAL; };
 struct Out { float4 p:SV_POSITION; float3 world:TEXCOORD0; float3 normal:TEXCOORD1; };
 Out vert(In v){
  Out o;o.world=TransformObjectToWorld(v.pos);o.p=TransformWorldToHClip(o.world);
  o.normal=TransformObjectToWorldNormal(v.normal);return o;
 }
 half4 frag(Out i):SV_Target{
  float3 n=normalize(i.normal),eye=GetWorldSpaceNormalizeViewDir(i.world),vn=TransformWorldToViewDir(n);
  float2 ripple=float2(sin(i.world.y*9+_Time.y*3.1),cos(i.world.x*7+_Time.y*2.6))*.25;
  float3 back=SampleSceneColor(GetNormalizedScreenSpaceUV(i.p)+(vn.xy+ripple)*.011*(.5+_Faint));
  float graze=pow(1-saturate(dot(n,eye)),2.6);
  // A soft band of light wanders up the body.
  float band=pow(saturate(.5+.5*sin(i.world.y*2.4+(i.world.x+i.world.z)*.8-_Time.y*2.2)),6);
  float sheen=(graze*(.42+.58*band)+.045*band+.012)*_Faint;
  return half4(back+_Rim.rgb*sheen,1);
 }
 ENDHLSL
 }
 }
}
