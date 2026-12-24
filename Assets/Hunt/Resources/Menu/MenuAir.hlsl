#ifndef MENU_AIR
#define MENU_AIR
// Night air of the title screen, shared by the sky, the scenery and the drifting fog so all of them meet without a seam.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
float4 _MOrigin;   // stage origin, w: 1 / fog height
float4 _MMoon;     // direction of the eclipse, w: angular radius
float4 _MGate;     // gate centre, w: charge 0..1 and beyond at launch
float4 _MLight;    // teal side, ember side, lightning left, lightning right
float4 _MFog;      // density, overall exposure, time, -
TEXTURE2D(_HuntNoise);SAMPLER(sampler_HuntNoise);
float mhash(float2 p){float3 q=frac(p.xyx*float3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
half3 MenuAir(float3 d)
{
    float side=atan2(d.x,max(.001,d.z)),low=exp(-abs(d.y+.02)*5.5);
    float m=saturate(dot(d,_MMoon.xyz));
    half3 c=lerp(half3(.0075,.0145,.024),half3(.0022,.0048,.0105),saturate(d.y*2.6));
    c+=half3(.030,.082,.098)*(pow(m,30)*.62+pow(m,6)*.09)*_MLight.x;
    c+=half3(.006,.030,.038)*low*smoothstep(-.05,-.75,side)*_MLight.x;
    c+=half3(.72,.185,.032)*(low*.75+low*low*.6)*exp(-pow(abs(side-.46)/.27,2))*_MLight.y;
    c+=half3(.10,.34,.38)*pow(m,9)*_MGate.w*.55;
    return c*_MFog.y;
}
// Haze that pools low between the towers. Returns how much of the surface is gone.
float MenuHaze(float3 pos,float dist)
{
    float a=(_WorldSpaceCameraPos.y-_MOrigin.y)*_MOrigin.w,b=(pos.y-_MOrigin.y)*_MOrigin.w,k=b-a;
    float mean=abs(k)<.001?exp(-a):(exp(-a)-exp(-b))/k;
    return 1-exp(-max(0,dist-9)*_MFog.x*clamp(mean,0,9));
}
#endif
