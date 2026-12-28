// Sample just the disturbed patch. The untouched border stays transparent.
export const maximum = 16;
export const fragment = `
uniform sampler2D source;
uniform vec2 cover;
void main() {
  vec2 offset = uv * size - path[0].xy;
  float d = length(offset);
  float age = path[0].z;
  float r = d / radius;
  float envelope = (1.0 - smoothstep(.0, .43, abs(r - .17 - .77 * age)))
                 * smoothstep(.0, .08, r) * (1.0 - smoothstep(.8, 1., r)) * (1.0 - age);
  float wave = sin(46.0 * r - 35.0 * age);
  vec2 shift = offset / max(1.0, d) * wave * envelope * strength / size;
  vec2 sampleUV = .5 + (uv + shift - .5) * cover;
  vec3 water = texture(source, sampleUV).rgb;
  vec3 light = vec3(.18, .16, .11) * envelope * wave;
  ink = vec4(water + light, smoothstep(.0, .17, envelope));
}`;
