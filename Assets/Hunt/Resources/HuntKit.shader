Shader "Hunt/Kit"
{
    Properties {  }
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
            #pragma vertex HuntVert
            #pragma fragment frag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;return o;
            }
            half4 frag(Varyings v):SV_Target
            {
                int id=(int)round(v.c.r*16);
                #if HUNT_CALM
                if(id==11) // plain cliff face, a touch lighter towards its lip
                {
                    SurfaceData f=(SurfaceData)0;f.albedo=_HBlocked.rgb*(.55+.45*v.c.b);f.smoothness=.05;f.occlusion=1;f.emission=_HBlocked.rgb*(.35+.55*v.c.b); // never sinks to black
                    return HuntShade(f,v.pos,normalize(v.nrm),v.clip);
                }
                #endif
                float3 N=normalize(v.nrm),w=abs(N);w=pow(w,6);w/=w.x+w.y+w.z;
                float layer=id==10?4:8;float k=id==10?.42:.25;
                float2 ux=v.pos.zy*k,uy=v.pos.xz*k,uz=v.pos.xy*k;
                float4 C=SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,ux,layer)*w.x+SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,uy,layer)*w.y+SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,uz,layer)*w.z;
                float4 M=SAMPLE_TEXTURE2D_ARRAY(_DeckM,sampler_DeckM,ux,layer)*w.x+SAMPLE_TEXTURE2D_ARRAY(_DeckM,sampler_DeckM,uy,layer)*w.y+SAMPLE_TEXTURE2D_ARRAY(_DeckM,sampler_DeckM,uz,layer)*w.z;
                float3 nx=UnpackDeck(SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,ux,layer),1),ny=UnpackDeck(SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,uy,layer),1),nz=UnpackDeck(SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,uz,layer),1);
                float3 G=N;
                N=normalize(N+float3(0,nx.y,nx.x)*w.x+float3(ny.x,0,ny.y)*w.y+float3(nz.x,nz.y,0)*w.z);
                float4 big=Noise4(v.pos.xz*.031+v.pos.y*.05);
                SurfaceData s=(SurfaceData)0;
                float4 K=_HKit[id];
                float ao=v.c.g;
                if(id==10)
                {
                    s.albedo=C.rgb*_HRock.rgb*1.7;float top=smoothstep(.55,.9,G.y+.25*(C.a-.5));
                    float3 moss=SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,uy,6).rgb*_HMoss.rgb*1.9;
                    s.albedo=lerp(s.albedo,moss,top*_HMoss.a);s.metallic=0;s.smoothness=.22;s.occlusion=lerp(1,ao,.85)*M.g;
                }
                else
                {
                    float wear=v.c.b*smoothstep(.25,.6,M.r*.5+big.g*.7);
                    s.albedo=K.rgb*C.rgb*5.2*(.80+.34*v.c.a);
                    s.albedo=lerp(s.albedo,_HKit[4].rgb*1.7,wear*.55);
                    // Soot gathers in recesses and towards the foot of each storey.
                    s.albedo*=lerp(.45,1,smoothstep(.12,.85,ao));
                    s.metallic=saturate(K.a*(.3+.4*M.r)+wear*.2);s.smoothness=saturate(M.a*.95+wear*.12-.06);
                    if(id==2||id==6){s.smoothness*=.6;}
                    s.occlusion=ao*M.g;
                    float flick=.82+.18*sin(_Time.y*1.3+v.c.a*40);
                    if(id==7)s.emission=_HGlow1.rgb*(HUNT_CALM?.25:2.1)*flick;
                    if(id==8)s.emission=_HGlow2.rgb*(HUNT_CALM?.2:2.0)*flick;
                }
                if(v.pos.y<-2)s.emission*=.65;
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
            #define HUNT_SHADOW
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;return o;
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
            #pragma vertex HuntVert
            #pragma fragment DepthFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;return o;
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
            #pragma vertex HuntVert
            #pragma fragment NormalFrag
            #include "HuntLit.hlsl"
            struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
    }
}
