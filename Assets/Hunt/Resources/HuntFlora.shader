// Trees, undergrowth and small lamps: vertex colours, wind and leaves that let light through.
Shader "Hunt/Flora"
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
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;float4 b:TEXCOORD0;}; // b: sway, phase, soft undergrowth, height
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float2 b:TEXCOORD3;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;float3 p=TransformObjectToWorld(v.p);
                float2 gust=Noise4AtLod(p.xz*.011+_Time.y*float2(.021,.013))-.45;
                float beat=sin(_Time.y*(1.1+.5*v.b.y)+v.b.y*40);
                p.xz+=(gust*.55+float2(beat,cos(_Time.y*.9+v.b.y*23))*.035)*v.b.x;
                if(v.b.z>.5)
                {
                    // Undergrowth bends away from units and gives way to buildings.
                    for(int i=0;i<8;i++)
                    {
                        float2 d=p.xz-_HuntActors[i].xy;float r=length(d),R=_HuntActors[i].z;
                        float k=saturate(1-r/max(R,.01))*step(.01,R);
                        p.xz+=d/max(r,.05)*k*v.b.w*.8;p.y-=k*v.b.w*.5;
                    }
                    p.y-=step(.45,SAMPLE_TEXTURE2D_LOD(_HuntBlocks,sampler_HuntBlocks,p.xz/256,0).r)*1.4;
                }
                o.pos=p;o.clip=TransformWorldToHClip(p);o.nrm=TransformObjectToWorldNormal(v.n);o.c=v.c;o.b=v.b.xy;return o;
            }
            half4 frag(Varyings v):SV_Target
            {
                SurfaceData s=(SurfaceData)0;s.albedo=v.c.rgb;s.smoothness=.16;s.occlusion=1;
                // Light that falls through a leaf from behind.
                Light L=GetMainLight(TransformWorldToShadowCoord(v.pos));float leaf=step(.2,v.c.a)*step(v.c.a,.5);
                float back=pow(saturate(dot(GetWorldSpaceNormalizeViewDir(v.pos),-L.direction)*.5+.5),2);
                s.emission=s.albedo*L.color*L.shadowAttenuation*back*.22*leaf;
                // Buds and lamps breathe very slowly.
                float glow=step(.5,v.c.a);s.emission+=v.c.rgb*glow*(1.5+.3*sin(_Time.y*.8+v.b.y*30));s.albedo*=1-glow*.7;
                return HuntShade(s,v.pos,normalize(v.nrm),v.clip);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            ZWrite On ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #define HUNT_SHADOW
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;float4 b:TEXCOORD0;}; // b: sway, phase, soft undergrowth, height
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float2 b:TEXCOORD3;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;float3 p=TransformObjectToWorld(v.p);
                float2 gust=Noise4AtLod(p.xz*.011+_Time.y*float2(.021,.013))-.45;
                float beat=sin(_Time.y*(1.1+.5*v.b.y)+v.b.y*40);
                p.xz+=(gust*.55+float2(beat,cos(_Time.y*.9+v.b.y*23))*.035)*v.b.x;
                if(v.b.z>.5)
                {
                    // Undergrowth bends away from units and gives way to buildings.
                    for(int i=0;i<8;i++)
                    {
                        float2 d=p.xz-_HuntActors[i].xy;float r=length(d),R=_HuntActors[i].z;
                        float k=saturate(1-r/max(R,.01))*step(.01,R);
                        p.xz+=d/max(r,.05)*k*v.b.w*.8;p.y-=k*v.b.w*.5;
                    }
                    p.y-=step(.45,SAMPLE_TEXTURE2D_LOD(_HuntBlocks,sampler_HuntBlocks,p.xz/256,0).r)*1.4;
                }
                o.pos=p;o.clip=TransformWorldToHClip(p);o.nrm=TransformObjectToWorldNormal(v.n);o.c=v.c;o.b=v.b.xy;return o;
            }
            #include "HuntPasses.hlsl"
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
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;float4 b:TEXCOORD0;}; // b: sway, phase, soft undergrowth, height
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float2 b:TEXCOORD3;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;float3 p=TransformObjectToWorld(v.p);
                float2 gust=Noise4AtLod(p.xz*.011+_Time.y*float2(.021,.013))-.45;
                float beat=sin(_Time.y*(1.1+.5*v.b.y)+v.b.y*40);
                p.xz+=(gust*.55+float2(beat,cos(_Time.y*.9+v.b.y*23))*.035)*v.b.x;
                if(v.b.z>.5)
                {
                    // Undergrowth bends away from units and gives way to buildings.
                    for(int i=0;i<8;i++)
                    {
                        float2 d=p.xz-_HuntActors[i].xy;float r=length(d),R=_HuntActors[i].z;
                        float k=saturate(1-r/max(R,.01))*step(.01,R);
                        p.xz+=d/max(r,.05)*k*v.b.w*.8;p.y-=k*v.b.w*.5;
                    }
                    p.y-=step(.45,SAMPLE_TEXTURE2D_LOD(_HuntBlocks,sampler_HuntBlocks,p.xz/256,0).r)*1.4;
                }
                o.pos=p;o.clip=TransformWorldToHClip(p);o.nrm=TransformObjectToWorldNormal(v.n);o.c=v.c;o.b=v.b.xy;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormalsOnly" }
            ZWrite On Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex HuntVert
            #pragma fragment NormalFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;float4 b:TEXCOORD0;}; // b: sway, phase, soft undergrowth, height
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float2 b:TEXCOORD3;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;float3 p=TransformObjectToWorld(v.p);
                float2 gust=Noise4AtLod(p.xz*.011+_Time.y*float2(.021,.013))-.45;
                float beat=sin(_Time.y*(1.1+.5*v.b.y)+v.b.y*40);
                p.xz+=(gust*.55+float2(beat,cos(_Time.y*.9+v.b.y*23))*.035)*v.b.x;
                if(v.b.z>.5)
                {
                    // Undergrowth bends away from units and gives way to buildings.
                    for(int i=0;i<8;i++)
                    {
                        float2 d=p.xz-_HuntActors[i].xy;float r=length(d),R=_HuntActors[i].z;
                        float k=saturate(1-r/max(R,.01))*step(.01,R);
                        p.xz+=d/max(r,.05)*k*v.b.w*.8;p.y-=k*v.b.w*.5;
                    }
                    p.y-=step(.45,SAMPLE_TEXTURE2D_LOD(_HuntBlocks,sampler_HuntBlocks,p.xz/256,0).r)*1.4;
                }
                o.pos=p;o.clip=TransformWorldToHClip(p);o.nrm=TransformObjectToWorldNormal(v.n);o.c=v.c;o.b=v.b.xy;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
    }
}
