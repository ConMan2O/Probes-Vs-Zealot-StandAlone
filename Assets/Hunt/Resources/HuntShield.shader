Shader "Hunt/Shield"
{
    Properties { [HDR]_Tint("Tint",Color)=(.2,.9,1,1) _Power("Power",Float)=1 _Hit("Hit",Float)=0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+15" }
        Pass
        {
            Tags { "LightMode"="UniversalForwardOnly" }
            Blend One One ZWrite Off Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Tint;float _Power,_Hit;
            CBUFFER_END
            struct A{float3 p:POSITION;float3 n:NORMAL;};
            struct V{float4 p:SV_POSITION;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float3 o:TEXCOORD2;float eye:TEXCOORD3;};
            V vert(A i){V o;o.w=TransformObjectToWorld(i.p);o.p=TransformWorldToHClip(o.w);o.n=TransformObjectToWorldNormal(i.n);o.o=i.p*2;o.eye=-TransformWorldToView(o.w).z;return o;}
            float hex(float2 p){p=abs(p);return max(dot(p,float2(.5,.8660254)),p.x);}
            float cells(float2 u)
            {
                const float2 r=float2(1,1.7320508),h=r*.5;u+=64*r;float2 a=fmod(u,r)-h,b=fmod(u+h,r)-h;
                float2 g=dot(a,a)<dot(b,b)?a:b;return smoothstep(.40,.48,hex(g));
            }
            half4 frag(V i):SV_Target
            {
                float3 n=normalize(i.n),e=GetWorldSpaceNormalizeViewDir(i.w);
                float f=pow(1-saturate(dot(n,e)),2.6);
                float3 b=abs(normalize(i.o));float2 u=b.y>max(b.x,b.z)?i.o.xz:b.x>b.z?i.o.zy:i.o.xy;
                float net=cells(u*5.5);
                float sweep=smoothstep(.80,1,sin(i.o.y*3.2-_Time.y*2.6)*.5+.5);
                float gap=LinearEyeDepth(SampleSceneDepth(i.p.xy/_ScaledScreenParams.xy),_ZBufferParams)-i.eye;
                float seam=gap<0?0:exp(-gap*7);
                float v=f*1.0+net*(.07+.35*sweep+.6*f+_Hit)+seam*.55+.02+_Hit*.15;
                return half4(_Tint.rgb*v*_Power,0);
            }
            ENDHLSL
        }
    }
}
