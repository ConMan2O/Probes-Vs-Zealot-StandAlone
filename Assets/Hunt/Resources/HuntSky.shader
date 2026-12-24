Shader "Hunt/Sky"
{
    // Orbital vista: a planet far below the decks, with cloud cover, thin air on the limb and a star field.
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_HuntNoise);SAMPLER(sampler_HuntNoise);
            float4 _SkyLand,_SkyLand2,_SkySea,_SkyCloud,_SkyAir,_SkyFire,_SkyNebula,_SkySun; // sun: xyz dir
            float4 _SkyShape; // x bands, y sea level, z cloud amount, w brightness
            struct A{float4 p:POSITION;};struct V{float4 c:SV_POSITION;float3 d:TEXCOORD0;};
            V vert(A i){V o;o.c=TransformObjectToHClip(i.p.xyz);o.d=i.p.xyz;return o;}
            float4 N4(float2 u){return SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,u,0);}
            static float2 gx,gy;
            float4 NG(float2 u,float k){return SAMPLE_TEXTURE2D_GRAD(_HuntNoise,sampler_HuntNoise,u,gx*k,gy*k);}
            float hash(float3 p){p=frac(p*.3183+.1);p*=17;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}
            half4 frag(V i):SV_Target
            {
                float3 d=normalize(i.d),S=normalize(_SkySun.xyz);
                // Low orbit: the limb sits about nine degrees under the horizon, in view of the title camera.
                const float R=6000,H=75;const float K=H/430;
                float3 o=float3(_WorldSpaceCameraPos.x*.3,R+H,_WorldSpaceCameraPos.z*.3);
                float b=dot(o,d),c=dot(o,o)-R*R,q=b*b-c;
                float3 col;
                // stars and nebula
                col=0;
                for(int k=0;k<2;k++)
                {
                    float3 sd=d*(k?330:150),cell=floor(sd),fr=frac(sd)-.5;float st=hash(cell+k*7);
                    col+=smoothstep(k?.992:.9955,1,st)*exp(-dot(fr,fr)*(k?26:38))*lerp(float3(1,.82,.62),float3(.72,.86,1),hash(cell+3))*(k?1.3:3.2);
                }
                // Two warped layers of gas, lit from the sun's side, with dust lanes cut through them.
                // Whole turns of the tiling noise, so the sky closes without a seam.
                float2 nu=float2(atan2(d.z,d.x)*.31831,d.y*.62);
                float4 nw=N4(nu*.5+.1),nb=N4(nu+(nw.xy-.5)*.10),nc=N4(nu*3+(nb.yz-.5)*.07+.3),nd=N4(nu*7.5+.7);
                float gas=saturate(nb.r*.75+nc.g*.45+nd.r*.18-.52),lane=smoothstep(.42,.68,nc.b*.7+nw.b*.45);
                col+=(_SkyNebula.rgb*2.6*gas+_SkyAir.rgb*gas*gas*.9)*(1-.75*lane)*3.2+_SkyNebula.rgb*.5;col*=1.6;
                // A sister world rises on the title camera's side: a broad lit limb with a thin blue-white skin of air.
                float3 M=normalize(float3(-.957,-.262,.120));float md=acos(clamp(dot(d,M),-1,1)),mr=.272;
                float in2=smoothstep(mr+.0012,mr-.0012,md);
                if(md<mr+.12)
                {
                    float3 mx=normalize(cross(M,float3(0,1,0))),my=cross(mx,M);float2 mq=float2(dot(d,mx),dot(d,my))/sin(mr);
                    float mz=sqrt(max(0,1-dot(mq,mq)));float3 mn=mx*mq.x+my*mq.y-M*mz;
                    float2 mu=float2(atan2(mq.x,mz+.15)*.5,mq.y*.55);
                    float4 ma=N4(mu*.7+.4),mb=N4(mu*2.6+(ma.xy-.5)*.12),mc=N4(mu*7.3+.2);
                    float bandy=mq.y*4.2+(ma.r-.5)*1.3+(mb.r-.5)*.3;
                    float3 mt=lerp(_SkyLand2.rgb,_SkyCloud.rgb,.5+.5*sin(bandy*3+1.7*sin(bandy*1.4)))*(.55+.5*mb.g+.25*mc.r);
                    float ml=saturate(dot(mn,normalize(float3(.42,.80,.42)))*1.2+.05);
                    float skin=pow(1-mz,2.6);
                    col=lerp(col,mt*ml*1.5+_SkyAir.rgb*skin*ml*2.6,in2);
                    col+=_SkyAir.rgb*(1-in2)*exp(-max(0,md-mr)*38)*1.5;
                }
                float miss=sqrt(max(0,dot(o,o)-b*b)); // closest approach of the ray
                float sunside=saturate(dot(normalize(o+d*max(0,-b)),S)*.8+.45);
                float alt=max(0,miss-R);float air=(exp(-alt/9)*1.5+exp(-alt/48)*.55)*smoothstep(200,-200,b);
                // Gradients are taken before the branch, so the noise is filtered towards the limb.
                float3 P=o+d*(-b-sqrt(max(q,0)));float2 u=P.xz/(900*K)+_Time.y*float2(.0006,.0002);
                gx=clamp(ddx(u),-.2,.2);gy=clamp(ddy(u),-.2,.2);
                if(q<0||b>0)col+=_SkyAir.rgb*air*1.5*sunside;
                else
                {
                    float3 n=P/R;
                    float4 w=NG(u*.31,.31),e=NG(u+(w.xy-.5)*.05,1),g=NG(u*4.3+.2,4.3),h=NG(u*13.7+.6,13.7);
                    float land=e.r*.46+w.g*.26+g.r*.18+h.r*.10;
                    float shore=smoothstep(_SkyShape.y-.015,_SkyShape.y+.02,land);
                    float3 L=lerp(_SkyLand.rgb,_SkyLand2.rgb,saturate(g.g*.7+(land-_SkyShape.y)*1.6))*(.45+.6*g.r+.5*h.r);
                    col=lerp(_SkySea.rgb*(.8+.4*g.b),L,shore);
                    // gas giant banding
                    float by=u.y*3.1+(w.r-.5)*.9+(e.r-.5)*.35;
                    float3 band=lerp(_SkyLand.rgb,_SkyLand2.rgb,.5+.5*sin(by*5+2*sin(by*2.3)))*(.7+.6*g.r);
                    col=lerp(col,band,_SkyShape.x);
                    float lit=saturate(dot(n,S)*1.25+.12);
                    // Three decks of cloud: weather systems, cells and wisps.
                    float2 cu=u*.62+_Time.y*.0011;float4 cw=NG(cu*.45+.3,.28);cu+=(cw.xy-.5)*.035;
                    float4 cl=NG(cu,.62),cf=NG(cu*3.7+.1,2.3),ch=NG(cu*11.9+.4,7.4);
                    float body=cl.r*.44+cf.r*.28+ch.r*.14+cw.b*.22;
                    float cover=1-_SkyShape.z;
                    float cloud=smoothstep(cover-.06,cover+.26,body);
                    float2 su=cu+S.xz*.010;
                    float cast=smoothstep(cover-.06,cover+.26,NG(su,.62).r*.44+NG(su*3.7+.1,2.3).r*.28+ch.r*.14+cw.b*.22);
                    col*=1-.55*cast;
                    col=lerp(col,lerp(_SkyCloud.rgb,_SkyAir.rgb,.22)*(.55+.75*body)*(1-.45*saturate((cast-cloud)*1.5)),cloud*cloud*.85);
                    col*=lit;
                    float vein=pow(saturate(1-abs(e.g-.5)*7),3)*(.25+.9*smoothstep(.4,.7,g.r))+smoothstep(.52,.72,e.b)*.16*g.g;
                    col+=_SkyFire.rgb*vein*(1-cloud*.85)*_SkyFire.a;
                    float rim=pow(1-saturate(dot(n,-d)),2.2);
                    col=lerp(col,_SkyAir.rgb*(.25+sunside*.9),saturate(rim*.95+.20*(1-_SkyFire.a*.5)));
                }
                float sun=saturate(dot(d,S));col+=_SkyCloud.rgb*(pow(sun,900)*20+pow(sun,40)*.25)*(q<0||b>0);
                return half4(col*_SkyShape.w,1);
            }
            ENDHLSL
        }
    }
}
