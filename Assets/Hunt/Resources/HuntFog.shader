Shader "Hunt/Fog"
{
    // Declared so that Blit binds the previous field; undeclared it reads as flat grey.
    Properties { [HideInInspector]_MainTex("Field",2D)="black"{} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off
        HLSLINCLUDE
        #pragma target 3.5
        #define HUNT_CALM 1 // see Stage.Calm
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        ENDHLSL
        Pass // 0: full screen veil over everything opaque
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            TEXTURE2D(_HuntFog);SAMPLER(sampler_HuntFog);
            TEXTURE2D(_HuntNoise);SAMPLER(sampler_HuntNoise);TEXTURE2D(_HuntOre);
            float4 _HFogColor,_HFogEdge,_HHaze,_HSector,_HHazes[3],_HSeams; // haze a: density. sector: min xz, max xz
            // Dark haze of the outside at a world x; the joined arena has three palettes.
            half3 Gloom(float x)
            {
                half3 c=lerp(lerp(_HHazes[0].rgb,_HHazes[1].rgb,smoothstep(-14,14,x-_HSeams.x)),_HHazes[2].rgb,smoothstep(-14,14,x-_HSeams.y));
                return lerp(dot(c,half3(.2126,.7152,.0722)).xxx,c,.55)*.5;
            }
            half4 frag(Varyings i):SV_Target
            {
                float2 uv=i.texcoord;
                half4 src=SAMPLE_TEXTURE2D_X(_BlitTexture,sampler_PointClamp,uv);half3 c=src.rgb;
                if(_WorldSpaceCameraPos.y>400)return src; // the portrait studio, high above the map, has no weather
                float z=SampleSceneDepth(uv);
                #if UNITY_REVERSED_Z
                bool sky=z<=0;
                #else
                bool sky=z>=1;
                #endif
                half away=0;
                #if HUNT_CALM
                // From the playing camera the void around the arena is only a dark backdrop. Title and portrait cameras sit low or far off.
                away=smoothstep(6.5,8.5,_WorldSpaceCameraPos.y)*(1-smoothstep(200,300,_WorldSpaceCameraPos.y));
                #endif
                #if HUNT_CALM
                // Far country and sky end in the same dark haze, so the world has no visible end.
                if(sky)
                {
                    float3 far=ComputeWorldSpacePosition(uv,.5,UNITY_MATRIX_I_VP)-_WorldSpaceCameraPos;
                    half here=smoothstep(-500,-400,_WorldSpaceCameraPos.y); // not on the title stage or in portraits
                    half low=1-smoothstep(.02,.30,normalize(far).y);
                    return half4(lerp(c,Gloom(_WorldSpaceCameraPos.x+far.x/max(1e-3,length(far.xz))*70),max(away,low)*here),src.a);
                }
                #else
                if(sky)return src;
                #endif
                float3 p=ComputeWorldSpacePosition(uv,z,UNITY_MATRIX_I_VP);
                // The portrait studio lives far below the world and has no weather.
                if(p.y<-500)return src;
                float2 g=clamp(p.xz,_HSector.xy+.6,_HSector.zw-.6);
                half2 f=SAMPLE_TEXTURE2D(_HuntFog,sampler_HuntFog,g/256).rg;
                // Everything beyond the rim belongs to the vista, not to the match.
                float2 past=max(_HSector.xy-p.xz,p.xz-_HSector.zw);half outside=smoothstep(1.2,3,max(past.x,past.y));float beyond=length(max(past,0));
                float2 t=_Time.y*float2(.011,.007);
                float2 w=p.xz*.022+p.y*.03;
                half4 n=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,w+t),m=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,w*2.3-t*1.6+n.xy*.12);
                half smoke=n.r*.65+m.r*.45;
                // The noise ripples only the border, so the edge stays readable.
                half raw=saturate(f.r+(smoke-.55)*.40*f.r*(1-f.r)*4);
                half seen=saturate(f.g+(smoke-.55)*.7*f.g*(1-f.g)*4);
                half vis=smoothstep(.18,.82,raw);seen=smoothstep(.10,.90,seen);
                #if HUNT_CALM
                raw=f.r;smoke=.5;vis=smoothstep(.40,.60,raw)*exp(-beyond*.10);seen=smoothstep(.2,.8,f.g);
                #endif
                // Crystals are the prize on every route: their cells are masked, kept vivid out of sight and gold is pushed to real gold.
                half hue=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));
                half3 vein=SAMPLE_TEXTURE2D(_HuntOre,sampler_LinearClamp,p.xz/256).rgb; // blue: ground height, so cliffs below stay untouched
                half2 ore=smoothstep(.12,.45,vein.rg)*smoothstep(.0,.10,p.y-vein.b*12.75)*(1-outside);
                #if HUNT_CALM
                ore*=smoothstep(.05,.14,hue);
                #else
                ore*=smoothstep(.015,.07,hue);
                #endif
                half top=max(c.r,max(c.g,c.b));
                c=lerp(c,top*lerp(half3(1.0,.42,.01),half3(1.12,.76,.13),smoothstep(.15,1.2,top)),ore.g*.75);
                #if HUNT_CALM
                c=lerp(c,top*lerp(half3(.03,.26,1.0),half3(.35,.75,1.25),smoothstep(.15,1.2,top)),ore.r*.5);
                #endif
                half gemless=max(ore.r,ore.g);
                half l=dot(c,half3(.2126,.7152,.0722));
                half3 tone=_HFogColor.rgb/max(.001,max(_HFogColor.r,max(_HFogColor.g,_HFogColor.b)));
                half3 cool=lerp(half3(1,1,1),tone,.30);
                // Out of sight the ground turns to a cool, even moonlit map. Shadows are opened, so walls, ramps and routes read at a glance.
                half open=1+1.1*exp(-l*13);
                #if HUNT_CALM
                open=1+.35*exp(-l*13);
                #else
                c*=lerp(1+.55*exp(-l*13),1,gemless);
                #endif
                half gem=max(ore.r,ore.g);
                half3 memory=lerp(l.xxx,c,.42)*cool*open*(.60+.06*smoke)+tone*.006;
                half3 shroud=lerp(l.xxx,c,.16)*lerp(half3(1,1,1),tone,.45)*open*(.42+.06*smoke)+_HFogColor.rgb*(.10+.16*smoke);
                #if HUNT_CALM
                // The same map, only darker, so grass stays grass out of sight.
                memory=lerp(l.xxx,c,.85)*lerp(1,cool,.4)*open*.58;shroud=lerp(l.xxx,c,.72)*lerp(1,cool,.4)*open*.44;
                #endif
                memory=lerp(memory,c*.85+hue*c*.25,gem);shroud=lerp(shroud,c*.68+hue*c*.25,gem);
                half3 o=lerp(shroud,memory,seen);
                // Just outside sight the light falls off in a soft penumbra, then a fine drifting rim marks the exact border.
                o=lerp(o,c,vis);
                half rim=exp(-pow(abs(raw-.36)/.075,2))*(.35+.65*smoothstep(.35,.75,m.g+.25*n.b));
                #if HUNT_CALM
                rim=exp(-pow(abs(raw-.5)/.045,2));
                o+=_HFogEdge.rgb*rim*.10*max(seen,.6)*(1-outside);
                #else
                o+=_HFogEdge.rgb*(rim*.085+.030*vis*(1-vis)*4)*max(seen,.35);
                #endif
                #if !HUNT_CALM
                o=lerp(o,c,outside);
                #endif
                // Haze pooling below the decks and with distance.
                float deep=(1-exp(min(0,(p.y+2.4))*.045))*lerp(1,.9,outside);
                float dist=distance(p,_WorldSpaceCameraPos);
                float far=1-exp(-max(0,dist-30)*_HHaze.a*lerp(.02,.05,outside));
                #if HUNT_CALM
                // The country outside takes the arena's fog at its border, then drowns with depth and distance.
                float sink=(1-exp(min(0,p.y+1.2)*(.05+.06*n.r)))*smoothstep(1,7,beyond),fade=smoothstep(10,60,beyond+(m.r-.5)*8);
                half3 gloom=Gloom(p.x);
                o=lerp(o,gloom*lerp(2.4,1,fade)*(.75+.5*n.r),max(sink*.9,fade));
                outside=0;deep*=step(beyond,.01);far=(1-exp(-max(0,dist-30)*_HHaze.a*.02))*.3*(1-smoothstep(0,20,beyond));
                #endif
                o=lerp(o,_HHaze.rgb*lerp(.35,1,max(vis,max(outside,.35))),saturate(max(deep,far)));
                return half4(o,1);
            }
            ENDHLSL
        }
        Pass // 1: ease the vision grid into a smooth field
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment ease
            TEXTURE2D(_HuntVision);
            TEXTURE2D(_MainTex);float _Ease,_Fall;
            struct V{float4 c:SV_POSITION;float2 uv:TEXCOORD0;};
            V vert(float4 p:POSITION,float2 uv:TEXCOORD0)
            {
                V o;o.uv=uv;o.c=float4(uv*2-1,.5,1);
                #if UNITY_UV_STARTS_AT_TOP
                o.c.y=-o.c.y;
                #endif
                return o;
            }
            float2 cell(float2 u){float v=SAMPLE_TEXTURE2D_LOD(_HuntVision,sampler_PointClamp,u,0).r;return float2(v>.5,v>.1);}
            half4 ease(V i):SV_Target
            {
                float2 s=0;float k=0;float2 g=i.uv*256-.5,b=floor(g),f=g-b;
                for(int y=-2;y<=3;y++)for(int x=-2;x<=3;x++)
                {
                    float2 d=float2(x,y)-f;float w=exp(-dot(d,d)*.62);
                    s+=w*cell((b+float2(x,y)+.5)/256);k+=w;
                }
                s/=k;
                float2 old=SAMPLE_TEXTURE2D_LOD(_MainTex,sampler_LinearClamp,i.uv,0).rg;
                return half4(lerp(old,s,s>old?_Ease:_Fall),0,1);
            }
            ENDHLSL
        }
    }
}
