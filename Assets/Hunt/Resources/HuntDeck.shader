Shader "Hunt/Deck"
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
            struct Attributes{float3 p:POSITION;float2 uv:TEXCOORD0;float4 info:TEXCOORD1;float4 kind:TEXCOORD2;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float2 uv:TEXCOORD1;nointerpolation float4 info:TEXCOORD2;nointerpolation float4 kind:TEXCOORD3;float3 nrm:TEXCOORD4;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.uv=v.uv;o.info=v.info;o.kind=v.kind;
                o.nrm=normalize(float3(-v.info.x*.6667,1,-v.info.y*.6667));
                return o;
            }
            float band(float d,float w,float aa){return 1-smoothstep(w-aa,w+aa,abs(d));}
            float side(int m,float2 q){return min(min((m&1)?1-q.x:2,(m&2)?1-q.y:2),min((m&4)?q.x:2,(m&8)?q.y:2));}
            struct Layer{float3 c;float h;float3 n;float4 m;};
            Layer Read(float2 uv,float k,float bump)
            {
                Layer l;float4 c=SAMPLE_TEXTURE2D_ARRAY(_DeckC,sampler_DeckC,uv,k);l.c=c.rgb;l.h=c.a;
                l.n=UnpackDeck(SAMPLE_TEXTURE2D_ARRAY(_DeckN,sampler_DeckN,uv,k),bump);
                l.m=SAMPLE_TEXTURE2D_ARRAY(_DeckM,sampler_DeckM,uv,k);return l;
            }
            Layer Mix(Layer a,Layer b,float t){a.c=lerp(a.c,b.c,t);a.h=lerp(a.h,b.h,t);a.n=normalize(lerp(a.n,b.n,t));a.m=lerp(a.m,b.m,t);return a;}
            float Rise(float a,float b,float t){return saturate((t*2-1+(b-a)*.8)*3+.5);}
            #if HUNT_CALM
            // Quiet materials on a clear layout: dark living ground below, cracked stone or broad plates above, pale ramps.
            // The palette sets every brightness. Textures only add grain, so units and crystals always stand out.
            float2 cellAt(float2 c){float4 h=frac(sin(float4(dot(c,float2(127.1,311.7)),dot(c,float2(269.5,183.3)),0,0))*43758.5453);return h.xy;}
            // Distance to the nearest joint between irregular slabs.
            float Joint(float2 p,out float id)
            {
                float2 n=floor(p),f=p-n,nearest=0,to=0;float best=9;id=0;
                for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float2 g=float2(i,j),r=g+cellAt(n+g)-f;float d=dot(r,r);if(d<best){best=d;nearest=g;to=r;}}
                id=cellAt(n+nearest+7.3).x;best=9;
                for(int v=-2;v<=2;v++)for(int u=-2;u<=2;u++){float2 g=nearest+float2(u,v),r=g+cellAt(n+g)-f,k=r-to;if(dot(k,k)>1e-5)best=min(best,dot(.5*(to+r),normalize(k)));}
                return best;
            }
            float4 _HuntShop,_HuntSigns[4];
            float Lum(float3 c){return dot(c,float3(.3,.59,.11));}
            half4 frag(Varyings v):SV_Target
            {
                float2 p=v.pos.xz,q=v.uv;
                float px=max(length(ddx(p)),length(ddy(p))),aa=clamp(max(fwidth(p.x),fwidth(p.y))*.7,.002,.12);
                float4 mask=SAMPLE_TEXTURE2D(_HuntMask,sampler_HuntMask,p/256);
                float foot=mask.r*6,gate=mask.g*8;
                float4 big=Noise4(p*.021),mid=Noise4(p*.083+.37);
                bool ramp=dot(v.info.xy,v.info.xy)>.5,low=!ramp&&v.pos.y<.6;
                float zone=p.x+(big.b-.5)*9+(mid.r-.5)*3;float4 style=HuntStyle(zone);
                int layer=low?(int)style.x:4;float scale=low?6:7;
                Layer L=Read(p/scale,layer,low?.7:.55);
                float mean=max(.02,Lum(SAMPLE_TEXTURE2D_ARRAY_LOD(_DeckC,sampler_DeckC,p/scale,layer,7).rgb));
                float grain=clamp(Lum(L.c)/mean,.35,1.9);
                float3 N=L.n;float gloss=.10;
                float3 c;
                if(low)
                {
                    // Turf, sand or frost, worn to bare earth along walls and in front of ramps.
                    c=HuntGround(1,zone)*lerp(1,grain,.62)*(.84+.32*big.r);
                    float bare=saturate(smoothstep(1.5,.1,foot+mid.r*.9)*.8+smoothstep(3.2,.2,gate+mid.g*1.6)*.9);
                    Layer E=Read(p/7,5,.8);float em=max(.02,Lum(SAMPLE_TEXTURE2D_ARRAY_LOD(_DeckC,sampler_DeckC,p/7,5,7).rgb));
                    c=lerp(c,HuntGround(5,zone)*lerp(1,clamp(Lum(E.c)/em,.4,1.7),.6),bare*.85);N=normalize(lerp(N,E.n,bare));
                    // Broken paving round the shop: whole slabs near it, single ones further out, earth in between.
                    float out1=length(p-_HuntShop.xy)/max(.01,_HuntShop.z)+(big.g-.5)*.5;
                    if(_HuntShop.z>0&&out1<1.1)
                    {
                        float2 w=p+(Noise4(p*.03).xy-.5)*1.2;float id,id2;float d=Joint(w*.60,id)/.60,e=Joint(w*1.25+5.3,id2)/1.25;
                        float keep=step(id,1.16-out1*.95)*step(.42*out1,id2);
                        float slab=keep*smoothstep(.045,.075+px*.6,d)*smoothstep(.015,.035+px*.6,e+step(.5,id)*.2);
                        float3 stone=lerp(HuntGround(2,zone),HuntGround(3,zone),.38)*(.74+.40*id)*lerp(1,grain,.22)*(1+.22*(smoothstep(.06,.09,d)-smoothstep(.09,.2,d)));
                        float worn=saturate(1.15-out1)*.75;
                        c=lerp(c,HuntGround(5,zone)*lerp(1,clamp(Lum(E.c)/em,.4,1.7),.6)*.8,worn);
                        c=lerp(c,stone,slab*.92);
                    }
                    for(int s=0;s<4;s++)
                    {
                        float2 r=(p-_HuntSigns[s].xy)*float2(_HuntSigns[s].z,1);
                        if(_HuntSigns[s].z==0||abs(r.x)>3||abs(r.y)>1.35)continue;
                        float t=(r.x+abs(r.y)*.75+1.6)/1.15,k=floor(t);
                        float mark=k>=0&&k<3?band(frac(t)-.5,.21,px*.6+.02)*smoothstep(1.3,1.3-px-.03,abs(r.y)):0;
                        c=lerp(c,HuntGround(3,zone)*1.25,mark*(.40+.12*k)*smoothstep(.30,.52,mid.g+.25*(grain-.6)));
                    }
                }
                else
                {
                    // Wall tops: a paved walk along the parapet behind a pale kerb. Its corners run at 45 degrees like the wall.
                    float wall=ramp?0:mask.a,top=smoothstep(.5-px*.25-.01,.5+px*.25+.01,wall);
                    float3 base=HuntGround(ramp?3:2,zone);
                    c=base*lerp(1,grain,.42)*(.90+.2*big.r);
                    if(top>.5)
                    {
                        float2 g=p*.5+.25*floor(p.yx);float2 f=abs(frac(g)-.5);float cut2=max(f.x,f.y);
                        c*=.50*(.92+.16*cellAt(floor(g)).x)*(1-.30*smoothstep(.5-.03-px,.5,cut2));
                    }
                    else if(style.y<.5)
                    {
                        // Broad slabs with dark open joints, and a few finer cracks inside some of them.
                        float2 w=p+(Noise4(p*.09).xy-.5)*2.6+(Noise4(p*.43).xy-.5)*.35;float id,id2;
                        float d=Joint(w*.27,id)/.27,e=Joint(w*.78+3.1,id2)/.78;
                        float width=.035+.07*mid.g;
                        float crack=1-smoothstep(width*.4,width+px*.8,d);
                        float fine=(1-smoothstep(.01,.045+px*.8,e))*step(.52,id)*.55*smoothstep(.12,.03,px);
                        c*=(.90+.20*id)*(1-.62*crack)*(1-.55*fine);
                        c*=1+.13*(smoothstep(width,width+.05,d)-smoothstep(width+.05,width+.20,d)); // worn lip beside each joint
                    }
                    else
                    {
                        // Large diagonal plates with fine seams and small bolts.
                        float2 t=float2(p.x+p.y,p.x-p.y)*.7071/3.4,cell=floor(t),f=frac(t);
                        float edge=min(min(f.x,1-f.x),min(f.y,1-f.y))*3.4;
                        float seam=1-smoothstep(.02,.045+px*.8,edge),lip=smoothstep(.05,.08,edge)-smoothstep(.08,.16,edge);
                        float2 b=abs(f-.5)*3.4-1.43;float bolt=1-smoothstep(.05,.07+px*.7,length(b));
                        c*=(.93+.14*cellAt(cell).x)*(1-.62*seam)*(1+.16*lip)*(1-.35*bolt);gloss=.24;
                        // Occasional stress cracks keep the deck from looking new.
                        float2 w=p+(Noise4(p*.16).xy-.5)*2.4;float id;float d=Joint(w*.55,id)/.55;
                        c*=1-.42*(1-smoothstep(.01,.05+px*.8,d))*smoothstep(.62,.74,big.g);
                    }
                    // Kerb: one light stone edge, and the shade it throws on the deck.
                    float rise=(wall-.5);
                    c*=1+.62*band(rise-.10,.075,px*.6+.01)*(1-smoothstep(.2,.6,px));
                    c*=1-.45*smoothstep(-.22,-.01,rise)*(1-top);
                    if(ramp)
                    {
                        float run=dot(p,v.info.xy),wl=dot(p,abs(v.info.yx))-v.kind.w,half1=v.kind.y;
                        c*=1+.20*band(frac(run*.5+abs(wl)*.32)-.5,.13,aa*.5)*smoothstep(.35,.45,half1-abs(wl));
                    }
                    c*=1-.18*smoothstep(1.6,.2,foot);
                }
                // Contact shade under walls and buildings.
                int foots1=(int)round(v.info.w)&15;
                c*=1-.42*exp(-2.6*side(foots1,q));
                c*=1-.28*SAMPLE_TEXTURE2D(_HuntBlocks,sampler_HuntBlocks,p/256).r;
                float3 T=normalize(float3(1,v.info.x*.6667,0)),B=normalize(float3(0,v.info.y*.6667,1));
                float fade=lerp(.75,.35,smoothstep(.02,.10,px));N=normalize(float3(N.xy*fade,N.z));
                SurfaceData s=(SurfaceData)0;s.albedo=c;s.smoothness=gloss;s.occlusion=1;
                return HuntShade(s,v.pos,normalize(N.x*T+N.y*B+N.z*normalize(v.nrm)),v.clip);
            }
            #else
            half4 frag(Varyings v):SV_Target
            {
                float2 p=v.pos.xz,q=v.uv;
                float aa=clamp(max(fwidth(p.x),fwidth(p.y))*.7,.002,.08);
                float4 mask=SAMPLE_TEXTURE2D(_HuntMask,sampler_HuntMask,p/256);
                float foot=mask.r*6,gate=mask.g*8,brink=mask.b*6;
                float4 big=Noise4(p*.021),mid=Noise4(p*.083+.37);
                int kind=(int)round(v.kind.x);
                bool ramp=dot(v.info.xy,v.info.xy)>.5;
                SurfaceData s=(SurfaceData)0;s.occlusion=1;
                float3 glow=0;Layer L;
                if(kind==4)
                {
                    // Living ground: moss over soil over rock, worn along walls and around ramps.
                    float2 w=p+(mid.xy-.5)*.9;
                    Layer moss=Read(p/8,6,.8);
                    Layer moss2=Read(float2(p.y,-p.x)/11.3+.31,6,.8);
                    moss=Mix(moss,moss2,smoothstep(.42,.58,mid.b));
                    Layer soil=Read(w/6,5,1.15),rock=Read(p/9.5+.2,4,1.2);
                    moss.c*=_HMoss.rgb*1.9*(.72+.56*big.r);soil.c*=_HSoil.rgb*1.7*(.75+.5*mid.r);rock.c*=_HRock.rgb*1.5;
                    // Fine blades melt into their average so the turf reads as broad, quiet shapes under the units.
                    float3 even=SAMPLE_TEXTURE2D_ARRAY_LOD(_DeckC,sampler_DeckC,p/8,6,7).rgb*_HMoss.rgb*1.9;
                    moss.c=lerp(even,moss.c,.45);
                    // Cold arenas grow rime and pale lichen instead of turf.
                    float cold=smoothstep(.05,.25,_HMoss.b-_HMoss.g);float3 grey=dot(moss.c,float3(.3,.6,.1)).xxx;
                    moss.c=lerp(lerp(grey,moss.c,.26),grey*_HMoss.rgb/max(.01,dot(_HMoss.rgb,float3(.3,.6,.1)))*1.02,cold*.85)*(.42+.62*smoothstep(.25,.75,big.r*.7+big.b*.3));
                    soil.c=lerp(dot(soil.c,float3(.3,.6,.1)).xxx,soil.c,.72)*.74;rock.c=lerp(dot(rock.c,float3(.3,.6,.1)).xxx,rock.c,.75)*.80;
                    float bare=saturate(smoothstep(.55,.80,big.g+.18*(mid.g-.5))+smoothstep(2.1,.2,foot+mid.r*1.2)*.95+smoothstep(3.4,.4,gate+mid.g*1.5)*.95+_HGround.x);
                    float stone=saturate(smoothstep(.62,.8,big.b+.2*(mid.b-.5))+smoothstep(.9,.1,foot+mid.g*.7)*.55+_HGround.y);
                    L=Mix(moss,soil,Rise(moss.h,soil.h,bare));
                    L=Mix(L,rock,Rise(L.h,rock.h,stone));
                    // Standing water in hollows.
                    float wet=smoothstep(.74-_HGround.z,.92-_HGround.z,Noise4(p*.017+.61).a+.25*(1-L.h)-.1)*(1-saturate(bare*.2));
                    float damp=saturate(wet*2.2),pool=smoothstep(.55,.95,wet+(.45-L.h)*.8);
                    L.c*=lerp(1,.62,damp);L.m.a=lerp(L.m.a,.62,damp);
                    L.c=lerp(L.c,_HGround.w*float3(.02,.028,.03),pool*.7);L.m.a=lerp(L.m.a,.86,pool);
                    float2 rip=(Noise4(p*.19+_Time.y*.006).xy+Noise4(p*.23-_Time.y*.007).yx-1)*.05;
                    L.n=normalize(lerp(L.n,float3(rip,1),pool*.93));
                    L.m.r=0;L.m.b=0;
                }
                else
                {
                    L=Read(p/8,kind,1.25);
                    float seed=ramp?.5:v.kind.y;
                    float3 tint=lerp(_HDeckA.rgb,_HDeckB.rgb,saturate(v.pos.y*.25+(seed-.5)*.5));
                    L.c*=tint*1.75*(.80+.16*seed+.32*(big.r-.3));
                    float paint=saturate(L.m.b/.45)*step(L.m.b,.5);
                    L.c=lerp(L.c,_HPaint.rgb*(.55+.6*L.c.g*2),paint*.72);
                    glow+=_HGlow1.rgb*smoothstep(.56,.72,L.m.b)*(.55+.45*sin(_Time.y*.9+hash21(floor(p/2))*6.3));
                    // Rain-dulled stains and a polished sheen that breaks up reflections.
                    float stain=smoothstep(.52,.86,mid.a*.6+big.a*.5);
                    L.c*=1-.40*stain;L.m.a=saturate(L.m.a+.20*(mid.g-.5)+.22*smoothstep(.6,.8,big.a));
                    // Bevelled trim where two plating families meet.
                    float seam=side((int)round(v.kind.z),q);
                    float groove=band(seam,.022,aa);
                    float strip=band(seam-.075,.045,aa);
                    L.c=lerp(L.c,_HKit[4].rgb*.8,strip*.85);L.m.a=lerp(L.m.a,.55,strip);L.m.r=lerp(L.m.r,.8,strip);L.n=normalize(lerp(L.n,float3(0,0,1),strip*.8));
                    L.c*=1-.82*groove;L.m.g*=1-.6*groove;
                    if(ramp)
                    {
                        // One broad chevron sweep across the whole entrance, framed by lit rails.
                        float run=dot(p,v.info.xy),wl=dot(p,abs(v.info.yx))-v.kind.w,rim=v.kind.y-abs(wl);
                        float chev=frac(run*.62-abs(wl)*.42);
                        float mark=band(chev-.5,.16,aa)*smoothstep(.30,.34,rim);
                        float travel=.45+.55*pow(.5+.5*sin(run*2.1-_Time.y*2.4),2);
                        L.c=lerp(L.c,_HPaint.rgb*.8,mark*.8*smoothstep(.2,.55,mid.r+.25));
                        glow+=_HGlow2.rgb*band(rim-.20,.032,aa)*travel*1.1+_HGlow2.rgb*mark*.035*travel;
                        L.c*=1.12;
                        float step5=frac(run*2.5);L.n.xy+=v.info.xy*(band(step5-.06,.05,aa)*.8);L.c*=1-.45*band(step5-.10,.035,aa);
                    }
                    // Warning line set back from the drop.
                    float edge=side((int)round(v.info.z),q);
                    float haz=band(edge-.42,.052,aa);
                    float dash=step(.5,frac((p.x+p.y)*1.6));
                    L.c=lerp(L.c,lerp(float3(.018,.018,.02),_HPaint.rgb*.85,dash),haz*.62*smoothstep(.2,.5,mid.r+.3));
                    L.m.g*=1-.35*band(edge-.2,.12,.08);
                }
                float foots=side((int)round(v.info.w)&15,q);
                L.m.g*=1-.55*exp(-3.2*foots);L.c*=1-.30*exp(-5*foots);
                glow+=_HGlow1.rgb*L.c*.55*exp(-1.9*foots)*step(foots,1.01);
                if(v.info.w>15.5)L.c*=.78;
                // Contact shade and scuffing around structures.
                float base=SAMPLE_TEXTURE2D(_HuntBlocks,sampler_HuntBlocks,p/256).r;
                L.m.g*=1-.45*base;L.c*=1-.30*base;
                // Landing dock markings.
                float2 d=p-_DockOrigin.xy;float r=length(d);
                if(r<7&&kind!=4)
                {
                    float a=atan2(d.y,d.x),worn=.45+.55*smoothstep(.25,.55,mid.r);
                    float ring=band(r-3.15,.06,aa)+band(r-5.85,.045,aa)*step(.22,frac(a*3.8197));
                    float ticks=band(r-5.5,.17,aa)*step(.86,frac(a*7.6394));
                    float m=saturate(ring+ticks);
                    L.c=lerp(L.c,_HPaint.rgb,m*.75*worn);
                    glow+=_HGlow2.rgb*band(r-3.4,.028,aa)*step(.12,frac(a*1.9099))*.9;
                }
                float3 T=normalize(float3(1,v.info.x*.6667,0)),B=normalize(float3(0,v.info.y*.6667,1));
                float3 N=normalize(L.n.x*T+L.n.y*B+L.n.z*normalize(v.nrm));
                s.albedo=L.c;s.metallic=L.m.r*.45;s.smoothness=saturate(L.m.a);s.occlusion=L.m.g;s.emission=glow;
                return HuntShade(s,v.pos,N,v.clip);
            }
            #endif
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
            struct Attributes{float3 p:POSITION;float2 uv:TEXCOORD0;float4 info:TEXCOORD1;float4 kind:TEXCOORD2;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float2 uv:TEXCOORD1;nointerpolation float4 info:TEXCOORD2;nointerpolation float4 kind:TEXCOORD3;float3 nrm:TEXCOORD4;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.uv=v.uv;o.info=v.info;o.kind=v.kind;
                o.nrm=normalize(float3(-v.info.x*.6667,1,-v.info.y*.6667));
                return o;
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
            struct Attributes{float3 p:POSITION;float2 uv:TEXCOORD0;float4 info:TEXCOORD1;float4 kind:TEXCOORD2;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float2 uv:TEXCOORD1;nointerpolation float4 info:TEXCOORD2;nointerpolation float4 kind:TEXCOORD3;float3 nrm:TEXCOORD4;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.uv=v.uv;o.info=v.info;o.kind=v.kind;
                o.nrm=normalize(float3(-v.info.x*.6667,1,-v.info.y*.6667));
                return o;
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
            struct Attributes{float3 p:POSITION;float2 uv:TEXCOORD0;float4 info:TEXCOORD1;float4 kind:TEXCOORD2;};
            struct Varyings{float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float2 uv:TEXCOORD1;nointerpolation float4 info:TEXCOORD2;nointerpolation float4 kind:TEXCOORD3;float3 nrm:TEXCOORD4;};
            Varyings HuntVert(Attributes v)
            {
                Varyings o;o.pos=TransformObjectToWorld(v.p);o.clip=TransformWorldToHClip(o.pos);
                o.uv=v.uv;o.info=v.info;o.kind=v.kind;
                o.nrm=normalize(float3(-v.info.x*.6667,1,-v.info.y*.6667));
                return o;
            }
            #include "HuntPasses.hlsl"
            ENDHLSL
        }
    }
}
