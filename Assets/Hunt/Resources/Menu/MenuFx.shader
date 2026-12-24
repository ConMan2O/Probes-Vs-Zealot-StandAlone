Shader "Hunt/MenuFx"
{
    // Transparent air of the title: 0 fog cards, 1 lamp halos, 2 gate surface, 3 dust and embers, 4 light shafts, 5 blink flash, 6 landing (_Power: seconds since the impact).
    // Vertices carry corner (uv.xy), size and phase (uv.zw), velocity or second size (uv2.xyz). Everything moves in the shader.
    Properties { _Mode("Mode",Float)=0 _Power("Power",Float)=1 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForwardOnly" }
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "MenuAir.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float _Mode,_Power;
            CBUFFER_END
            struct A{float3 p:POSITION;float4 c:COLOR;float4 uv:TEXCOORD0;float4 v:TEXCOORD1;};
            struct V{float4 p:SV_POSITION;float4 c:COLOR;float4 uv:TEXCOORD0;float4 w:TEXCOORD1;};
            V vert(A i)
            {
                V o;int m=(int)round(_Mode);float t=_MFog.z;float3 p=i.p,R=UNITY_MATRIX_V[0].xyz,U=UNITY_MATRIX_V[1].xyz;float2 q=i.uv.xy;o.c=i.c;
                if(m==3)
                {
                    // wraps inside its box, so the cloud of motes never runs out
                    float3 box=float3(26,8,40),from=float3(-13,-.2,-12);
                    p+=i.v.xyz*t+float3(sin(t*.7+i.uv.w*40),sin(t*.5+i.uv.w*70),cos(t*.6+i.uv.w*90))*.25*(1+i.v.w);
                    p=from+frac(p/box)*box;
                    float3 e=abs((p-from)/box-.5)*2;o.c.a*=smoothstep(1,.82,max(e.x,max(e.y,e.z)));
                    float flick=.6+.4*sin(t*(3+9*i.uv.w)+i.uv.w*100);o.c.a*=lerp(1,flick,i.v.w);
                    float3 W=p+_MOrigin.xyz;
                    float3 vel=i.v.xyz+float3(0,.001,0);float3 s=normalize(vel-dot(vel,UNITY_MATRIX_V[2].xyz)*UNITY_MATRIX_V[2].xyz),x=normalize(cross(s,UNITY_MATRIX_V[2].xyz));
                    float z=distance(W,_WorldSpaceCameraPos);o.c.a*=smoothstep(.5,1.6,z);
                    p=p+x*q.x*i.uv.z+s*q.y*i.uv.z*(1+2.2*i.v.w);
                }
                else if(m==1||m==4||m==5)
                {
                    if(m==5)p=TransformObjectToWorld(p)-_MOrigin.xyz;
                    float z=distance(p+_MOrigin.xyz,_WorldSpaceCameraPos);
                    float size=i.uv.z*(m==1?1+z*.0012:1);p+=(R*q.x+U*q.y)*size;
                    if(m==1){float h=i.uv.w;float on=i.v.x>.5?smoothstep(.86,.95,sin(t*(.9+h)+h*60)):.75+.25*sin(t*2+h*50);o.c.a*=on*(i.v.y>0?1:1);}
                }
                else if(m==6)
                {
                    // One impact: 0 smoke, 1 sparks, 2 shock ring, 3 streak of the fall, 4 glowing cracks.
                    int kind=(int)round(i.v.w);float a=_Power,k=max(0,a),h=i.uv.w,scale=length(unity_ObjectToWorld._m00_m10_m20);float3 c=TransformObjectToWorld(float3(0,0,0))-_MOrigin.xyz;
                    if(kind==0)
                    {
                        float go=(1-exp(-k*3.6))/3.6,turn=h*6.28+(h-.5)*k*1.1;float2 s=float2(q.x*cos(turn)-q.y*sin(turn),q.x*sin(turn)+q.y*cos(turn));
                        float size=i.uv.z*(.35+1.75*(1-exp(-k*2.2)))*scale;p=c+(i.p+i.v.xyz*go+float3(0,k*.16*(.4+h),0))*scale;p.y=max(p.y,size*.30);
                        p+=(R*s.x+U*s.y)*size;o.c.a*=smoothstep(0,.05,a)*pow(saturate(1-k/(1.0+.9*h)),1.4);
                    }
                    else if(kind==1)
                    {
                        float life=.45+.75*h;p=c+(i.p+i.v.xyz*k+float3(0,-5.2*k*k,0))*scale;p.y=max(p.y,.03);
                        float3 vel=i.v.xyz-float3(0,10.4*k,0),N=UNITY_MATRIX_V[2].xyz;float3 s=normalize(vel-dot(vel,N)*N+float3(0,1e-4,0)),x=normalize(cross(s,N));
                        p+=(x*q.x+s*q.y*(2+length(vel)*.55))*i.uv.z;o.c.a*=step(0,a)*pow(saturate(1-k/life),.7);
                    }
                    else if(kind==2){float g=1-exp(-k*4.2);p=c+float3(q.x,.02,q.y)*i.uv.z*(.15+g)*scale;o.c.a*=step(0,a)*pow(saturate(1-k/.75),2);}
                    else if(kind==3){float n=saturate((a+.42)/.42);p=c+R*q.x*.42*(1.3-.6*n)+float3(0,2+(q.y+1)*6.5,0);o.c.a*=step(-.42,a)*n*saturate(1-k*7);}
                    else{p=c+float3(q.x,.012,q.y)*i.uv.z*scale;o.c.a*=step(0,a)*pow(saturate(1-k/3.0),1.6);}
                }
                else if(m==0){p+=(R*q.x*i.uv.z+U*q.y*i.v.y);p.x+=sin(t*.03*(1+i.uv.w)+i.uv.w*30)*i.uv.z*.12;}
                float3 W=m==2?TransformObjectToWorld(i.p):p+_MOrigin.xyz;
                o.p=TransformWorldToHClip(W);o.uv=float4(q,i.uv.w,m==6?i.v.w:i.uv.z);o.w=float4(W,-TransformWorldToView(W).z);return o;
            }
            half4 frag(V i):SV_Target
            {
                int m=(int)round(_Mode);float2 q=i.uv.xy;float r=length(q);float t=_MFog.z;
                float3 dir=normalize(i.w.xyz-_WorldSpaceCameraPos);
                float scene=LinearEyeDepth(SampleSceneDepth(i.p.xy/_ScaledScreenParams.xy),_ZBufferParams),gap=scene-i.w.w;
                if(m==0)
                {
                    float2 u=q*float2(.17,.10)*float2(1,.8)+i.uv.z*7.3;
                    half4 a=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,u+float2(t*.0032,t*.0008)),b=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,u*2.3-float2(t*.0046,-t*.001)+a.rg*.10);
                    half n=smoothstep(.30,.86,a.r*.62+b.r*.46);
                    half o=n*smoothstep(1,.15,abs(q.x))*smoothstep(1,.05,abs(q.y))*i.c.a*_Power;
                    o*=saturate(gap/(4+i.uv.w*.08))*smoothstep(1.5,9,i.w.w);
                    half3 c=MenuAir(normalize(dir*float3(1,.4,1)))*(1.25+.7*b.g)+i.c.rgb*(.4+.6*b.g);
                    return half4(c*o,o*.85);
                }
                if(m==1)
                {
                    half hz=1-MenuHaze(i.w.xyz,i.w.w)*.8;half k=exp(-r*r*60)*2.2+exp(-r*5.5)*.20;k*=smoothstep(1,.7,r);
                    return half4(i.c.rgb*k*i.c.a*hz*_Power*saturate(gap/.6+.4),0);
                }
                if(m==2)
                {
                    // standing wave between the ring's prongs
                    float a=atan2(q.y,q.x);float spin=a/6.2832+.35*r-t*.03*(1+_MGate.w*4);
                    half n1=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,float2(spin*2,r*.45-t*.04*(1+_MGate.w*5))).r,n2=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,q*.55+float2(n1*.3,-t*.03)).g;
                    // wakes from the rim inwards; the white heart opens only when the camera is about to reach it
                    half charge=saturate(_MGate.w),veil=pow(saturate(n1*.75+n2*.5),3.2),awake=smoothstep(.12,.6,charge);
                    half edge=smoothstep(.80,1,r)*(.35+n1),fill=smoothstep(1.25-charge*1.5,1.05,r*.75+n1*.35);
                    half arms=pow(saturate(.5+.5*sin(a*5+r*7-t*(1.5+_MGate.w*3)+n1*5)),4)*(1-r);
                    half3 c=half3(.05,.52,.66)*(edge*.9+(veil*1.5+arms*.8)*fill*awake)+half3(.8,1.15,1.2)*pow(veil*fill,2.2)*1.6*awake;
                    c+=half3(1.3,2.0,2.1)*max(0,_MGate.w-1)*exp(-r*r*(9-6*saturate(_MGate.w-1.2)))*5;
                    half o=smoothstep(1.02,.97,r)*charge;
                    return half4(c*o*1.35,saturate(o*fill*awake*.80));
                }
                if(m==3)
                {
                    half k=exp(-dot(q,q)*5)*1.4*smoothstep(1,.7,max(abs(q.x),abs(q.y)));
                    return half4(i.c.rgb*k*i.c.a*_Power*saturate(gap*3),0);
                }
                if(m==4)
                {
                    float a=atan2(q.y,q.x);half n=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,float2(a*.4775,t*.006),2).r,n2=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,float2(a*1.2732+.5,.5-t*.009),1).g;
                    half k=pow(saturate(n*.75+n2*.45),4)*2.4*exp(-r*2.6)*smoothstep(1,.55,r)*smoothstep(.085,.16,r);
                    return half4(half3(.16,.44,.50)*k*(_Power+_MGate.w*2.4)*_MLight.x,0);
                }
                if(m==6)
                {
                    int kind=(int)round(i.uv.w);float a=max(0,_Power);
                    if(kind==0)
                    {
                        // Rolling smoke: eaten away by noise, lit warm from the impact below and cold from the gate behind.
                        float2 u=q*.19+i.uv.z*float2(7.3,3.9);
                        half4 n=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,u+a*.012),f=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,u*2.7-a*.02+n.rg*.12);
                        half body=n.r*.62+f.g*.38,o=smoothstep(.98,.10,r+(.55-body)*1.15);o*=i.c.a*saturate(gap*1.6)*smoothstep(.4,1.4,i.w.w);
                        half top=saturate(.5+q.y*.5+(f.b-.5)*.8);
                        half3 c=i.c.rgb*(.35+.95*top*body)+half3(1.5,.36,.07)*exp(-a*3.4)*(1-top)*1.1+half3(.02,.07,.08)*top;
                        return half4(c*o,o);
                    }
                    if(kind==1){half k=exp(-dot(q,q)*4)*smoothstep(1,.7,max(abs(q.x),abs(q.y)));return half4(i.c.rgb*k*i.c.a*saturate(gap*6+.3),0);}
                    if(kind==2){half w=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,q*.6).r;half k=exp(-abs(r-.86)*(20+w*14))+.22*smoothstep(.2,.86,r)*step(r,.86);return half4(i.c.rgb*k*i.c.a*smoothstep(1,.93,r),0);}
                    if(kind==3){half k=exp(-q.x*q.x*9)*smoothstep(1,-.7,q.y)*smoothstep(-1,-.72,q.y);return half4((i.c.rgb*k+half3(2.4,1.9,1.4)*exp(-q.x*q.x*90)*smoothstep(1,-1,q.y)*smoothstep(-1,-.72,q.y))*i.c.a,0);}
                    float ang=atan2(q.y,q.x);half jag=SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,q*1.1+3).r-.5;
                    half ray=abs(frac(ang*1.432+jag*1.5+.21*sin(ang*3))-.5)*2,fine=abs(SAMPLE_TEXTURE2D(_HuntNoise,sampler_HuntNoise,q*1.7).g-.5);
                    half crack=(smoothstep(.93+.05*r,1,ray)*smoothstep(1,.35,r+jag*.5)+smoothstep(.018,0,fine)*smoothstep(.62,.2,r)*.8)*smoothstep(.02,.12,r);
                    return half4((i.c.rgb*crack*2.4+i.c.rgb*exp(-r*r*7)*.30)*i.c.a,smoothstep(.75,.1,r)*.35*i.c.a);
                }
                half s=exp(-r*r*7)*1.6+exp(-abs(q.x)*26)*exp(-q.y*q.y*2.5)*2+exp(-abs(q.y)*60)*exp(-abs(q.x)*2.4);
                return half4(i.c.rgb*s*_Power*smoothstep(1,.6,r)*saturate(gap*2+.3),0);
            }
            ENDHLSL
        }
    }
}
