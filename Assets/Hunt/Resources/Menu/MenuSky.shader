Shader "Hunt/MenuSky"
{
    // Night sky of the title: stars, eclipse with its corona, and rendered cloud banks relit from their light masks.
    Properties { _Clouds("Clouds",2D)="black"{} }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "MenuAir.hlsl"
            TEXTURE2D(_Clouds);SAMPLER(sampler_Clouds);
            struct V{float4 p:SV_POSITION;float3 d:TEXCOORD0;};
            V vert(float3 p:POSITION){V o;o.p=TransformObjectToHClip(p);o.d=p;return o;}
            half Stars(float2 g,float k)
            {
                float2 c=floor(g),f=frac(g)-.5;float h=mhash(c);
                float2 o=(float2(mhash(c+7.1),mhash(c+3.7))-.5)*.7;
                float tw=.7+.3*sin(_MFog.z*(1+3*h)+h*80);
                return smoothstep(1-k,1,h)*exp(-dot(f-o,f-o)*190)*tw;
            }
            half4 frag(V i):SV_Target
            {
                float3 d=normalize(i.d);
                float az=atan2(d.x,d.z),el=asin(clamp(d.y,-1,1));
                half3 c=MenuAir(d);
                float2 sph=float2(az*cos(el*.6),el)*57.3;
                half4 dust=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,sph*.0085+.13,1);
                half milky=smoothstep(.35,.85,dust.r)*exp(-pow((el-.42-.28*az)/.26,2));
                c+=(half3(.010,.024,.036)+half3(.030,.012,.022)*dust.g)*milky*_MLight.x;
                half s=Stars(sph*2.6,.055)*1.0+Stars(sph*4.7+31,.07)*.42+Stars(sph*1.15+9,.03)*2.2;
                c+=half3(.75,.88,1)*s*(.5+1.1*milky)*saturate(el*5+.1);
                // eclipse
                float3 M=_MMoon.xyz,X=normalize(cross(float3(0,1,0),M)),Y=cross(M,X);
                float2 q=float2(dot(d,X),dot(d,Y))/_MMoon.w;float r=length(q),a=atan2(q.y,q.x);
                float t=_MFog.z*.012;
                half n1=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,float2(a*.31831,t),2).r,n2=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,float2(a*.9549+.3,.4-t*1.7+r*.03),1).g;
                float out_=max(0,r-1);
                half ray=.35+1.3*pow(saturate(n1*.62+n2*.55),2.4);
                half3 corona=half3(.52,.95,1.0)*(exp(-out_*9)*.80+exp(-out_*2.8)*.26*ray+exp(-out_*.8)*.045*ray);
                corona+=half3(1,.97,.9)*exp(-out_*30)*1.9;
                // a bead of sunlight breaking the limb, low on the ember side
                float bead=exp(-dot(q-float2(.76,-.65),q-float2(.76,-.65))*26);corona+=half3(1.4,1.15,.85)*bead*2.6;
                half disc=smoothstep(1.006,.994,r);
                half sea=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,q*.11+.5,1).r;
                half3 dark=half3(.0025,.0055,.0085)*(1+sea)+half3(.012,.04,.048)*pow(saturate(r),7);
                half front=step(0,dot(d,M));
                c=lerp(c+corona*(.75+.9*_MGate.w)*front*_MLight.x,dark,disc*front);
                // clouds
                float2 uv=float2(az/2.7925+.5,(el+.13963)/1.0472);
                float2 w=SAMPLE_TEXTURE2D_LOD(_HuntNoise,sampler_HuntNoise,uv*float2(2.1,.9)+float2(_MFog.z*.0011,0),2).rg-.5;
                uv+=w*.0045;uv.x+=sin(_MFog.z*.011)*.012;
                half4 k=SAMPLE_TEXTURE2D(_Clouds,sampler_Clouds,saturate(uv));k.rgb*=k.rgb;
                half edge=smoothstep(0,.05,uv.x)*smoothstep(1,.95,uv.x)*smoothstep(.0,.03,uv.y)*smoothstep(1,.85,uv.y);k*=edge;
                float m=saturate(dot(d,M));
                half3 lit=half3(.120,.285,.330)*k.r*(.24+1.35*pow(m,10)+.9*_MGate.w*pow(m,6))*_MLight.x;
                lit+=half3(1.05,.27,.045)*k.g*1.7*_MLight.y;
                lit+=half3(.55,.80,1.05)*k.b*(_MLight.z*smoothstep(.15,-.15,az)+_MLight.w*smoothstep(-.15,.15,az))*1.3;
                half cover=saturate(k.a*1.05);
                c=lerp(c,MenuAir(d)*.75,cover*.94)+lit;
                // everything sinks into the haze at the horizon
                float hz=exp(-max(0,d.y+.01)*16);if(d.y<0)hz=1;
                c=lerp(c,MenuAir(d),hz*.72);
                return half4(max(0,c),1);
            }
            ENDHLSL
        }
    }
}
