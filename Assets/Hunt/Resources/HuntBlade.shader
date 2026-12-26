// The heat around a burning blade: a soft light along the edge that always faces the viewer, strongest at the tip, with slow licks of fire.
Shader "Hunt/Blade"
{
    Properties { _Tone("Tone",Color)=(1,.2,.05,1) _Power("Power",Float)=1 _Wide("Wide",Float)=.17 }
    SubShader
    {
        Tags { "Queue"="Transparent+20" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Blend One One ZWrite Off Cull Off
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _HuntNoise;float4 _Tone;float _Power,_Wide;
            struct v2f{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;};
            // The mesh is the line of the edge. uv.x is the side, -1..1, uv.y runs from the guard to the tip, a little past both.
            v2f vert(float4 p:POSITION,float3 n:NORMAL,float2 uv:TEXCOORD0)
            {
                v2f o;float3 w=mul(unity_ObjectToWorld,float4(p.xyz,1)).xyz,along=normalize(mul((float3x3)unity_ObjectToWorld,n));
                float3 eye=unity_OrthoParams.w>.5?normalize(UNITY_MATRIX_V[2].xyz):normalize(_WorldSpaceCameraPos-w);
                float3 side=cross(along,eye);float len=length(side);side/=max(len,1e-3);
                w+=side*uv.x*_Wide+eye*.03;
                o.pos=mul(UNITY_MATRIX_VP,float4(w,1));o.uv=uv;return o;
            }
            float4 frag(v2f i):SV_Target
            {
                float x=abs(i.uv.x),y=i.uv.y,t=_Time.y;
                float ends=smoothstep(-.02,.14,y)*(1-smoothstep(.985,1.10,y));
                float heat=lerp(.42,1,smoothstep(.15,.95,y));
                float lick=tex2D(_HuntNoise,float2(i.uv.x*.23+.5,y*.9-t*.22)).r*.6+tex2D(_HuntNoise,float2(i.uv.x*.5+.1,y*1.9-t*.41)).r*.4;
                float core=exp(-x*x*70),glow=exp(-x*x*9)*(.55+.75*lick),tip=exp(-pow((y-.97)*7,2))*exp(-x*x*5);
                float a=(core*(.8+1.9*smoothstep(.55,1,y))+glow*.30+tip*.7)*heat*ends*saturate((1-x)*3)*(.93+.07*sin(t*9.1+y*5));
                float3 c=lerp(_Tone.rgb,1,saturate(core*(.25+.75*smoothstep(.6,1,y))));
                return float4(c*a*_Power,0);
            }
            ENDHLSL
        }
    }
}
