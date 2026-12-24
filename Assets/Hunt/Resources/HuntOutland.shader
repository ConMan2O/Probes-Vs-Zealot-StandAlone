Shader "Hunt/Outland"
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
            // Dark broken country beyond the border. Colour: r baked shade, g stone rather than turf, b distance from the border / 64, a dead metal.
            float2 cellAt(float2 c){float4 h=frac(sin(float4(dot(c,float2(127.1,311.7)),dot(c,float2(269.5,183.3)),0,0))*43758.5453);return h.xy;}
            // Same slabs as the arena's cracked stone, so its joints run on across the border.
            float Joint(float2 p,out float id)
            {
                float2 n=floor(p),f=p-n,nearest=0,to=0;float best=9;id=0;
                for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float2 g=float2(i,j),r=g+cellAt(n+g)-f;float d=dot(r,r);if(d<best){best=d;nearest=g;to=r;}}
                id=cellAt(n+nearest+7.3).x;best=9;
                for(int v=-2;v<=2;v++)for(int u=-2;u<=2;u++){float2 g=nearest+float2(u,v),r=g+cellAt(n+g)-f,k=r-to;if(dot(k,k)>1e-5)best=min(best,dot(.5*(to+r),normalize(k)));}
                return best;
            }
            float Lum(float3 c){return dot(c,float3(.3,.59,.11));}
            float Mean(int layer){return max(.02,Lum(SAMPLE_TEXTURE2D_ARRAY_LOD(_DeckC,sampler_DeckC,float2(.5,.5),layer,9).rgb));}
            half4 frag(Varyings v):SV_Target
            {
                float3 p=v.pos,hard=normalize(cross(ddy(p),ddx(p)));hard*=dot(hard,v.nrm)<0?-1:1;
                float3 G=normalize(v.nrm),N=normalize(G+hard*.6); // part facet, part smooth: broken rock, not dough
                float away=v.c.b*64;
                float4 big=Noise4(p.xz*.021),mid=Noise4(p.xz*.083+.37);
                float zone=p.x+(big.b-.5)*9+(mid.r-.5)*3;float4 style=HuntStyle(zone);
                float px=max(length(ddx(p)),length(ddy(p)));
                float3 w=pow(abs(G),10);w/=w.x+w.y+w.z;const float k=1/7.0;
                float2 ux=p.zy*k,uy=p.xz*k,uz=p.xy*k;
                float3 C=SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,ux,4).rgb*w.x+SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,uy,4).rgb*w.y+SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,uz,4).rgb*w.z;
                float3 nx=UnpackDeck(SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,ux,4),1),ny=UnpackDeck(SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,uy,4),1),nz=UnpackDeck(SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,uz,4),1);
                N=normalize(N+(float3(0,nx.y,nx.x)*w.x+float3(ny.x,0,ny.y)*w.y+float3(nz.x,nz.y,0)*w.z)*.55);
                float grain=clamp(Lum(C)/Mean(4),.35,1.9),flat1=smoothstep(.72,.93,G.y);
                float3 stone=lerp(HuntGround(0,zone)*1.5,HuntGround(2,zone),.62)*lerp(1,grain,.55)*(.86+.28*big.r);
                [branch]if(away<26&&flat1>.01)
                {
                    float2 q=p.xz+(Noise4(p.xz*.09).xy-.5)*2.6+(Noise4(p.xz*.43).xy-.5)*.35;float id;float d=Joint(q*.27,id)/.27,width=.035+.07*mid.g;
                    float crack=1-smoothstep(width*.4,width+px*.8,d);
                    stone*=lerp(1,(.90+.20*id)*(1-.62*crack),flat1*smoothstep(26,14,away));
                }
                // Turf or sand creeps out from low borders and thins to bare rock.
                int layer=(int)style.x;
                float3 L=SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,p.xz/6,layer).rgb;
                float3 turf=lerp(HuntGround(1,zone),HuntGround(5,zone),.45)*lerp(1,clamp(Lum(L)/Mean(layer),.35,1.9),.62)*(.84+.32*big.r);
                float hold=saturate((1-v.c.g)*1.15-away*.05+(mid.g-.5)*1.1+(grain-1)*.25);
                float3 c=lerp(stone,turf,smoothstep(.42,.62,hold)*smoothstep(.70,.90,G.y+(mid.r-.5)*.1));
                c=lerp(c,lerp(HuntGround(0,zone)*1.2,HuntGround(2,zone),.45)*lerp(1,grain,.75),1-flat1);
                // Bedding layers give the bare faces a grain of their own.
                float bed=p.y*1.15+mid.b*1.6+big.g*2,layerId=hash21(float2(floor(bed),7)),joint=smoothstep(.0,.16,frac(bed));
                c*=lerp(1,(.72+.5*layerId)*lerp(.6,1,joint),(1-flat1)*(1-v.c.a)*smoothstep(.16,.05,px));
                float metal=v.c.a;
                c=lerp(c,_HKit[0].rgb*.55*lerp(1,grain,.8),metal);
                // The arena is the lit place: the country starts a shade darker and keeps losing light.
                c*=lerp(.92,.62,smoothstep(0,22,away));
                float shade=lerp(.22,1.32,v.c.r);
                SurfaceData s=(SurfaceData)0;s.albedo=c*shade;s.smoothness=lerp(.08,.35,metal);s.metallic=metal*.4;s.occlusion=saturate(v.c.r*1.35);s.emission=c*shade*lerp(.55,.10,saturate(dot(normalize(v.nrm),_MainLightPosition.xyz)*1.6)); // slopes in shade never sink to black
                return HuntShade(s,p,N,v.clip);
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
