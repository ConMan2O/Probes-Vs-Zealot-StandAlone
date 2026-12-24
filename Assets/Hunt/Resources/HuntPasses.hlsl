// Depth, normal and shadow passes. Expects HuntVert(Attributes) giving Varyings with clip, pos and nrm.
#if defined(HUNT_SHADOW)
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
float3 _LightDirection;float3 _LightPosition;
Varyings ShadowVert(Attributes v)
{
    Varyings o=HuntVert(v);
    #if _CASTING_PUNCTUAL_LIGHT_SHADOW
    float3 L=normalize(_LightPosition-o.pos);
    #else
    float3 L=_LightDirection;
    #endif
    o.clip=TransformWorldToHClip(ApplyShadowBias(o.pos,o.nrm,L));
    #if UNITY_REVERSED_Z
    o.clip.z=min(o.clip.z,UNITY_NEAR_CLIP_VALUE);
    #else
    o.clip.z=max(o.clip.z,UNITY_NEAR_CLIP_VALUE);
    #endif
    return o;
}
half4 ShadowFrag(Varyings i):SV_Target{return 0;}
#else
half DepthFrag(Varyings i):SV_Target{return i.clip.z;}
half4 NormalFrag(Varyings i):SV_Target{return half4(normalize(i.nrm),0);}
#endif
