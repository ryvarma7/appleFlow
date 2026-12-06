# Visual System, Color, Dark Mode & Materials

Use this guide when defining color tokens, supporting Dark Mode and Increased Contrast, styling translucent glass controls, embedding color profiles, or applying brand visuals.

## Branding Restraint

- **Defer to content**: Avoid screen space dedicated solely to logos or decorative branding unless essential for context. Keep brand identity in typography, voice, and subtle accent moments.
- **Accent color discipline**: Never flood controls with brand color. Reserve accent colors for primary actions, unread badges, or selected tabs; express brand richness inside the content layer instead.
- **Familiar components**: Customize appearance subtly while preserving standard sizing, placement, and interaction behavior.
- **Custom brand fonts**: Safe for headlines and subheadings; prefer system fonts for body and captions where small-size legibility matters most. Support Bold Text and Dynamic Text Scaling on custom fonts.
- **Launch vs. welcome screens**: Launch screens disappear too quickly to convey branding—place brand expression in a skippable welcome or onboarding view.

## Color System & Semantics

- **Never hard-code system color values**: Documented color swatches are reference-only; actual values shift across appearance modes and environment lighting.
- **Preserve semantic roles**: Define tokens by purpose (primary/secondary background hierarchy, primary–quaternary labels, links, separators) and never cross-purpose them (e.g., never use a separator token for text or a secondary label color as a background).
- **One color, one meaning**: Avoid reusing interactive/status accent colors on non-interactive text.
- **Light, Dark, and Increased Contrast**: For every custom color token, define Light, Dark, and separate Increased Contrast variants with noticeably stronger differentiation.
- **Test lighting and displays**: Evaluate colors in bright daylight (where colors look darker/muted) and dim rooms (where colors look overly saturated), across `sRGB` and `Display P3` displays.
- **Adapt to nearby artwork and translucency**: Adjust adjacent UI colors when underlying artwork shifts (e.g., switching from a light scheme in map mode to a dark scheme in satellite mode), and verify how colors appear behind or inside translucent toolbars.
- **Prefer native color pickers**: When users choose colors, use the platform's standard color picker so saved palettes and familiarity carry over.

### Inclusive & Cultural Color

- **Never rely on color alone**: Pair color indicators (errors, status, interactivity) with text labels or distinct glyph shapes for color-blind and low-vision users.
- **Ensure crisp contrast**: Prevent foreground icons and text from blending into tinted or patterned backgrounds.
- **Verify cultural meanings**: Color symbolism differs globally (e.g., red signals danger/loss in Western markets but positive stock gains in Chinese markets).

### Color Management (sRGB vs. Display P3)

- **Always embed color profiles** in image assets (`sRGB` default for broad display accuracy).
- **Use Display P3** (exported as **16-bit per channel PNG**) for photos, visual data, or status cues that benefit from wide-gamut saturation on P3 hardware.
- **Supply sRGB fallbacks when needed**: Subtle P3 gradients or near-adjacent P3 colors can clip or band on sRGB displays—export distinct sRGB and P3 assets when fidelity is critical.

## Dark Mode

- **Respect system appearance**: Never expose an in-app Light/Dark switch—users expect apps to follow system Light, Dark, and Auto transitions seamlessly. *(Rare exception: permanently dark interfaces for immersive media viewing.)*
- **Not a naive inversion**: Dark Mode pairs dimmer backgrounds with brighter foregrounds; adapt custom colors intentionally rather than mathematically inverting Light values.
- **Contrast thresholds**:
  - Minimum **4.5:1** contrast ratio between all foreground and background pairs.
  - Target **7:1** for custom color pairs, especially at small text sizes.
- **Soften bright media**: Slightly darken content images with stark white backgrounds so they don't glow harshly against dark surfaces.
- **Adaptive text & icons**:
  - Use semantic label levels (`primary`, `secondary`, `tertiary`, `quaternary`) and standard text controls for automatic vibrancy.
  - Use tinted vector symbols (`SVG`/`PDF`) that adapt automatically. If a monochrome or full-color asset disappears against one background, add subtle contrasting outlines or supply distinct Light/Dark assets.
- **Verification matrix**: Always inspect UI in Dark Mode with **Increased Contrast** and **Reduced Transparency** enabled separately and together (catching dark-on-dark regressions).

## Materials & Translucent Glass

Materials communicate depth and hierarchy by letting background color subtly bleed through.

### Translucent Control Layer (Glass)

- **Layer separation**: Glass belongs exclusively on floating **control/navigation layers** (tab bars, sidebars, toolbars) above content. Never apply control-layer glass to content backgrounds—the sole exception inside content is transient interactive controls (sliders, toggles) while active.
- **Use custom glass sparingly**: Overusing custom glass blurs visual hierarchy and distracts from content.
- **Choose the right glass variant**:
  - **Regular**: Blurs and shifts background luminosity to preserve legibility. Use over busy/varied backgrounds or whenever controls hold significant text (alerts, sidebars, popovers).
  - **Clear**: Highly translucent to keep underlying media (photos, video) visible. If underlying media is bright, place a dark dimming scrim (~**35% opacity**) behind the control for contrast; omit the scrim over already-dark media.
- **Adaptive control styling over glass**:
  - Small floating chrome (toolbars, tab bars): adapt symbols/text to dark monochrome over light content and light monochrome over dark content.
  - Larger chrome (sidebars): render more opaque to protect legibility over complex content.
  - Emphasize a primary button on glass by coloring the **button background** (not text/icons), and avoid coloring multiple control backgrounds simultaneously.
  - Over colorful artwork, keep toolbar/tab-bar labels monochromatic or choose a distinct high-contrast accent; over monochromatic content, use your brand accent.
  - Check scrollable content in its **resting state** to ensure clean contrast beneath translucent bars.

### Standard Content Materials

- Use standard blur, vibrancy, and blend effects for structural separation inside the content layer.
- Select materials by **semantic purpose**, not visual tint, because system accessibility settings (Reduced Transparency, Increased Contrast) transform their appearance.
- Pair materials with **vibrant foreground tokens** rather than muted static grays.
- **Thickness tradeoff**: Thicker (more opaque) materials give crisp legibility for fine text/icons; thinner (more translucent) materials preserve spatial context of background content.
