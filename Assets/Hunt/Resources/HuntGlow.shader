// Gives a glow map another colour. What burned keeps its strength, only the hue is new.
Shader "Hunt/Glow"
{
    Properties { [HideInInspector]_MainTex("Glow",2D)="black"{} }
    SubShader
    {
        ZWrite Off ZTest Always Cull Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;float4 _Tone;
            half4 frag(v2f_img i):SV_Target
            {
                half3 c=tex2D(_MainTex,i.uv).rgb;
                half power=max(c.r,max(c.g,c.b));
                // The hottest part of a flame is nearly white.
                half hot=smoothstep(.12,.8,min(c.r,min(c.g,c.b)));
                return half4(lerp(_Tone.rgb,1,hot*.38)*power,1);
            }
            ENDHLSL
        }
    }
}
