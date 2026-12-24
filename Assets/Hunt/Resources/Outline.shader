Shader "Nightfall/Outline"
{
 // A clean line around one model: its back faces, pushed out by a fixed number of pixels.
 Properties { [HDR] _Tint ("Tint",Color)=(.6,1.1,1.3,1) _Width ("Pixels",Float)=2 _Back ("Push back",Float)=.6 }
 SubShader {
 Tags { "Queue"="Geometry+20" "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
 Pass {
 Tags { "LightMode"="UniversalForward" }
 Cull Front ZWrite On
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float4 _Tint; float _Width,_Back;
 CBUFFER_END
 struct In { float3 pos:POSITION; float3 normal:NORMAL; };
 float4 vert(In v):SV_POSITION{
  float3 eye=TransformWorldToView(TransformObjectToWorld(v.pos));
  // Pushed away along the line of sight: only the silhouette of the whole model keeps its line, never the seams between its parts.
  eye*=1+_Back/max(1,-eye.z);
  float4 p=TransformWViewToHClip(eye);
  float2 n=TransformWorldToHClipDir(TransformObjectToWorldNormal(v.normal)).xy;
  float s=_ScaledScreenParams.y/1080;
  p.xy+=n/max(1e-4,length(n))*_Width*s*2/_ScaledScreenParams.xy*p.w;return p;
 }
 half4 frag():SV_Target{return half4(_Tint.rgb,1);}
 ENDHLSL
 }
 }
}
