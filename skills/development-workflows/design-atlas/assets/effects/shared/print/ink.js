// One transparent layer. Outside the brush the original image stays in charge.
const vertex = `#version 300 es
out vec2 uv;
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  uv = vec2(p.x, 1.0 - p.y);
  gl_Position = vec4(2.0 * p - 1.0, 0.0, 1.0);
}`;

const prefix = `#version 300 es
precision highp float;
in vec2 uv;
out vec4 ink;
uniform vec2 size;
uniform vec3 path[12]; // CSS x, y and normalised age (newest first)
uniform int count;
uniform float radius;
uniform float strength;
`;

export function createPainter(gl, image, shader, { lifetimeMs, radiusPx, strength }) {
  if (![lifetimeMs, radiusPx, strength].every(v => Number.isFinite(v) && v > 0)
      || lifetimeMs > 2000 || radiusPx > 256 || strength > shader.maximum) {
    throw new Error("Invalid pointer parameters");
  }
  const program = gl.createProgram();
  function attach(type, source) {
    const stage = gl.createShader(type);
    gl.shaderSource(stage, source);
    gl.compileShader(stage);
    gl.attachShader(program, stage);
    gl.deleteShader(stage);
  }
  attach(gl.VERTEX_SHADER, vertex);
  attach(gl.FRAGMENT_SHADER, prefix + shader.fragment);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    const log = gl.getProgramInfoLog(program);
    gl.deleteProgram(program);
    throw new Error(log);
  }
  gl.useProgram(program);
  const uniform = name => gl.getUniformLocation(program, name);
  const radius = uniform("radius");
  const amount = uniform("strength");
  const size = uniform("size");
  const cover = uniform("cover");
  const path = uniform("path[0]");
  const count = uniform("count");
  const samples = new Float32Array(36);
  let texture;
  if (cover !== null) {
    texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    try {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    } catch (error) {
      gl.deleteTexture(texture);
      gl.deleteProgram(program);
      throw error;
    }
  }
  return {
    draw(points, now, { width, height }) {
      const scale = Math.min(devicePixelRatio, 1.5, Math.sqrt(2000000 / (width * height)));
      const w = Math.round(width * scale);
      const h = Math.round(height * scale);
      if (gl.canvas.width !== w || gl.canvas.height !== h) {
        gl.canvas.width = w;
        gl.canvas.height = h;
        gl.viewport(0, 0, w, h);
      }
      gl.uniform2f(size, width, height);
      // On narrow prints keep the sail legible and scale refraction with the wave.
      const brush = Math.min(radiusPx, width * .22);
      gl.uniform1f(radius, brush);
      gl.uniform1f(amount, cover === null ? strength : strength * brush / radiusPx);
      if (cover !== null) {
        const ratio = width * image.naturalHeight / (height * image.naturalWidth);
        gl.uniform2f(cover, Math.min(1, ratio), Math.min(1, 1 / ratio));
      }
      let n = 0, left = width, top = height, right = 0, bottom = 0;
      for (const { x, y, time } of points) {
        if (now - time >= lifetimeMs) break;
        samples[n++] = x;
        samples[n++] = y;
        samples[n++] = (now - time) / lifetimeMs;
        left = Math.min(left, x - brush);
        top = Math.min(top, y - brush);
        right = Math.max(right, x + brush);
        bottom = Math.max(bottom, y + brush);
        if (count === null) break;
      }
      gl.uniform3fv(path, samples, 0, n);
      gl.uniform1i(count, n / 3);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.enable(gl.SCISSOR_TEST);
      gl.scissor(Math.floor(left * scale), Math.floor((height - bottom) * scale),
                 Math.ceil((right - left) * scale) + 2, Math.ceil((bottom - top) * scale) + 2);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.disable(gl.SCISSOR_TEST);
      if (gl.isContextLost() || gl.getError() !== gl.NO_ERROR) throw new Error("Draw failed");
    },
    dispose() {
      if (texture) gl.deleteTexture(texture);
      gl.deleteProgram(program);
    }
  };
}
