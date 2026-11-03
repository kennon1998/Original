# How this pack compares with Poly Haven

These files belong to the same broad category of surface texture images, and they can provide a Blender material's base color. **This pack is not equivalent to a complete Poly Haven PBR material.**

| Property | This Little City pack | Poly Haven's stated texture standard |
| --- | --- | --- |
| Source | AI-generated visual artwork | Photo-based material capture |
| Maps | Color PNG only | Albedo, roughness, normal, displacement, AO; metalness when applicable |
| Resolution | Six native 1254 x 1254 surface PNGs | At least 8192 x 8192 at source, without upscaling |
| Repeat | Requested during generation; exact seams still need validation | Seamless repeats, with limited one-axis exceptions |
| Physical scale | Suggested artistic scale | Recorded real-world measurements |
| Color accuracy | Visually matched to the reference palette | Calibrated color with minimal baked lighting |

Poly Haven describes its texture library as complete PBR materials made from several coordinated maps. Its technical requirements support the comparison above. [Poly Haven texture requirements](https://docs.polyhaven.com/technical-standards/textures)

## What the extra maps do

- **Base color/albedo:** the surface's color and printed appearance.
- **Roughness:** how sharp or spread out reflections are.
- **Normal:** small changes in surface direction that affect lighting.
- **Height/displacement:** a height pattern that can drive surface relief.
- **Ambient occlusion:** localized occlusion information.
- **Metalness:** which parts behave as exposed metal.

A material can still render using the supplied color image and sensible numeric shader settings. Additional maps improve how its detail responds to light. A single generated color image does not reliably reveal true height, reflectance or surface orientation, so derived maps must be treated as estimates.

The product-label sheet is packaging artwork, not a repeating architectural surface or a full PBR map set.

## Practical next step

Use this pack for the intended appearance and prototype color. Claude should check repeating edges, set world scale, create the material nodes, and author matching maps where the scene needs more realism. Upscaling alone does not restore captured physical detail or turn the artwork into a scanned PBR set.

No Poly Haven asset is included in this ZIP. Poly Haven publishes its own assets under CC0; that is separate from the provenance of the generated files here. [Poly Haven asset license](https://polyhaven.com/license)

Comparison checked November 2, 2026.
