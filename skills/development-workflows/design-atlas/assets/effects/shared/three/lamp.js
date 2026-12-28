import * as T from "three";

// World units. The foot sits on y = 0. A fixed studio key keeps angle comparisons honest.
const vertexShader = `
varying vec3 p, n;
void main() {
  p = (modelMatrix * vec4(position, 1.)).xyz;
  n = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
}`;

const fragmentShader = `
varying vec3 p, n;
uniform float glaze;
uniform bool mask;
uniform int part;
float grain(vec2 v) {
  vec3 a = fract(vec3(v.xyx) * .1031);
  a += dot(a, a.yzx + 33.33);
  return fract((a.x + a.y) * a.z);
}
float spot(vec3 r, vec3 at, float sharpness) {
  return pow(max(dot(r, normalize(at)), 0.), sharpness);
}
vec3 floorLight(float radius) {
  float edge = smoothstep(.705, .855, radius);
  float pool = exp(-.29 * dot(p.xz, p.xz));
  float shadow = smoothstep(.65, 1.35, length((p.xz - vec2(.24,-.2)) * vec2(.95,1.13)));
  vec3 night = vec3(.00518,.01681,.03434);
  vec3 water = vec3(.07,.145,.16) * pool + vec3(.025,.05,.07) / (1. + .16 * radius);
  vec3 c = night + water * (.13 + .87 * shadow) * edge;
  c += vec3(.15,.062,.013) * pool * edge * exp(-2.*max(0., radius - .72));
  // Fine brass circles inlaid in the table. Suppress foreshortened line shimmer.
  float aa = max(fwidth(radius), .001);
  float ring = min(abs(radius - 1.04), abs(radius - 1.085));
  c += vec3(.24,.136,.06) * (1. - smoothstep(.002, .003 + aa, ring)) * .004 / (.004 + aa);
  return mix(c, night, smoothstep(3.,11.,radius));
}
vec3 surface() {
  float radius = length(p.xz);
  if (part == 0) return floorLight(radius);
  vec3 N = normalize(n);
  vec3 V = normalize(cameraPosition - p);
  vec3 R = reflect(-V, N);
  float y = p.y;
  float a = atan(p.x,p.z);
  float key = max(0., dot(N, normalize(vec3(-.65,.92,.55))));
  float rim = pow(1.-clamp(dot(N,V),0.,1.), 3.);
  float left = spot(R, vec3(-1.,.5,.6), 10.);
  float right = spot(R, vec3(.5,.25,-1.), 6.);
  float softbox = exp(-120.*pow(abs(R.x+.67),2.)) * smoothstep(-.3,.22,R.z);
  vec3 reflections = vec3(.8,.93,1.) * (right*.22 + softbox*.16 + left*.09 + .11*rim);
  float lamp = exp(-4.*distance(p, vec3(0.,1.59,0.)));
  vec3 fire = vec3(1.,.37,.06) * lamp;
  if (part == 1) {
    vec3 slip = vec3(.48,.386,.28);
    if (glaze >= 0.) {
      float swell = sin(a*5.+.8*sin(11.*y))*.046 + .025*sin(a*9.+y*8.);
      float line = y + swell;
      float phase = 210.*line;
      float stripe = smoothstep(.52,.96,cos(phase)) * (1. - smoothstep(1.,3.,fwidth(phase)));
      float tide = smoothstep(.04,.48,line) * (1.-smoothstep(.48,.91,line));
      vec3 pigment = mix(vec3(.013,.067,.25),vec3(.012,.22,.117),glaze);
      slip = pigment * (.56+1.08*tide) + vec3(.21,.57,.53)*stripe*tide;
      slip += vec3(.31,.26,.13) * (1.-smoothstep(.004,.011,abs(line-.65)));
    }
    float occlusion = smoothstep(.1,.26,y) * (1.-.6*smoothstep(.86,.99,y));
    return (slip*(.27+.86*key) + reflections + fire*.62) * (.45 + .55*occlusion);
  }
  if (part == 2) {
    // Fresnel lens. A single, spatially varying source behind the pressed rings.
    float rib = fract((y-1.08)*11.);
    float bulb = exp(-8.*abs(y-1.59)) * pow(max(0.,dot(V,N)),1.9);
    float lampCore = .26+.52*max(0.,dot(V,N)) + .32*bulb;
    float cut = 1. - .36*exp(-20.*rib) - .12*smoothstep(.64,.96,rib);
    vec3 c = mix(vec3(.75,.123,.008),vec3(1.,.81,.35),clamp(lampCore*lampCore,0.,1.));
    c = c * cut + vec3(.16,.14,.09)*exp(-55.*abs(rib-.24)) + reflections*.65;
    return min(c, vec3(.978,.855,.58));
  }
  vec3 metal = part == 3 ? vec3(.62,.342,.128) : vec3(.055,.104,.106);
  float streak = .56 * smoothstep(-.2,.35,R.y) + .83*softbox + left*1.3 + .25*right;
  float bright = .13 + .32*key + .45*rim + streak;
  vec3 c = metal*bright + reflections*.45 + fire*(part == 3 ? 1.7 : .78);
  return min(c,vec3(.96,.88,.73));
}
void main() {
  vec3 c = surface();
  c *= .955 + .09*grain(gl_FragCoord.xy);
  c = min(c, vec3(.96));
  // RGB is linear. Store inverse visibility of the lens in alpha for the optional pass.
  gl_FragColor = vec4(c, mask && part == 2 ? 0. : 1.);
  #include <colorspace_fragment>
}`;

export function makeLamp() {
  const scene = new T.Scene();
  scene.background = new T.Color(0x102334);
  const glaze = { value: -1 };
  const mask = { value: false };
  const materials = Array.from({ length: 5 }, (_, part) => new T.ShaderMaterial({
    vertexShader, fragmentShader, uniforms: { part: { value: part }, glaze, mask }
  }));
  const [floor, clay, lens, brass, enamel] = materials;
  function piece(geometry, material, x = 0, y = 0, z = 0) {
    const item = new T.Mesh(geometry, material);
    item.position.set(x, y, z);
    scene.add(item);
    return item;
  }
  function lathe(material, ...points) {
    piece(new T.LatheGeometry(points.map(([r, y]) => new T.Vector2(r, y)), 112), material);
  }
  function bead(radius, height, wire = .013, material = brass) {
    piece(new T.TorusGeometry(radius, wire, 10, 112), material, 0, height).rotation.x = Math.PI / 2;
  }
  function pin(x, y, z, r, material = brass) {
    piece(new T.SphereGeometry(r, 20, 14), material, x, y, z);
  }

  piece(new T.PlaneGeometry(160, 160), floor).rotation.x = -Math.PI / 2;
  lathe(enamel, [.67,0], [.7,.02], [.7,.09], [.67,.125], [0,.125]);
  bead(.695, .093, .027);
  lathe(clay, [.65,.11], [.71,.132], [.754,.18], [.792,.3], [.806,.45],
    [.8,.62], [.77,.77], [.715,.86], [.65,.905], [.59,.93], [.59,.98], [0,1]);
  bead(.742, .177, .018);
  lathe(enamel, [.59,.94], [.68,.957], [.717,.998], [.718,1.08], [.69,1.104], [0,1.104]);
  bead(.709, 1.006, .018);
  bead(.69, 1.096, .016);

  lathe(lens, [.52,1.1], [.558,1.144], [.577,1.225], [.59,1.555],
    [.579,1.89], [.56,2.04], [.52,2.129]);
  for (let i = 0; i < 4; i++) {
    const angle = (i + .5) * Math.PI / 2;
    const x = .651*Math.sin(angle), z = .651*Math.cos(angle);
    piece(new T.CylinderGeometry(.022,.022,1.05,12), brass, x, 1.6, z);
    for (const y of [1.127, 2.08]) pin(x, y, z, .038);
  }
  lathe(enamel, [0,2.076], [.644,2.076], [.748,2.097], [.768,2.13],
    [.746,2.17], [.66,2.261], [.508,2.332], [.284,2.388], [.24,2.444], [0,2.444]);
  bead(.755, 2.118, .023);
  bead(.738, 2.185);
  bead(.553, 2.315, .012);
  lathe(brass, [.303,2.376], [.31,2.41], [.278,2.44], [.276,2.493], [0,2.493]);
  bead(.265, 2.49, .015);
  for (let i = 0; i < 24; i++) {
    const angle = i * Math.PI / 12;
    piece(new T.CylinderGeometry(.014,.014,.044,8), enamel,
      .27*Math.cos(angle), 2.461, .27*Math.sin(angle));
  }

  piece(new T.TorusGeometry(.822,.03,14,80,Math.PI), brass, 0, 2.136);
  piece(new T.TorusGeometry(.822,.051,16,40,.79), enamel, 0, 2.136).rotation.z = (Math.PI-.79)/2;
  for (const side of [-1, 1]) {
    pin(.798*side, 2.136, 0, .086);
    pin(.798*side, 2.136, .074, .038, enamel);
  }
  // The knurled knob and its dark face are a reference on top of the changing glaze.
  for (const [z, r, d, material] of [[.811,.126,.073,brass],[.86,.093,.041,enamel]]) {
    piece(new T.CylinderGeometry(r,r,d,48), material, 0,.691,z).rotation.x = Math.PI/2;
  }
  pin(0, .744, .881, .013);
  return {
    scene, glaze, mask,
    dispose() {
      scene.children.forEach(item => item.geometry.dispose());
      materials.forEach(material => material.dispose());
    }
  };
}
