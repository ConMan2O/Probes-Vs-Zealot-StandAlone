// The shadow under whatever stands in the portrait. Pass 0 draws the model from above, darker the closer a part is to the floor. Pass 1 lays it softly on the floor.
Shader "Hunt/Foot"
{
    Properties { [HideInInspector]_Foot("Foot",2D)="black"{} }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        ZWrite Off Cull Off
        Pass
        {
            Tags { "LightMode"="FootPrint" }
            ZTest Always Blend One One BlendOp Max
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float4 _Ground;
            struct v2f{float4 pos:SV_POSITION;float high:TEXCOORD0;};
            v2f vert(float4 p:POSITION){v2f o;float3 w=mul(unity_ObjectToWorld,float4(p.xyz,1)).xyz;o.pos=mul(UNITY_MATRIX_VP,float4(w,1));o.high=(w.y-_Ground.x)*_Ground.y;return o;}
            float4 frag(v2f i):SV_Target{float h=max(0,i.high);return float4(exp(-h*9),exp(-h*2),0,1);}
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend Zero OneMinusSrcAlpha,One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _Foot;float _Dark;
            struct v2f{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;};
            v2f vert(float4 p:POSITION,float2 uv:TEXCOORD0){v2f o;o.pos=UnityObjectToClipPos(p.xyz);o.uv=uv;return o;}
            float4 frag(v2f i):SV_Target
            {
                float near=0,far=0;const float turn=2.39996;
                [loop]for(int k=0;k<32;k++){
                    float r=sqrt((k+.5)/32),a=k*turn;float2 d=float2(cos(a),sin(a))*r;
                    near+=tex2Dlod(_Foot,float4(i.uv+d*.016,0,1)).r;far+=tex2Dlod(_Foot,float4(i.uv+d*.085,0,3)).g;
                }
                near/=32;far/=32;
                float2 e=abs(i.uv*2-1);float rim=1-smoothstep(.8,1,max(e.x,e.y));
                // The panel blends in linear light, where a plain half shadow is hardly seen.
                float lit=(1-near*.80)*(1-far*.86);
                return float4(0,0,0,(1-pow(saturate(lit),2.2))*rim*_Dark);
            }
            ENDHLSL
        }
    }
}
