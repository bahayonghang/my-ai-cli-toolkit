# Scenes — linked

Space, camera, ordered chapters, resources, budget and alternate reading path. Replace the example with project decisions.

Use `../DESIGN.md` tokens. Where mounted, follow `icons.md` for glyphs, `motion.md` for timing and reduced motion, and `interaction.md` for input behaviour.

## Visual contract

```json
{
  "version": 1,
  "module": "scenes",
  "items": [
    {
      "id": "tour",
      "space": "Right-handed, one metre per world unit, Y up",
      "camera": "Perspective, 45 degrees, frame the current chapter",
      "chapters": [
        "overview",
        "detail"
      ],
      "resources": [
        {
          "source": "generated",
          "parameters": [
            {
              "name": "segments",
              "type": "integer",
              "value": 12,
              "unit": "count"
            }
          ]
        }
      ],
      "budget": [
        {
          "name": "frame",
          "type": "number",
          "value": 16.7,
          "unit": "ms"
        }
      ],
      "fallback": "Read the overview and detail as HTML sections with previous and next links",
      "refs": [
        {
          "module": "effects",
          "id": "focus"
        }
      ]
    }
  ]
}
```
