// Full-screen passes run on the game's own graphics device, after the map is drawn and before the menus and text go on top.
cbuffer P : register(b0)
{
    float4 Texel;                              // 1/width, 1/height, width, height of the map picture
    float Near, Far, Focus, Band;              // camera range; distance that is sharp; how far either side stays sharp
    float Range, MaxBlur, HazeLen, HazeMax;    // distance to full blur; blur size in pixels; haze thickness
    float4 HazeColor;
    float Glow, GlowCut, Vignette, Bright;
    float4 Tint;
};
Texture2D Color : register(t0); Texture2D<float> Depth : register(t1); Texture2D Soft : register(t2);
SamplerState Lin : register(s0); SamplerState Pt : register(s1);

void vs(uint id : SV_VertexID, out float4 p : SV_Position, out float2 uv : TEXCOORD0)
{
    uv = float2((id << 1) & 2, id & 2); p = float4(uv * float2(2, -2) + float2(-1, 1), 0, 1);
}
float Eye(float2 uv) { float d = Depth.SampleLevel(Pt, uv, 0); return Near * Far / (Near + d * (Far - Near)); }   // Unity stores 1 = near, 0 = far
float Coc(float z) { return saturate((abs(z - Focus) - Band) / Range); }

float4 bright(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target
{
    float3 c = 0; [unroll] for (int y = 0; y < 2; y++) [unroll] for (int x = 0; x < 2; x++) c += Color.SampleLevel(Lin, uv + (float2(x, y) * 2 - 1) * Texel.xy, 0).rgb;
    c *= .25; float l = max(c.r, max(c.g, c.b)); return float4(c * saturate((l - GlowCut) / max(1 - GlowCut, .01)), 1);
}
float3 Line(float2 uv, float2 d)
{
    float3 c = 0; float w = 0; [unroll] for (int i = -10; i <= 10; i++) { float g = exp(-i * i / 40.0); c += Color.SampleLevel(Lin, uv + d * i, 0).rgb * g; w += g; } return c / w;
}
float4 blurx(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target { return float4(Line(uv, float2(Texel.x * 4, 0)), 1); }
float4 blury(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target { return float4(Line(uv, float2(0, Texel.y * 4)), 1); }

float4 final(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target
{
    float z = Eye(uv), k = Coc(z) * MaxBlur; float3 c = Color.SampleLevel(Pt, uv, 0).rgb;
    if (k > .4)
    {
        float w = 1;                           // sharp things in front never smear into the blur around them
        [loop] for (int i = 0; i < 48; i++)
        {
            float r = sqrt((i + .5) / 48) * k, a = i * 2.39996; float2 q = uv + float2(cos(a), sin(a)) * r * Texel.xy;
            float zq = Eye(q), kq = Coc(zq) * MaxBlur, g = saturate(max(kq, zq > z + 4 ? k : 0) - r + 1);
            c += Color.SampleLevel(Lin, q, 0).rgb * g; w += g;
        }
        c /= w;
    }
    c = lerp(c, HazeColor.rgb, HazeMax * (1 - exp(-max(z - Focus - Band * .5, 0) / HazeLen)));
    float2 v = (uv - .5) * float2(Texel.z / Texel.w, 1); float edge = saturate(1 - Vignette * smoothstep(.25, 1.0, length(v)));
    c = c * Tint.rgb * Bright * edge + Soft.SampleLevel(Lin, uv, 0).rgb * Glow * edge;
    float n = frac(sin(dot(p.xy, float2(12.9898, 78.233))) * 43758.5453); return float4(c + (n - .5) / 255, 1);
}
