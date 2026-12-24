#ifndef HUNT_LIT
#define HUNT_LIT
// Simple battlefield (see Stage.Calm): 1 flat and readable, 0 the detailed dressing.
#define HUNT_CALM 1
float4 _HBlocked,_HLow,_HHigh,_HRamp,_HLine,_HEarth,_HStyle,_HZones[21],_HSeams;
// Ground palettes per zone: 0 blocked, 1 low, 2 high, 3 ramp, 4 line, 5 earth, 6 style.
float3 HuntGround(int i,float x){return lerp(lerp(_HZones[i].rgb,_HZones[7+i].rgb,smoothstep(-_HSeams.z,_HSeams.z,x-_HSeams.x)),_HZones[14+i].rgb,smoothstep(-_HSeams.z,_HSeams.z,x-_HSeams.y));}
float4 HuntStyle(float x){return _HZones[(x<_HSeams.x?0:x<_HSeams.y?7:14)+6];}
// Shared lighting for the battlefield surfaces. Palette values come from Stage (VfxStage.cs).
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
TEXTURE2D_ARRAY(_DeckC); SAMPLER(sampler_DeckC);
TEXTURE2D_ARRAY(_DeckN); SAMPLER(sampler_DeckN);
TEXTURE2D_ARRAY(_DeckM); SAMPLER(sampler_DeckM);
TEXTURE2D(_HuntMask); SAMPLER(sampler_HuntMask);
TEXTURE2D(_HuntBlocks); SAMPLER(sampler_HuntBlocks);
TEXTURE2D(_HuntNoise); SAMPLER(sampler_HuntNoise);
float4 _DockOrigin;
float4 _HPaint,_HGlow1,_HGlow2,_HDeckA,_HDeckB,_HMoss,_HSoil,_HRock,_HGround;
float4 _HKit[16];
float4 _HuntActors[8];
float hash21(float2 p){float3 q=frac(p.xyx*float3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float4 Noise4(float2 uv){return SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,uv);}
float2 Noise4AtLod(float2 uv){return SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,uv,0).xy;}
float3 UnpackDeck(float4 n,float k){float3 v=n.xyz*2-1;v.xy*=k;return normalize(v);}
half4 HuntShade(SurfaceData s,float3 pos,float3 N,float4 clip)
{
    InputData i=(InputData)0;
    i.positionWS=pos;i.normalWS=N;i.viewDirectionWS=GetWorldSpaceNormalizeViewDir(pos);
    i.shadowCoord=TransformWorldToShadowCoord(pos);
    i.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(clip);
    i.bakedGI=max(0,SampleSH(N));i.shadowMask=1;i.preExposureMultiplier=1;
    s.alpha=1;
    // Fine normal detail beyond the pixel footprint becomes roughness instead of sparkle.
    float3 dx=ddx(N),dy=ddy(N);float v=min(.18,.5*(dot(dx,dx)+dot(dy,dy)));
    float r=1-s.smoothness;s.smoothness=1-sqrt(saturate(r*r+v));
    half3 c=max(0,UniversalFragmentPBR(i,s,false,true,false,false,true,false,true).rgb-s.emission);
    // Soft shoulder: wet ground glints, but never bleaches a patch of the map. Emission is left alone.
    half top=max(c.r,max(c.g,c.b)),over=max(0,top-.75);
    c*=(top-over+over/(1+over*1.6))/max(top,.001);
    return half4(c+s.emission,1);
}
#endif
