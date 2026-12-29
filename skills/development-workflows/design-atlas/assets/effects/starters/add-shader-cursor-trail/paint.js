// Sweep a tapering line through the twelve most recent points.
export const maximum = 1;
export const fragment = `
void main() {
  vec2 p = uv * size;
  float glow = 0.0;
  float thread = 0.0;
  for (int i = 0; i < count; i++) {
    vec3 a = path[i];
    vec3 b = path[max(0, i - 1)];
    vec2 v = b.xy - a.xy;
    float t = clamp(dot(p - a.xy, v) / max(dot(v, v), .001), 0.0, 1.0);
    float life = 1.0 - mix(a.z, b.z, t);
    float d = distance(p, a.xy + t * v) / (radius * (.25 + .75 * life));
    glow = max(glow, life * pow(1.0 - smoothstep(.0, 1.0, d), 2.0));
    thread = max(thread, life * (1.0 - smoothstep(.045, .14, d)));
  }
  ink = vec4(mix(vec3(1., .56, .17), vec3(1., .99, .87), thread),
             strength * min(1.0, glow * .78 + thread));
}`;
