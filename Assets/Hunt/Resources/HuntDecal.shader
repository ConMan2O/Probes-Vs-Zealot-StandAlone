Shader "Hunt/Decal"
{
    // Markings projected from the depth buffer, so rings and lines hug decks and ramps with even, antialiased edges.
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" }
        Pass
        {
            Tags { "LightMode"="UniversalForwardOnly" }
            Blend One OneMinusSrcAlpha ZWrite Off ZTest Always Cull Front
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareNormalsTexture.hlsl"
            TEXTURE2D(_Sprites);SAMPLER(sampler_Sprites);
            // Placement grid. r: state of a cell, 0 none, 1 open, 2 taken, 3 good, 4 blocked. g: height of its ground.
            TEXTURE2D_FLOAT(_HuntSite);float4 _HuntSiteAt; // first cell xz, half footprint, cells
            float2 cellAt(float2 c){c-=_HuntSiteAt.xy;if(any(c<0)||any(c>=_HuntSiteAt.w))return 0;return LOAD_TEXTURE2D_LOD(_HuntSite,int2(c),0).rg;}
            half3 siteTone(float s){return s>3.5?half3(1,.13,.07):s>2.5?half3(.05,.92,.18):s>1.5?half3(.80,.60,.10):half3(.50,.60,.55);}
            // at: centre, shape. ax: axis xz, half length, half width. sz: line, amount, reach in height, clock.
            struct A{float3 p:POSITION;float4 c:COLOR;float4 at:TEXCOORD0;float4 ax:TEXCOORD1;float4 sz:TEXCOORD2;};
            struct V{float4 p:SV_POSITION;nointerpolation float4 c:COLOR;nointerpolation float4 at:TEXCOORD0;nointerpolation float4 ax:TEXCOORD1;nointerpolation float4 sz:TEXCOORD2;};
            V vert(A i){V o;o.p=TransformWorldToHClip(i.p);o.c=i.c;o.at=i.at;o.ax=i.ax;o.sz=i.sz;return o;}
            float box(float2 p,float2 b){float2 d=abs(p)-b;return length(max(d,0))+min(max(d.x,d.y),0);}
            half4 frag(V i):SV_Target
            {
                float2 s=i.p.xy/_ScaledScreenParams.xy;
                float z=SampleSceneDepth(s);
                float3 w=ComputeWorldSpacePosition(s,z,UNITY_MATRIX_I_VP);
                float up=smoothstep(.35,.6,SampleSceneNormals(s).y);
                float3 r=w-i.at.xyz;
                if(abs(r.y)>i.sz.z)discard;
                float2 f=i.ax.xy,q=float2(dot(r.xz,f),dot(r.xz,float2(-f.y,f.x)));
                if(abs(q.x)>i.ax.z+.6||abs(q.y)>i.ax.w+.6)discard;
                float px=length(w-_WorldSpaceCameraPos)*2/(abs(UNITY_MATRIX_P._m11)*_ScaledScreenParams.y);
                int k=(int)round(i.at.w);
                float R=i.ax.z,L=i.sz.x,T=i.sz.y,t=i.sz.w,d=length(q),a=0,glow=0,shade=0;
                float ang=atan2(q.y,q.x);
                #define LINE(D,W) saturate(((W)-abs(D))/px+.5)
                if(k==0){a=LINE(d-R,L*.5);glow=exp(-abs(d-R)*(5/max(L*2,.12)))*.28;}
                else if(k==1)
                {
                    // Selection: one still, thin line close around the model, on a soft dark edge that keeps it readable
                    // on every ground. T rounds the shape: 0 is a circle or capsule, 1 the footprint of a building.
                    float round=lerp(min(R,i.ax.w),min(R,i.ax.w)*.30,T);
                    float e=box(q,float2(R,i.ax.w)-round)-round;
                    a=LINE(e,L*.5);float dark=exp(-abs(e)/max(px*2.5,L*1.4))*.55;
                    return half4(i.c.rgb*a*i.c.a*up,saturate(max(a,dark))*i.c.a*up);
                }
                else if(k==2)
                {
                    float o=length(float2(max(abs(q.x)-(R-L),0),q.y));
                    float dash=smoothstep(.0,.12,abs(frac(q.x*.9-t*1.4+T)-.5)-.12);
                    a=saturate((L*.5-o)/px+.5)*lerp(.38,1,dash);glow=exp(-o*13)*.16;
                }
                else if(k==3)
                {
                    float e=box(q,(R-.05).xx)-.04;a=LINE(e+L*.5,L*.5);
                    glow=e<0?.03+.09*smoothstep(-.32,0,e):0;
                }
                else if(k==4)
                {
                    float2 u=q/R*.5+.5;if(any(abs(u-.5)>.49))discard;
                    shade=SAMPLE_TEXTURE2D_LOD(_Sprites,sampler_Sprites,(float2(2,0)+u)/4,1).a;
                    float ember=pow(shade,3)*T;shade=saturate(shade*1.5);
                    return half4(i.c.rgb*ember*up*i.c.a,shade*.82*i.c.a*up);
                }
                else if(k==5)
                {
                    // Scan: a thin rim on the exact radius and a tint that fades inwards. With T a beam sweeps round like a radar,
                    // trailing a soft wake, and everything breathes so faintly that it is felt more than seen.
                    float in1=saturate((R-d)/px+.5),turn=frac(ang/6.2832+t*.16),breath=1+.10*T*sin(t*2.4);
                    float wake=pow(turn,5),beam=exp(-(1-turn)*6.2832*d*3.2)*saturate(d/2);
                    a=LINE(d-R,L*.5)*lerp(1,.72+.5*wake,T);
                    glow=(exp(-abs(d-R)*5)*.13+in1*(.014+.06*pow(saturate(d/R),7)+T*(.075*wake*(.35+.65*saturate(d/R))+.10*beam)))*breath;
                }
                else if(k==6)
                {
                    float p=frac(ang/6.2832+.25);float on=step(1-p,T);
                    a=LINE(d-R,L*.5)*lerp(.16,1,on);glow=exp(-abs(d-R)*10)*.2*on;
                }
                else if(k==7)
                {
                    float e=box(q,float2(R,i.ax.w));float c=frac((q.x-abs(q.y)*.55)*.62-t*1.1);
                    a=saturate((.13-abs(c-.5))/px*.6+.5)*step(e,-.18)*.75;
                    a=max(a,LINE(e+.09,L*.5));glow=e<0?.07:0;
                }
                else if(k==8){float g=saturate(1-d/R);glow=g*g*(1+T);}
                else if(k==9)
                {
                    // Twin tread marks with cleats.
                    float c=abs(abs(q.y)-T);float e=(1-smoothstep(L*.5-.05,L*.5,c))*(1-smoothstep(R-.10,R,abs(q.x)));
                    shade=e*(.45+.55*smoothstep(.2,.5,abs(frac(q.x*5+.5)-.5)*2));
                    return half4(0,0,0,shade*i.c.a*up);
                }
                else if(k==10)
                {
                    float2 h=abs(q);float o=abs(h.x-h.y)*.7071;a=saturate((L*.5-o)/px+.5)*step(max(h.x,h.y),R);glow=exp(-o*10)*.15*step(d,R);
                }
                else if(k==11)
                {
                    // Weapon reach: dashed rim with a soft inner falloff.
                    float dash=smoothstep(0,.15,abs(frac(ang*round(R*2.2)/6.2832)-.5)-.13);
                    a=LINE(d-R,L*.5)*lerp(.35,1,dash);glow=saturate((R-d)/px+.5)*(.018+.16*exp((d-R)*1.6));
                }
                else if(k==12)
                {
                    float e=box(q,float2(R,i.ax.w));float along=abs(q.x)-R>abs(q.y)-i.ax.w?q.y:q.x;
                    a=LINE(e+.6,L*.5)*lerp(1,smoothstep(0,.1,abs(frac(along*.5+t*.2)-.5)-.12),T);
                    glow=e<0?.05*exp(e*.6)*T+T*.10*LINE(frac((q.x+q.y)*.35)-.5,.09):0;
                }
                else if(k==13)
                {
                    // Headlight pool, thrown forward from the rear edge.
                    float x=(q.x+R)/(2*R);float spread=lerp(.22,1.25,saturate(x))*i.ax.w*.7;
                    glow=exp(-pow(abs(q.y)/spread,2)*2.2)*smoothstep(0,.12,x)*pow(saturate(1-x),1.4)*1.5;
                }
                else if(k==16)
                {
                    float2 here=floor(w.xz),to=round(w.xz),off=abs(w.xz-to);
                    float2 own=cellAt(here);
                    if(own.x>.5&&abs(w.y-own.y)>.4)discard;
                    // Each line takes the stronger state of the two cells it parts.
                    float2 a1=cellAt(float2(to.x-1,here.y)),b1=cellAt(float2(to.x,here.y)),a2=cellAt(float2(here.x,to.y-1)),b2=cellAt(float2(here.x,to.y));
                    float sx=max(a1.x,b1.x),sz=max(a2.x,b2.x);
                    float far=max(0,length(r.xz)-_HuntSiteAt.z),fade=1-smoothstep(2,R-_HuntSiteAt.z,far);
                    #define WIDE(D,W) saturate(((W)-(D))/px+.5)*saturate((W)*2.2/px)
                    float2 st=float2(sx,sz),lit=st>2.5?1:st>1.5?.40*fade:st>.5?.17*fade:0;
                    float2 line2=float2(WIDE(off.x,.017),WIDE(off.y,.017))*lit;
                    // Small crosses where lines meet keep the grid readable when the lines get faint.
                    float2 arm=float2(WIDE(off.x,.03)*step(off.y,.17),WIDE(off.y,.03)*step(off.x,.17));
                    line2=max(line2,arm*(st>2.5?1:st>.5?.46*fade:0));
                    half3 cx=siteTone(sx)*line2.x,cz=siteTone(sz)*line2.y;half3 c=line2.x>line2.y?cx:cz;float cover=max(line2.x,line2.y);
                    float fill=own.x>3.5?.36:own.x>2.5?.17:own.x>1.5?.06*fade:0;
                    // Active cells glow a little along their edges.
                    if(own.x>2.5)fill+=.16*exp(-min(off.x,off.y)*14);
                    c=max(c,siteTone(own.x)*fill);
                    return half4(c*1.15*up*i.c.a,saturate(max(cover*.55,fill*.9))*up*i.c.a);
                }
                else if(k==15)
                {
                    // Order given: four chevrons close in on the spot.
                    float n=(frac(ang/1.5708)-.5)*1.5708;float u=d*cos(n)-R,v=abs(d*sin(n)),w=max(.09,R*.36);
                    a=LINE((u-v*.85)*.76,L*.5)*saturate((w-v)/px+.5);
                    a=max(a,saturate((.055-d)/px+.5));glow=exp(-abs(d-R)*9)*.10;
                }
                else
                {
                    // 14: wave front, crisp ahead with a thin trail behind.
                    float x=d-R,W=max(L,.03);
                    glow=x>0?exp(-pow(x/(W*.22),2)):exp(x/(W*.65))*.55+exp(x/(W*.12))*.45;glow*=.42;a=LINE(x,W*.10)*.6;
                }
                float v=(a+glow)*i.c.a*up;
                return half4(i.c.rgb*v,saturate(a*i.c.a*up*.35));
            }
            ENDHLSL
        }
    }
}
