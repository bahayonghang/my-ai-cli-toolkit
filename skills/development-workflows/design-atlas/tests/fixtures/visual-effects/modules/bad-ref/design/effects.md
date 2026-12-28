# Effects — linked

Effect purpose, target, input, trigger, stop conditions and accessible fallback. Replace the example with project decisions.

Use `../DESIGN.md` tokens. Where mounted, follow `icons.md` for glyphs, `motion.md` for timing and reduced motion, and `interaction.md` for input behaviour.

## Visual contract

```json
{
  "version": 1,
  "module": "effects",
  "items": [
    {
      "id": "focus",
      "purpose": "Identify the active chapter control without relying on colour",
      "target": "chapter navigator",
      "trigger": "focus-visible",
      "stop": "blur, unmount or document hidden",
      "input": "keyboard",
      "fallback": "Keep the native outline and visible chapter title at all times",
      "refs": [
        {
          "module": "shaders",
          "id": "absent"
        }
      ]
    }
  ]
}
```
