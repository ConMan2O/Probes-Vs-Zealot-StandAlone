Shader "Nightfall/Tactical"
{
 Properties { _Tint ("Color",Color)=(1,1,1,1) }
 SubShader {
 Tags { "Queue"="Transparent+10" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
 Pass {
 Blend SrcAlpha OneMinusSrcAlpha
 ZWrite Off
 Cull Off
 Offset -1,-1
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 float4 _Tint;
 struct In { float3 pos:POSITION; float4 color:COLOR; };
 struct Out { float4 p:SV_POSITION; float4 color:COLOR; };
 Out vert(In v){Out o;o.p=TransformObjectToHClip(v.pos);o.color=v.color;return o;}
 half4 frag(Out i):SV_Target{return _Tint*i.color;}
 ENDHLSL
 }
 }
}
