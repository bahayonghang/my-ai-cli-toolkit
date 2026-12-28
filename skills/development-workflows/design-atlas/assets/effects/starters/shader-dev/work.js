// 落日声谱 · Vesper — edit the fragment directly, then reload index.html.
const work = {
  amount: 54, label: "山势", inspect: "坐标",
  fragment: `
float grain(vec2 p) {
    vec3 h = fract(p.xyx * vec3(.1031,.0919,.1237));
    h += dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}

void main() {
    vec2 p = (gl_FragCoord.xy-.5*size)/size.y;
    vec2 uv = gl_FragCoord.xy/size;
    if (inspect) {
        pixel = vec4(uv,.25,1.);
        return;
    }
    // One unit is the short edge at landscape sizes. Keep the sun in frame.
    float t = time * .52359878;
    float x = p.x;
    float y = p.y;
    float aa = 1.5/size.y;
    float sun = length(p - vec2(.105,.126));
    float n = grain(gl_FragCoord.xy);
    vec3 gold = vec3(1.,.74,.41);
    vec3 sky = mix(vec3(.95,.35,.19),vec3(.023,.076,.203),
                   smoothstep(-.10,.42,y+.21*abs(x)));
    sky += vec3(.65,.24,.07) * exp(-5.1*sun);
    // Sparse star field and copper orbit lines dissolve into dusk.
    sky += .58*step(.998,n)*smoothstep(.09,.42,y);
    float radius = floor(sun*11.)/11.;
    sky += .19*gold * (1.-smoothstep(0.,aa, sun-radius))*exp(-2.3*sun);
    vec3 disc = mix(vec3(1.,.46,.16),vec3(1.,.985,.78),smoothstep(-.08,.31,y));
    sky = mix(sky,disc,1.-smoothstep(.176,.176+aa,sun));

    vec3 paint = sky;
    // Layer engraved folds from back to front. A separate phase retards each crest.
    for (int i=0; i<7; i++) {
        float k = float(i);
        float u = x*4.3 + k*.55;
        float wave = sin(u+t+k) + .44*cos(2.1*u-.9*k-t) + .21*sin(3.2*u+t);
        float valley = smoothstep(.0,1.15,abs(x-.10));
        float crest = -.034-.064*k + valley*(.23-.017*k) + amount*.095*wave;
        float depth = crest-y;
        float fade = exp(-13.*max(0.,depth));
        vec3 shade = mix(vec3(.022,.082,.165),vec3(.061,.157,.291),fade);
        float rim = exp(-36.*abs(depth));
        float reflection = exp(-3.8*abs(x-.10+.085*sin(k+t)));
        vec3 light = mix(vec3(.08,.46,.65),gold,reflection);
        float line = abs(fract(depth*(92.-6.*k)+.5)-.5);
        float ink = 1.-smoothstep(.035,.035+max(.0001,fwidth(line)),line);
        vec3 ridge = shade + light*(.68*rim+ink*fade*.78);
        ridge += vec3(.91,.22,.065)*reflection*fade*(1.-k/8.);
        paint = mix(paint,ridge,smoothstep(-aa,0.,depth));
    }
    pixel = vec4(paint+.036*(n-.5),1.);
}`
};
