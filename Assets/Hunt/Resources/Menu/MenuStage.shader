Shader "Hunt/MenuStage"
{
    // Scenery of the title screen. Vertex colour: r surface id, g occlusion, b edge wear, a random. Textures are the shared ground layers.
    Properties { }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 4.5
        struct Attributes{float3 p:POSITION;float3 n:NORMAL;float4 c:COLOR;};
        struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float3 nrm:TEXCOORD1;float4 c:TEXCOORD2;float3 own:TEXCOORD3;};
        ENDHLSL
        Pass
        {
            Name "ForwardLit" Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #pragma vertex HuntVert
            #pragma fragment frag
            #include "MenuAir.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D_ARRAY(_DeckC);SAMPLER(sampler_DeckC);TEXTURE2D_ARRAY(_DeckN);SAMPLER(sampler_DeckN);TEXTURE2D_ARRAY(_DeckM);SAMPLER(sampler_DeckM);
            TEXTURE2D(_MMirror);SAMPLER(sampler_MMirror);
            float4x4 _MMirrorVP;float4 _MMirrorOn;
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.nrm=TransformObjectToWorldNormal(v.n);o.c=v.c;o.own=TransformObjectToWorldDir(v.p,false);return o;
            }
            static const half4 Paint[16]={ // rgb, metal
                half4(.070,.080,.092,.75),half4(.150,.168,.180,.55),half4(.260,.280,.290,.85),half4(.012,.013,.015,.2),
                half4(.085,.092,.100,0),half4(.02,.10,.12,0),half4(0,0,0,0),half4(0,0,0,0),
                half4(0,0,0,0),half4(.01,.01,.01,0),half4(.42,.110,.030,.2),half4(.115,.062,.040,.6),
                half4(.130,.142,.152,.55),half4(.35,.20,.04,.2),half4(.1,.1,.1,0),half4(.1,.1,.1,0)};
            half4 C(float2 u,float l){return SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,u,l);}
            half4 K(float2 u,float l){return SAMPLE_TEXTURE2D_ARRAY(_DeckM,sampler_DeckM,u,l);}
            half3 U(float2 u,float l,half k){half3 n=SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,u,l).xyz*2-1;n.xy*=k;return n;}
            half4 frag(Varyings v):SV_Target
            {
                int id=(int)round(v.c.r*16);
                float3 to=v.pos-_WorldSpaceCameraPos;float dist=length(to);float3 view=-to/dist;
                float3 G=normalize(v.nrm),N=G;
                float3 at=v.pos-_MOrigin.xyz;
                half4 pal=Paint[id];
                SurfaceData s=(SurfaceData)0;half wet=0;
                float rust=0;
                if(id==12)
                {
                    // floor plates: three plate families in 4 m squares, puddles by large noise
                    float2 g=at.xz;float2 cell=floor(g/4);float h=mhash(cell+3);
                    float layer=h<.62?0:h<.82?3:1;
                    float2 u=g*.125;
                    half4 c=C(u,layer),m=K(u,layer);half3 n=U(u,layer,.8);
                    half4 big=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,g*.021+.37),mid=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,g*.083);
                    half top=saturate(G.y*4-3);
                    wet=smoothstep(.47,.62,big.r*.72+mid.g*.34-(c.a-.5)*.30)*top;
                    half damp=lerp(.55,1,wet)*top;
                    s.albedo=c.rgb*pal.rgb*1.1*lerp(1,.36,damp);
                    s.albedo*=lerp(.72,1.1,h);
                    n.xy*=lerp(.9,.05,wet);
                    N=normalize(float3(n.x,n.z*sign(G.y+.0001),n.y));if(top<.5)N=G;
                    // ripples of a very light rain
                    s.metallic=lerp(.5*m.r,0,wet);s.smoothness=lerp(saturate(m.a*.62+.06),.95,wet);
                    s.occlusion=lerp(1,v.c.g,.8)*lerp(m.g,1,wet);
                }
                else if(id>=6&&id<=9)
                {
                    half beat=.9+.1*sin(_MFog.z*1.7+v.c.a*30);
                    half3 glow=id==6?half3(.10,1.45,1.70)*_MLight.x:id==7?half3(2.3,.52,.07)*_MLight.y:id==8?half3(1.5,.95,.50)*step(.25,v.c.a):0;
                    if(id==9)
                    {
                        // gate conduits: a slow pulse runs round the ring; at launch all of it burns
                        float3 r=v.pos-_MGate.xyz;float a=atan2(r.y,r.x);
                        half run=pow(.5+.5*sin(a*2-_MFog.z*.45),6)*.8+.22;
                        glow=lerp(half3(.12,1.15,1.35),half3(1.1,1.9,2.0),saturate(_MGate.w))*(run*.95+_MGate.w*3.2);
                    }
                    s.emission=glow*beat*(id==9?1:1.25);s.albedo=.02;s.smoothness=.5;s.occlusion=1;
                }
                else
                {
                    bool rock=id==4;
                    float k=rock?.055:id==5?.2:.18;
                    float3 p=(id<4||id>9)&&dist<60?v.own:v.own;
                    float layer=rock?4:8;
                    float3 w=pow(abs(G),6);w/=w.x+w.y+w.z;
                    float2 ux=p.zy*k,uy=p.xz*k,uz=p.xy*k;
                    half4 c=C(ux,layer)*w.x+C(uy,layer)*w.y+C(uz,layer)*w.z,m=K(ux,layer)*w.x+K(uy,layer)*w.y+K(uz,layer)*w.z;
                    half3 nx=U(ux,layer,1),ny=U(uy,layer,1),nz=U(uz,layer,1);
                    N=normalize(G+float3(0,nx.y,nx.x)*w.x+float3(ny.x,0,ny.y)*w.y+float3(nz.x,nz.y,0)*w.z);
                    half4 big=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,(p.xz+p.y*float2(.7,.3))*(rock?.011:.045)+v.c.a);
                    s.albedo=pal.rgb*c.rgb*(rock?3.2:4.6)*(.72+.5*v.c.a);
                    if(!rock&&id!=5)
                    {
                        // panel plating from the armour layer at building scale
                        float q=.045;half4 pc=C(p.zy*q,0)*w.x+C(p.xz*q,0)*w.y+C(p.xy*q,0)*w.z;half3 px=U(p.zy*q,0,1),py=U(p.xz*q,0,1),pz=U(p.xy*q,0,1);
                        if(id<3){N=normalize(N+(float3(0,px.y,px.x)*w.x+float3(py.x,0,py.y)*w.y+float3(pz.x,pz.y,0)*w.z)*.8*smoothstep(.05,.4,big.g));s.albedo*=lerp(.75,2.7*pc.g+.1,.55);}
                        rust=smoothstep(.52,.78,big.r)*.6;s.albedo=lerp(s.albedo,half3(.070,.036,.022)*c.g*4,rust*(id==3?0:1));
                        half wear=v.c.b*smoothstep(.2,.55,m.r*.5+big.g*.7);s.albedo=lerp(s.albedo,half3(.36,.38,.39),wear*.6);
                        s.metallic=saturate(pal.a*(.4+.4*m.r)+wear*.2)*(1-rust*.7);s.smoothness=saturate(m.a*.8+.12-rust*.25);
                    }
                    else{s.metallic=0;s.smoothness=rock?.34+.25*big.r:.86;}
                    s.occlusion=lerp(1,v.c.g,.9)*m.g;s.albedo*=lerp(.4,1,smoothstep(.05,.7,v.c.g));
                    if(id==5)
                    {
                        half f=pow(1-saturate(dot(G,view)),2);s.albedo=half3(.01,.06,.075);
                        s.emission=(half3(.006,.17,.21)*(.42+1.7*pow(v.c.a,3))*smoothstep(.0,.8,v.c.g)+half3(.05,.40,.48)*f)*(.75+.25*sin(_MFog.z*.6+v.c.a*20))*_MLight.x*2.1;
                    }
                }
                s.alpha=1;
                InputData i=(InputData)0;i.positionWS=v.pos;i.normalWS=N;i.viewDirectionWS=view;i.shadowCoord=TransformWorldToShadowCoord(v.pos);
                i.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(v.clip);i.bakedGI=max(0,SampleSH(N));i.shadowMask=1;i.preExposureMultiplier=1;
                float3 dx=ddx(N),dy=ddy(N);float vr=min(.2,.6*(dot(dx,dx)+dot(dy,dy)));float ro=1-s.smoothness;s.smoothness=1-sqrt(saturate(ro*ro+vr));
                half3 e=s.emission;half3 col=max(0,UniversalFragmentPBR(i,s).rgb-e);
                half pk=max(col.r,max(col.g,col.b)),over=max(0,pk-1.1);col*=(pk-over+over/(1+over*1.2))/max(pk,.001);
                if(id==12&&G.y>.5&&_MMirrorOn.x>0)
                {
                    // planar mirror: sharp in puddles, stretched and soft on damp steel
                    float4 h=mul(_MMirrorVP,float4(v.pos,1));float2 uv=h.xy/h.w*.5+.5;
                    float2 bend=N.xz*float2(.055,.11)*lerp(1,.35,wet)*saturate(6/dist+.25);
                    half lod=lerp(4.2,.4,wet);
                    half3 r=SAMPLE_TEXTURE2D_LOD(_MMirror,sampler_MMirror,uv+bend,lod).rgb*.5;
                    r+=SAMPLE_TEXTURE2D_LOD(_MMirror,sampler_MMirror,uv+bend-float2(0,.012*lod*.3),lod+.6).rgb*.25+SAMPLE_TEXTURE2D_LOD(_MMirror,sampler_MMirror,uv+bend+float2(0,.012*lod*.3),lod+.6).rgb*.25;
                    half F=.05+.95*pow(1-saturate(dot(lerp(N,float3(0,1,0),wet*.8),view)),4);
                    half k=F*lerp(.38*s.occlusion,.92,wet);
                    col=col*(1-k)+min(r,6)*k;
                }
                float hz=MenuHaze(v.pos,dist);
                col=lerp(col,MenuAir(-view),hz)+e*(1-hz*.86);
                return half4(col*1,1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            ZWrite On ColorMask 0
            HLSLPROGRAM
            #define HUNT_SHADOW
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            Varyings HuntVert(Attributes v){Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;o.own=0;return o;}
            #include "../HuntPasses.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex HuntVert
            #pragma fragment DepthFrag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            Varyings HuntVert(Attributes v){Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;o.own=0;return o;}
            #include "../HuntPasses.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormalsOnly" }
            ZWrite On
            HLSLPROGRAM
            #pragma vertex HuntVert
            #pragma fragment NormalFrag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            Varyings HuntVert(Attributes v){Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);o.nrm=normalize(TransformObjectToWorldNormal(v.n));o.c=v.c;o.own=0;return o;}
            #include "../HuntPasses.hlsl"
            ENDHLSL
        }
    }
}
