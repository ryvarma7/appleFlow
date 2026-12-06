# Typography, Icons & Images

Use this guide when building typography scales, pairing system/custom fonts, implementing Dynamic Type scaling, or preparing icon and image assets.

## Typography

### Platform Font Size Floors

Go larger than the minimum if using a custom font with thin strokes or low viewing contrast:

| Context / Platform | Default Size | Minimum Size |
| :--- | :--- | :--- |
| Mobile / Tablet (handheld) | **17 pt** | **11 pt** |
| Desktop | **13 pt** | **10 pt** |
| TV / 10-foot UI | **29 pt** | **23 pt** |
| Spatial / VR/AR | **17 pt** | **12 pt** |
| Wearable / Watch | **16 pt** | **12 pt** |

### Legibility & Hierarchy

- **Safe font weights**: Favor **Regular**, **Medium**, **Semibold**, and **Bold**. Avoid **Ultralight**, **Thin**, and **Light**, especially at small sizes.
- **Limit typeface count**: Mixing too many fonts fragments hierarchy and hurts scannability. Build hierarchy primarily through weight, size, and semantic color.
- **Test in real viewing conditions**: If text feels hard to read, increase size, boost contrast (text color or subtle scrim/card behind text), or switch to a more legible face.

### System Families & Optical Traits

- **San Francisco (SF)**: Sans-serif family (`SF Pro`, `SF Compact`, `SF Mono`, `SF Arabic`, `SF Armenian`, `SF Georgian`, `SF Hebrew`, plus Rounded variants for softer UI). Supports `Condensed` and `Expanded` widths.
- **New York (NY)**: Serif family engineered to stand alone or pair cleanly with SF.
- **Variable fonts & dynamic optical sizing**: Both SF and NY ship as variable fonts spanning `Ultralight`–`Black` and smoothly interpolating optical proportions (`Text` vs `Display`) for every point size.
- **Semantic text styles**: Use platform text styles (*large title, title, subtitle, headline, body*) so size, weight, and leading scale proportionately together.
- **Symbolic traits**:
  - Add **bold** traits for extra hierarchy emphasis.
  - Use **loose leading** (extra line-height) in wide columns and long reading passages for eye tracking.
  - Use **tight leading** only in height-constrained areas (e.g., compact list rows)—**never** on blocks of **3 or more lines**.
  - Adjust **tracking** manually in static mockups if your design tool lacks automatic per-size optical tracking.

### Custom Fonts & Dynamic Text Scaling

- **Accessibility parity for custom fonts**: Wire custom fonts to user **text scaling** and **bold text** accessibility settings just like system text styles.
- **Prioritize primary content when scaling**: Users enlarge text to read core content easily—transient labels or tab titles don't always need equal magnification, and relative hierarchy must hold across sizes.
- **Scale meaningful icons**: Enlarge informative interface icons alongside text as font size grows.
- **Minimize truncation**: Let labels wrap across multiple lines and expand row/container heights rather than clipping with `...`. Never truncate inside scrollable regions unless tapping opens a full-text view.
- **Reflow layouts at large sizes**:
  - Switch horizontal inline pairs (e.g., label + trailing timestamp/badge) into a **vertical stacked layout** (primary text above secondary metadata).
  - **Reduce column counts** in multicolumn layouts.
  - Keep primary elements anchored near the top across all text sizes.

## Interface Icons (Glyphs)

Unlike rich, shaded app icons, interface icons communicate a single concept using streamlined shapes and monochrome/tinted styling.

- **Simple, universal metaphors**: Link each icon directly to its action or content; eliminate visual clutter that blurs at small sizes.
- **Visual & stroke consistency**: Match size, detail density, perspective, and **stroke weight** across custom and standard icons—and match icon stroke weight to **adjacent text** unless emphasizing one over the other.
- **Optical balance & padding**: Asymmetric shapes (e.g., download arrow, play triangle) look off-center if centered mathematically. Shift the glyph inside transparent asset padding so geometric centering equals optical centering, and adjust dimensions slightly so thin icons balance heavier ones.
- **Selected states**: Standard toolbars, tab bars, and buttons apply tint/highlight automatically; supply a separate selected glyph only when visually distinct (e.g., outline -> filled).
- **Inclusive & localized design**: Use gender-neutral human silhouettes and culturally broad metaphors. Avoid embedding text in icons; if characters are unavoidable (e.g., `B`/`I`/`U`), localize them, and provide **horizontally flipped RTL variants** for icons implying text passages or direction.
- **Avoid hardware replicas**: Specific device silhouettes age rapidly as hardware evolves.
- **Always add alt text**: Give every meaningful custom icon a concise accessibility label for screen readers.

## Images, Resolution & Formats

### Scale Factors (`pt` to `px`)

A **point (`pt`)** keeps physical visual size consistent across pixel densities:
- `@1x`: 1:1 (`1 pt = 1 px`, e.g., `10×10 px`)
- `@2x`: 2:1 (`20×20 px`)
- `@3x`: 3:1 (`30×30 px`)

Design vector/base shapes at **`@1x`** with control points snapped to whole integer coordinates so edges render razor-sharp at `@2x` and `@3x`.

### Recommended Asset Formats

| Asset Type | Recommended Format | Notes |
| :--- | :--- | :--- |
| Flat interface icons & flat scalable artwork | **PDF** or **SVG** | Scales cleanly across DPIs without multi-scale raster exports |
| Rich icons/artwork with shading, textures, or highlights | **PNG** (`@1x`, `@2x`, `@3x`) | Supply all required scale factors |
| General bitmap / raster graphics | **De-interlaced PNG** | Use **8-bit color palette** if full 24-bit color isn't needed |
| Photographs | **JPEG** (optimized) or **HEIC** | Prefer HEIC on Apple native where supported |

- **Always embed color profiles** (`sRGB` default, or 16-bit `Display P3` PNG for wide-gamut graphics) and verify image sharpness and aspect rendering on real physical devices.
