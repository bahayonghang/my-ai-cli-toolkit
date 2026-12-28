// 涌金 · Gilt — the live h1 owns the title. Rebuild its two-channel atlas only on layout changes.
const work = {
  amount: 65, label: "反射强度", inspect: "字形",
  mask(title, width, height) {
    const sheet = document.createElement("canvas");
    sheet.width = width;
    sheet.height = height;
    const ink = sheet.getContext("2d", { alpha: false });
    const style = getComputedStyle(title);
    const text = title.textContent.trim();
    const face = size => style.fontWeight + " " + size + "px " + style.fontFamily;
    ink.font = face(100);
    const size = Math.min(width * 80 / ink.measureText(text).width, height * .64);
    ink.font = face(size);
    const box = ink.measureText(text);
    const x = (width + box.actualBoundingBoxLeft - box.actualBoundingBoxRight) / 2;
    const y = (height + box.actualBoundingBoxAscent - box.actualBoundingBoxDescent) / 2;
    ink.fillStyle = "#f00";
    ink.fillText(text, x, y); // Exact coverage in red.
    ink.globalCompositeOperation = "lighter";
    ink.filter = "blur(" + Math.max(1, size / 45) + "px)";
    ink.fillStyle = "#0f0";
    ink.fillText(text, x, y); // Smoothed relief in green.
    return sheet;
  },
  fragment: `
uniform sampler2D glyph;
void main() {
    vec2 uv = gl_FragCoord.xy/size;
    vec2 texel = 1./size;
    vec2 mask = texture(glyph,uv).rg;
    float a = mask.r;
    if (a<=0. || inspect) {
        pixel = vec4(vec3(a),a);
        return;
    }
    // Normals from the ridge of the blurred glyph. Lighting stays behind exact coverage.
    vec2 dx = vec2(texel.x*2.,0.);
    vec2 dy = vec2(0.,texel.y*2.);
    vec2 delta = vec2(texture(glyph,uv+dx).g-texture(glyph,uv-dx).g,
                      texture(glyph,uv+dy).g-texture(glyph,uv-dy).g)*.25;
    vec2 p = (uv-.5)*size/size.y;
    float t = time*.52359878;
    float phase = p.y*15.+p.x*3.+t + 2.2*sin(5.*p.x-t+.8*cos(7.*p.y+t));
    float slope = dot(delta,vec2(-.64,.77))*size.y*.105;
    float roll = sin(phase+slope+1.3*sin(p.y*12.+p.x*5.-t));
    float glint = pow(max(0.,1.-abs(roll+.22)),11.);
    vec3 base = vec3(.93,.73,.37);
    vec3 brass = mix(vec3(.69,.39,.125),vec3(1.,.905,.605),smoothstep(-.84,.48,roll));
    vec3 chrome = mix(brass,vec3(1.,.997,.904),smoothstep(.55,.9,roll)+.86*glint);
    vec3 light = mix(base,chrome,amount);
    light += vec3(.16,.23,.21)*(1.-mask.g);
    // Keep even specular peaks within the premultiplied alpha envelope.
    pixel = vec4(clamp(light,0.,1.)*a,a);
}`
};
