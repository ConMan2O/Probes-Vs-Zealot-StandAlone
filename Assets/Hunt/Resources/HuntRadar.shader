// The minimap under its fog, composed at the exact pixels of the screen. Dark ground, and light where you can see.
Shader "Hunt/Radar"
{
    Properties { [HideInInspector]_MainTex("Chart",2D)="black"{} [HideInInspector]_Sight("Sight",2D)="black"{} }
    SubShader
    {
        ZWrite Off ZTest Always Cull Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex,_Sight;float4 _Sight_TexelSize;
            // Rounded steps of the grid: four taps half a cell apart.
            half2 Sight(float2 uv)
            {
                float2 e=_Sight_TexelSize.xy*.75;
                return (tex2D(_Sight,uv+e).rg+tex2D(_Sight,uv-e).rg+tex2D(_Sight,uv+float2(e.x,-e.y)).rg+tex2D(_Sight,uv+float2(-e.x,e.y)).rg)*.25;
            }
            v2f_img vert(appdata_img v){return vert_img(v);}
            half4 frag(v2f_img i):SV_Target
            {
                half4 m=tex2D(_MainTex,i.uv);half3 c=m.rgb;half2 s=Sight(i.uv);
                half now=smoothstep(.12,.88,s.r);
                half known=smoothstep(.35,.65,s.g);
                // Out of sight the ground also loses its colour, so the lit part stands out without a border.
                half l=dot(c,half3(.3,.6,.1));
                half3 night=lerp(l.xxx*half3(.9,.96,1.04),c,.72)*lerp(.60,.70,known);
                return half4(lerp(night,c*1.45,now),m.a);
            }
            ENDHLSL
        }
    }
}
