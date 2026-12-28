# Shaders — linked

Rendering backend, parameters, texture provenance, colour output and failure handling. Replace the example with project decisions.

Use `../DESIGN.md` tokens. Where mounted, follow `icons.md` for glyphs, `motion.md` for timing and reduced motion, and `interaction.md` for input behaviour.

## Visual contract

```json
{
  "version": 1,
  "module": "shaders",
  "items": [
    {
      "id": "edge",
      "backend": "WebGL 2",
      "parameters": [
        {
          "name": "width",
          "type": "number",
          "value": 2,
          "unit": "px"
        }
      ],
      "textures": [
        {
          "source": "generated",
          "parameters": [
            {
              "name": "seed",
              "type": "integer",
              "value": 7,
              "unit": "unitless"
            }
          ]
        }
      ],
      "output": "Convert linear RGB to sRGB once at the canvas boundary",
      "fallback": "Skip the edge pass on compile failure or context loss and keep the CSS outline",
      "refs": [
        {
          "module": "scenes",
          "id": "tour"
        }
      ]
    }
  ]
}
```
