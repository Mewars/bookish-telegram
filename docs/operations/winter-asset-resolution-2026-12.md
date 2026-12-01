# Winter panorama image resolution and overlay audit (1 December 2026)

Source: approved checked-in WebP image files, not user screenshots.

| City | Current on/off image dimensions | 2K width? | 4K width? |
| --- | --- | --- | --- |
| Енисейск | 1606 × 979 | No | No |
| Лесосибирск (v2) | 1584 × 993 | No | No |
| Красноярск (v1) | 1586 × 992 | No | No |

These are stylized approved city images. The repo currently does **not** contain genuine 2560px+ or 3840px+ originals for these seasonal scenes. Changing CSS size, or simply resampling current files to 3840px, cannot restore missing details. Do not label enlarged copies as native 4K. Replacing with genuine high-quality new sources must preserve each city's landmarks and the paired 09:00/19:00 lighting, and requires separate owner visual approval before deploying.

Overlay fixes in this PR:
- Remove artificial snow ridge painted onto the virtual Енисейск clock.
- The clock is a foreground object, above falling snow.
- Tree lights never cross the foreground lamp/pole: reject obstructed bulbs and apply a matching SVG occlusion mask so radial glow does not bleed over the lantern.
- Match the Lesosibirsk overlay viewBox to its actual checked-in file dimensions.

Important: the other site images (catalog entries, events, avatars) were not audited for native resolution in this limited winter-panorama patch.
