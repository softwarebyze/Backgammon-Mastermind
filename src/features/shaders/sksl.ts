const NOISE = `
float hash21(float2 p) {
  p = fract(p * float2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

float valueNoise(float2 p) {
  float2 cell = floor(p);
  float2 local = fract(p);
  float2 smooth = local * local * (3.0 - 2.0 * local);
  float a = hash21(cell);
  float b = hash21(cell + float2(1.0, 0.0));
  float c = hash21(cell + float2(0.0, 1.0));
  float d = hash21(cell + float2(1.0, 1.0));
  return mix(mix(a, b, smooth.x), mix(c, d, smooth.x), smooth.y);
}

float fbm(float2 p) {
  float total = 0.0;
  float amplitude = 0.5;
  float2 point = p;
  for (int i = 0; i < 4; i++) {
    total += amplitude * valueNoise(point);
    point = point * 2.03 + float2(17.3, 9.1);
    amplitude *= 0.5;
  }
  return total;
}
`;

export const AURORA_SHADER_SOURCE = `
uniform float2 uResolution;
uniform float uTime;
uniform float3 uBg;
uniform float3 uGlowA;
uniform float3 uGlowB;
uniform float uIntensity;
${NOISE}
half4 main(float2 fragCoord) {
  float2 res = max(uResolution, float2(1.0, 1.0));
  float2 uv = fragCoord / res;
  float2 p = float2(uv.x * (res.x / res.y), uv.y) * 2.4;
  float t = uTime;
  float warp = fbm(p + float2(t * 0.05, -t * 0.04));
  float bands = fbm(p * 1.7 + float2(warp * 1.8, -warp * 1.3) + float2(-t * 0.03, t * 0.02));
  float glow = smoothstep(0.42, 0.92, bands);
  float hot = pow(glow, 2.4);
  float2 centered = uv - 0.5;
  float vignette = 1.0 - smoothstep(0.2, 0.92, length(centered * float2(1.0, 1.15)));
  float3 color = uBg;
  color = mix(color, uGlowA, glow * 0.6 * uIntensity);
  color = mix(color, uGlowB, hot * 0.9 * uIntensity);
  color *= mix(0.78, 1.0, vignette);
  return half4(color, 1.0);
}
`;

export const BOARD_WOOD_SHADER_SOURCE = `
uniform float2 uResolution;
uniform float uTime;
uniform float3 uBase;
uniform float3 uGrain;
uniform float3 uSheen;
uniform float uIntensity;
${NOISE}
half4 main(float2 fragCoord) {
  float2 res = max(uResolution, float2(1.0, 1.0));
  float2 uv = fragCoord / res;
  float aspect = res.x / res.y;
  float2 p = float2(uv.x * aspect, uv.y) * 3.0;
  float warp = fbm(p * 1.3 + float2(0.0, uTime * 0.02));
  float rings = sin((p.y * 5.0 + warp * 2.6) * 6.28318 + p.x * 1.4);
  float grain = smoothstep(-0.4, 0.9, rings);
  float3 color = mix(uBase, uGrain, grain * 0.6 * uIntensity);
  float sweep = sin((uv.x * 1.5 - uv.y * 0.9) * 2.1 - uTime * 0.3);
  float sheen = pow(max(sweep, 0.0), 10.0) * 0.1 * uIntensity;
  color = mix(color, uSheen, sheen);
  float2 centered = uv - 0.5;
  float vignette = 1.0 - smoothstep(0.12, 0.88, length(centered * float2(1.0, 1.2)));
  color *= mix(0.7, 1.0, vignette);
  return half4(color, 1.0);
}
`;
