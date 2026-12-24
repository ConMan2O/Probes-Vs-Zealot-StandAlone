Shader "Hunt/MenuPhase"
{
    // The Zealot of the title while he teleports: his own surface, eaten away from the feet up along a thin glowing seam.
    // Property names match URP Lit, so the material copies everything from his real one.
    Properties
    {
        _BaseMap("Base",2D)="white"{} _BaseColor("Tint",Color)=(1,1,1,1) _BumpMap("Normal",2D)="bump"{} _MetallicGlossMap("Mask",2D)="white"{} _EmissionMap("Glow",2D)="black"{}
        [HDR]_EmissionColor("Glow tint",Color)=(1,1,1,1)
        _Phase("Gone",Range(0,1))=0 _Low("Feet",Float)=0 _Tall("Height",Float)=2.4 [HDR]_Seam("Seam",Color)=(5,1.1,.22,1)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        TEXTURE2D(_BaseMap);SAMPLER(sampler_BaseMap);TEXTURE2D(_BumpMap);TEXTURE2D(_MetallicGlossMap);TEXTURE2D(_EmissionMap);TEXTURE2D(_HuntNoise);SAMPLER(sampler_HuntNoise);
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseColor,_EmissionColor,_Seam;float _Phase,_Low,_Tall;
        CBUFFER_END
        struct A{float3 p:POSITION;float3 n:NORMAL;float4 t:TANGENT;float2 uv:TEXCOORD0;};
        struct V{float4 clip:SV_POSITION;float3 w:TEXCOORD0;float2 uv:TEXCOORD1;float3 n:TEXCOORD2;float4 t:TEXCOORD3;};
        V vert(A i){V o;o.w=TransformObjectToWorld(i.p);o.clip=TransformWorldToHClip(o.w);o.uv=i.uv;o.n=TransformObjectToWorldNormal(i.n);o.t=float4(TransformObjectToWorldDir(i.t.xyz),i.t.w*GetOddNegativeScale());return o;}
        /// Distance to the seam: below zero is gone.
        float Left(float3 w)
        {
            float n=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,w.xy*.55+w.z*.21,0).r*.65+SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,w.zy*1.7+.3,0).g*.35;
            float up=saturate((w.y-_Low)/_Tall);
            return up*.62+saturate((n-.25)*2)*.38-(_Phase*1.12-.06);
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_ATLAS
            half4 frag(V v,bool front:SV_IsFrontFace):SV_Target
            {
                float left=Left(v.w);clip(left);
                float3 tn=UnpackNormal(SAMPLE_TEXTURE2D(_BumpMap,sampler_BaseMap,v.uv)),N=normalize(v.n);if(!front)N=-N;
                float3 B=cross(N,v.t.xyz)*v.t.w;N=normalize(v.t.xyz*tn.x+B*tn.y+N*tn.z);
                half4 m=SAMPLE_TEXTURE2D(_MetallicGlossMap,sampler_BaseMap,v.uv);
                SurfaceData s=(SurfaceData)0;s.albedo=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,v.uv).rgb*_BaseColor.rgb;s.metallic=m.r;s.smoothness=m.a;s.occlusion=m.g;s.alpha=1;s.normalTS=tn;
                float seam=exp(-left*70)*.9+exp(-left*14)*.03;
                s.emission=SAMPLE_TEXTURE2D(_EmissionMap,sampler_BaseMap,v.uv).rgb*_EmissionColor.rgb+_Seam.rgb*seam*smoothstep(0,.05,_Phase)*smoothstep(1,.96,_Phase);
                InputData d=(InputData)0;d.positionWS=v.w;d.normalWS=N;d.viewDirectionWS=GetWorldSpaceNormalizeViewDir(v.w);d.shadowCoord=TransformWorldToShadowCoord(v.w);
                d.bakedGI=SampleSH(N);d.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(v.clip);d.shadowMask=1;
                return half4(UniversalFragmentPBR(d,s).rgb,1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" } Cull Off ColorMask R
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            float frag(V v):SV_Target{clip(Left(v.w));return v.clip.z;}
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthNormals" } Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            half4 frag(V v):SV_Target{clip(Left(v.w));return half4(NormalizeNormalPerPixel(v.n),0);}
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" } Cull Off ColorMask 0
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex shadow
            #pragma fragment frag
            float3 _LightDirection;
            V shadow(A i){V o=vert(i);o.clip=TransformWorldToHClip(ApplyShadowBias(o.w,o.n,_LightDirection));o.clip=ApplyShadowClamping(o.clip);return o;}
            half4 frag(V v):SV_Target{clip(Left(v.w));return 0;}
            ENDHLSL
        }
    }
}
