Shader "Nightfall/Cloak"
{
 // The local player's own cloaked units: the model stays readable, half dissolved into the ground behind it,
 // and every edge carries a bright cyan sheen.
 Properties {
  _BaseMap ("Base",2D)="grey" {}
  _EmissionMap ("Glow",2D)="black" {}
  _BaseColor ("Tint",Color)=(1,1,1,1)
  [HDR] _EmissionColor ("Glow colour",Color)=(0,0,0,1)
  [HDR] _Rim ("Rim",Color)=(.10,.95,1.35,1)
  _Bend ("Refraction",Float)=.012
  _Body ("Body",Range(0,1))=.62
  _Keep ("Own colours",Range(0,1))=0
 }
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
 TEXTURE2D(_BaseMap);SAMPLER(sampler_BaseMap);
 TEXTURE2D(_EmissionMap);
 CBUFFER_START(UnityPerMaterial)
 float4 _BaseMap_ST,_Rim,_BaseColor,_EmissionColor; float _Bend,_Body,_Keep;
 CBUFFER_END
 struct In { float3 pos:POSITION; float3 normal:NORMAL; float2 uv:TEXCOORD0; };
 struct Out { float4 p:SV_POSITION; float3 world:TEXCOORD0; float3 normal:TEXCOORD1; float2 uv:TEXCOORD2; };
 Out vert(In v){
  Out o;o.world=TransformObjectToWorld(v.pos);o.p=TransformWorldToHClip(o.world);
  o.normal=TransformObjectToWorldNormal(v.normal);o.uv=v.uv;return o;
 }
 half4 frag(Out i):SV_Target{
  float3 n=normalize(i.normal),eye=GetWorldSpaceNormalizeViewDir(i.world);
  float3 vn=TransformWorldToViewDir(n);
  float3 back=SampleSceneColor(GetNormalizedScreenSpaceUV(i.p)+vn.xy*_Bend);
  float3 map=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb;
  float light=.34+.66*saturate(dot(n,normalize(float3(-.35,.8,-.45))));
  float3 body=(dot(map,float3(.3,.59,.11))*.55+map*.6)*light*float3(.62,.98,1.16)+float3(.004,.020,.028);
  body=lerp(body,map*_BaseColor.rgb*light*1.25+float3(.004,.014,.018)+SAMPLE_TEXTURE2D(_EmissionMap,sampler_BaseMap,i.uv).rgb*_EmissionColor.rgb,_Keep);
  // Edges: grazing faces, and every place where the surface turns within a pixel or two.
  float graze=pow(1-saturate(dot(n,eye)),2.2);
  float3 dn=fwidth(n);float crease=saturate(dot(dn,1)*.55-.10);
  float sheen=smoothstep(.90,1,sin(dot(i.world,float3(.9,1.5,.7))-_Time.y*1.5)*.5+.5);
  float3 c=lerp(back,body,_Body)+_Rim.rgb*(graze*.85+crease*.42*(1-.7*_Keep)+sheen*.10);
  return half4(c,1);
 }
 ENDHLSL
 }
 }
}
