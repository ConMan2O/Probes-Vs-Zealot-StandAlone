Shader "Hunt/Vfx"
{
    // Every sprite, flipbook and beam goes through one premultiplied batch. Sheet: 0 sprites, 1 beam, 2 smoke, 3 fire.
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+20" }
        Pass
        {
            Tags { "LightMode"="UniversalForwardOnly" }
            Blend One OneMinusSrcAlpha ZWrite Off ZTest LEqual Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            TEXTURE2D(_Sprites);SAMPLER(sampler_Sprites);TEXTURE2D(_Beam);SAMPLER(sampler_Beam);
            TEXTURE2D(_Smoke);SAMPLER(sampler_Smoke);TEXTURE2D(_Fire);SAMPLER(sampler_Fire);
            struct A{float3 p:POSITION;float4 c:COLOR;float4 uv:TEXCOORD0;};
            struct V{float4 p:SV_POSITION;float4 c:COLOR;float4 uv:TEXCOORD0;float eye:TEXCOORD1;};
            V vert(A i){V o;o.p=TransformWorldToHClip(i.p);o.c=i.c;o.uv=i.uv;o.eye=-TransformWorldToView(i.p).z;return o;}
            half4 frag(V i):SV_Target
            {
                float2 s=i.p.xy/_ScaledScreenParams.xy;
                float gap=LinearEyeDepth(SampleSceneDepth(s),_ZBufferParams)-i.eye;
                float soft=i.uv.w<=0?1:saturate(gap/i.uv.w);
                int k=(int)round(i.uv.z);
                // Sampled up front: derivatives are not available inside branches.
                half4 a=SAMPLE_TEXTURE2D(_Sprites,sampler_Sprites,i.uv.xy),b=SAMPLE_TEXTURE2D(_Beam,sampler_Beam,i.uv.xy);
                half4 m=SAMPLE_TEXTURE2D(_Smoke,sampler_Smoke,i.uv.xy),f=SAMPLE_TEXTURE2D(_Fire,sampler_Fire,i.uv.xy);
                if(k==0)return half4(i.c.rgb*a.a*i.c.a*soft,0);
                if(k==1)
                {
                    half3 c=i.c.rgb*(b.g*.55+b.b*.45)+(i.c.rgb*.6+.4*max(i.c.r,max(i.c.g,i.c.b)))*b.r;
                    return half4(c*i.c.a*soft,0);
                }
                if(k==2)
                {
                    half o=m.a*i.c.a*soft;
                    half3 l=max(0,SampleSH(half3(0,1,0)))*.8+_MainLightColor.rgb*.30*m.b;
                    return half4(i.c.rgb*l*(.45+.75*m.b)*o,o);
                }
                half heat=f.g;
                half3 hot=half3(1,.32,.05)*heat*2.2+half3(1,.72,.30)*pow(heat,3)*3.2;
                half o=f.a*i.c.a*soft;
                half3 soot=half3(.05,.045,.045)*(.4+.8*f.b);
                return half4((soot+hot*i.c.rgb)*o,o*(1-.55*heat));
            }
            ENDHLSL
        }
    }
}
