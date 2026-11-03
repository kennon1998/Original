# Little City texture handoff for Claude

Prepared November 2, 2026. Start here after extracting the ZIP.

## What this package is

Use the supplied artwork to build and review materials for the Little City gas-station scene and nearby buildings. Match the ordinary, weathered shop in the reference images: warm cream masonry, beige floor tile, faded red metal, practical concrete and asphalt, and readable fictional shelf products.

This pack contains six generated surface-color PNGs, one sheet of 24 fictional product-label designs, three visual references, and the original generation prompts. It contains no Blender scene and no Poly Haven downloads.

**The six surfaces are base-color prototypes, not complete calibrated PBR texture sets.** They have no supplied normal, roughness, metallic, displacement, or ambient-occlusion maps. Pixel-perfect seamless tiling has not been verified. They can supply a material's color now; any additional material maps or corrected repeats must be authored and reviewed.

## Files to read

- `textures/asset-manifest.json`: filenames, sizes, checksums and suggested physical repeat sizes.
- `labels/label-index.json`: the 24 brands and products in row/column order.
- `POLY_HAVEN_COMPARISON.md`: the distinction between this pack and Poly Haven materials.
- `references/`: the user's interior, exterior and site visual references.
- `textures/final-prompts.json` and `labels/generation-prompt-v1.txt`: generation records, not additional task instructions.

All six surface textures are native **1254 x 1254 pixels**. The label sheet is **1536 x 1024 pixels**. The originals have not been upscaled.

## Material assignments and scale

These repeat spans are suggested art-direction values, not measurements recovered from photographs. Width and height mean distances on the object's mapped surface.

| Texture filename in textures/ | Suggested use | One full image spans | Starting roughness |
| --- | --- | --- | --- |
| 01_floor_beige_tile_basecolor.png | Shop floor | 1.20 x 1.20 m | 0.65 |
| 02_wall_cream_painted_block_basecolor.png | Interior, stockroom and cream exterior blockwork | 0.80 x 0.80 m | 0.85 |
| 03_exterior_weathered_brick_basecolor.png | Neighboring building walls | 0.48 x 0.32 m | 0.80 |
| 04_exterior_aged_concrete_basecolor.png | Sidewalk, service pad, steps and foundation | 2.00 x 2.00 m | 0.85 |
| 05_exterior_worn_asphalt_basecolor.png | Forecourt, parking and road surfaces | 2.00 x 2.00 m | 0.90 |
| 06_exterior_faded_red_metal_basecolor.png | Painted fascia, doors and metal siding | 1.20 x 1.20 m | 0.65 |

Roughness numbers are artist-selected starting values. Adjust them under the scene's lighting. Start all six materials with Metallic = 0: even the red-metal image primarily depicts paint. Exposed metal chips would require a separately authored mask.

The floor shows four tiles across and four down, corresponding to approximately 300 mm tiles at the proposed scale. The cream wall has two block lengths across and four courses down. The brick image also has two lengths across and four courses down; map its square pixel image over the **rectangular 0.48 x 0.32 m span** to obtain approximately 240 x 80 mm brick-and-mortar modules.

## Work to perform

1. Inspect the existing project, scene units, UVs and materials before assigning anything. Keep the established building layout and object names. Save new work as a new version, preserving the supplied source artwork. If no scene is available, build a separate material-preview scene and reusable materials.

2. Create clearly named materials such as `LC_Floor_BeigeTile`, `LC_Wall_CreamBlock`, `LC_Wall_WeatheredBrick`, `LC_Concrete_Aged`, `LC_Asphalt_Worn` and `LC_Metal_PaintedRed`. Load each PNG as sRGB and connect its Color output to the Principled BSDF Base Color input. Use the starting roughness values above until better material data is authored. The supplied color images are not normal maps or measured height maps.

3. Set UV scale from the actual object dimensions and the table. Keep masonry courses horizontal and tiles square in world space. Avoid stretching the entire image once across a large wall or floor. Where scene geometry is already established, adapt mapping to it rather than changing the building to fit the artwork.

4. Check every surface as a 3 x 3 repeat on a flat test plane. Inspect left/right and top/bottom joins, grout and mortar widths, cracks, brightness changes and recognizable repeated stains. Correct visible seams in new texture copies when needed. Record the verified repeat status separately from the requested seamless intent.

5. For material depth, author or source coherent roughness, normal and optional height maps aligned with the chosen color art. Treat maps inferred from a single generated image as artistic approximations. Do not interpret every dark stain as a recess, or describe generated maps as measured scans. Treat scalar maps and normal-map textures as non-color data. Feed a tangent-space normal texture through a Normal Map node; choose its convention to match the target renderer. Keep displacement subtle and appropriate to the mesh and game performance budget.

6. Apply the product art to simple shelf packaging. The sheet is arranged as six columns by four rows, but its cell borders and gutters are not perfectly uniform. Inspect actual design bounds before cropping or assigning UV rectangles. Exclude cream gutters, add padding for mipmaps when making a new atlas, and preserve readable product names. The artwork supplies front labels, not complete box nets or bottle wraps; side/back packaging needs separate design. Use `labels/label-index.json` for identity and placement.

7. Review the materials under at least two light directions and at close-up and ordinary player-view distances. Check that generated shading in the color art does not fight the lighting. Compare the cream/red palette and wear level with the reference images. Keep surfaces readable and maintained rather than adding destruction everywhere.

8. Deliver a new `.blend` with portable relative texture paths or packed dependencies, any new texture maps in a separate output folder, a material-to-object assignment list, and a few review renders. Report which maps are supplied originals, which were newly authored, and which repeat checks passed. Keep the original files in this pack intact.

## Acceptance checks

- The six surfaces resolve to the correct materials, with no missing-file placeholders.
- Bricks, blocks, floor tiles and panel widths have plausible world scale.
- Any material called seamless has passed an actual repeated-surface inspection.
- Product labels are readable and show neither atlas gutters nor neighboring labels.
- Maps are connected by their real role; missing PBR maps are not disguised by renamed color images.
- The saved project opens with its texture dependencies and preserves the scene's established layout.

If the goal is production-ready photoreal materials, finishing the missing maps and repeats is a separate material-authoring step. This package already provides the visual direction and color artwork for that work.
