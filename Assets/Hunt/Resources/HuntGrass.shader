Shader "Hunt/Grass"
{
    Properties {  }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Name "ForwardLit" Tags { "LightMode"="UniversalForwardOnly" }
            Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_ATLAS
            #pragma vertex HuntVert
            #pragma fragment frag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float4 b:TEXCOORD0;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 b:TEXCOORD2;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;float3 p=TransformObjectToWorld(v.p);float t=v.b.x;
                float2 wind=Noise4AtLod(p.xz*.03+_Time.y*float2(.035,.021));
                p.xz+=(wind-.42)*t*t*.42;
                for(int i=0;i<8;i++)
                {
                    float2 d=p.xz-_HuntActors[i].xy;float r=length(d),R=_HuntActors[i].z;
                    float k=saturate(1-r/max(R,.01))*step(.01,R);
                    p.xz+=d/max(r,.05)*k*t*.42;p.y-=k*t*v.b.w*.6;
                }
                float gone=SAMPLE_TEXTURE2D_LOD(_HuntBlocks,sampler_HuntBlocks,p.xz/256,0).r;
                p.y-=step(.45,gone)*1.2;
                o.pos=p;o.clip=TransformWorldToHClip(p);o.nrm=normalize(float3((wind-.42)*1.2,1).xzy);o.b=v.b;return o;
            }
            half4 frag(Varyings v):SV_Target
            {
                SurfaceData s=(SurfaceData)0;float t=v.b.x;
                float4 big=Noise4(v.pos.xz*.021);
                float3 c=lerp(float3(.060,.090,.034),float3(.115,.160,.058),t)*(.82+.36*v.b.y);
                c=lerp(c,c*float3(1.5,1.05,.7),step(.8,v.b.z)*.8);
                s.albedo=c*_HMoss.rgb*(.72+.56*big.r)*1.8;s.albedo=lerp(dot(s.albedo,float3(.3,.6,.1)).xxx,s.albedo,lerp(.30,.12,smoothstep(.05,.25,_HMoss.b-_HMoss.g)))*(.55+.62*smoothstep(.25,.75,big.r*.7+big.b*.3));s.smoothness=.32;s.occlusion=.45+.55*t;
                Light L=GetMainLight(TransformWorldToShadowCoord(v.pos));
                float back=pow(saturate(dot(GetWorldSpaceNormalizeViewDir(v.pos),-L.direction)*.5+.5),3);
                s.emission=s.albedo*L.color*L.shadowAttenuation*(.05+.22*back)*t;
                // Seed heads carry the arena light.
                s.emission+=_HGlow1.rgb*step(.985,v.b.z)*smoothstep(.8,1,t)*.9;
                return HuntShade(s,v.pos,normalize(v.nrm),v.clip);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex HuntVert
            #pragma fragment DepthFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float4 b:TEXCOORD0;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 b:TEXCOORD2;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;float3 p=TransformObjectToWorld(v.p);float t=v.b.x;
                float2 wind=Noise4AtLod(p.xz*.03+_Time.y*float2(.035,.021));
                p.xz+=(wind-.42)*t*t*.42;
                for(int i=0;i<8;i++)
                {
                    float2 d=p.xz-_HuntActors[i].xy;float r=length(d),R=_HuntActors[i].z;
                    float k=saturate(1-r/max(R,.01))*step(.01,R);
                    p.xz+=d/max(r,.05)*k*t*.42;p.y-=k*t*v.b.w*.6;
                }
                float gone=SAMPLE_TEXTURE2D_LOD(_HuntBlocks,sampler_HuntBlocks,p.xz/256,0).r;
                p.y-=step(.45,gone)*1.2;
                o.pos=p;o.clip=TransformWorldToHClip(p);o.nrm=normalize(float3((wind-.42)*1.2,1).xzy);o.b=v.b;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormalsOnly" }
            ZWrite On  Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex HuntVert
            #pragma fragment NormalFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float4 b:TEXCOORD0;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 b:TEXCOORD2;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;float3 p=TransformObjectToWorld(v.p);float t=v.b.x;
                float2 wind=Noise4AtLod(p.xz*.03+_Time.y*float2(.035,.021));
                p.xz+=(wind-.42)*t*t*.42;
                for(int i=0;i<8;i++)
                {
                    float2 d=p.xz-_HuntActors[i].xy;float r=length(d),R=_HuntActors[i].z;
                    float k=saturate(1-r/max(R,.01))*step(.01,R);
                    p.xz+=d/max(r,.05)*k*t*.42;p.y-=k*t*v.b.w*.6;
                }
                float gone=SAMPLE_TEXTURE2D_LOD(_HuntBlocks,sampler_HuntBlocks,p.xz/256,0).r;
                p.y-=step(.45,gone)*1.2;
                o.pos=p;o.clip=TransformWorldToHClip(p);o.nrm=normalize(float3((wind-.42)*1.2,1).xzy);o.b=v.b;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
    }
}
