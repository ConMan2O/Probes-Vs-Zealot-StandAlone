// Paints the armour of a Zealot in the colours of a chroma. The zone map says what is main armour, second armour, cloth and trim.
Shader "Hunt/Dye"
{
    Properties { [HideInInspector]_MainTex("Paint",2D)="black"{} [HideInInspector]_Zones("Zones",2D)="black"{} }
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
            sampler2D _MainTex,_Zones;float4 _Mid,_Dye[4];
            float3 Coat(float light,float mid,float3 dye)
            {
                // Dirt, wear and scratches stay: only what lies around the middle brightness takes the new colour.
                float r=light/max(mid,1e-4),bare=saturate((r-2.4)/4)*.6;
                return lerp(dye*pow(clamp(r,.12,2.2),.75),dye*1.6+.12,bare);
            }
            float4 frag(v2f_img i):SV_Target
            {
                float3 c=tex2D(_MainTex,i.uv).rgb,o=c;float4 z=tex2D(_Zones,i.uv);float light=dot(c,float3(.2126,.7152,.0722));
                float all=max(1,z.x+z.y+z.z+z.w);z/=all;
                o*=1-saturate(z.x+z.y+z.z+z.w);
                o+=Coat(light,_Mid.x,_Dye[0].rgb)*z.x+Coat(light,_Mid.y,_Dye[1].rgb)*z.y+Coat(light,_Mid.z,_Dye[2].rgb)*z.z+Coat(light,_Mid.w,_Dye[3].rgb)*z.w;
                return float4(saturate(o),1);
            }
            ENDHLSL
        }
    }
}
