Shader "Hunt/Crystal"
{
    Properties { [HDR]_Core("Core",Color)=(.02,.3,1,1) [HDR]_Tip("Tip",Color)=(.3,.9,1,1) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Name "ForwardLit" Tags { "LightMode"="UniversalForwardOnly" }
            Cull Back
            HLSLPROGRAM
            #pragma target 4.5
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_ATLAS
            #pragma multi_compile_instancing
            #pragma vertex HuntVert
            #pragma fragment frag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float3 obj:TEXCOORD3;};
            float4 _Core,_Tip;
            Varyings HuntVert(Attributes v)
            {
                Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;o.obj=o.pos;return o;
            }
            half4 frag(Varyings v):SV_Target
            {
                // Refractive look: layered internal facets sampled along the bent view ray.
                float3 N=normalize(v.nrm),V=GetWorldSpaceNormalizeViewDir(v.pos);
                float3 R=refract(-V,N,.68);float f=pow(1-saturate(dot(N,V)),3.5);
                float inner=0;
                for(int i=1;i<=3;i++){float3 q=v.pos+R*i*.13;float4 n=Noise4(q.xz*.55+q.y*float2(.31,.23)+i*.37);inner+=smoothstep(.48,.72,n.g)*(.62/i)+n.r*.18;}
                float h=v.c.r;
                SurfaceData s=(SurfaceData)0;
                float3 deep=_Core.rgb;
                // Raw stone, not candy: dark and dusty at the foot, clear only where it catches light.
                float dust=smoothstep(.45,.80,Noise4(v.obj.xz*1.7+v.obj.y*.9).g)*(1-h*.7);
                s.albedo=lerp(lerp(deep*.20,_Tip.rgb*.22,saturate(h*.8+inner*.25)),float3(.045,.043,.040),dust*.75);
                // Growth lines and clouded veins: a grown mineral, not cast glass.
                float vein=Noise4(v.obj.xz*2.6+v.obj.y*float2(3.1,-2.3)).b,line1=Noise4(v.obj.xz*7+v.obj.y*float2(1.2,.9)).g;
                float grain=smoothstep(.30,.70,vein)*.65+smoothstep(.35,.65,line1)*.35;
                s.albedo*=.38+.85*grain;
                s.smoothness=lerp(.86*(.55+.35*grain),.30,dust);s.metallic=.05;s.occlusion=lerp(.35,1,saturate(h*1.8));
                float pulse=.85+.15*sin(_Time.y*1.1+v.c.g*6.28);
                s.emission=(deep*(.04+.30*inner*inner*grain+.16*pow(saturate(1-h),3))*pulse+_Tip.rgb*(f*.34+.20*smoothstep(.75,1,h)*inner))*(1-.8*dust)*.46;
                return HuntShade(s,v.pos,N,v.clip);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            ZWrite On ColorMask 0 Cull Back
            HLSLPROGRAM
            #pragma target 4.5
            #pragma multi_compile_instancing
            #define HUNT_SHADOW
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float3 obj:TEXCOORD3;};
            float4 _Core,_Tip;
            Varyings HuntVert(Attributes v)
            {
                Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;o.obj=o.pos;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R Cull Back
            HLSLPROGRAM
            #pragma target 4.5
            #pragma multi_compile_instancing
            #pragma vertex HuntVert
            #pragma fragment DepthFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float3 obj:TEXCOORD3;};
            float4 _Core,_Tip;
            Varyings HuntVert(Attributes v)
            {
                Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;o.obj=o.pos;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormalsOnly" }
            ZWrite On  Cull Back
            HLSLPROGRAM
            #pragma target 4.5
            #pragma multi_compile_instancing
            #pragma vertex HuntVert
            #pragma fragment NormalFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float3 obj:TEXCOORD3;};
            float4 _Core,_Tip;
            Varyings HuntVert(Attributes v)
            {
                Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;o.obj=o.pos;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
    }
}
