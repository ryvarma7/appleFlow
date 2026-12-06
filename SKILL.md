---
name: apple-flow
description: Applies Apple Human Interface Guidelines (HIG) when designing, building, or auditing UI across Apple native (SwiftUI, UIKit, AppKit) and web or cross-platform stacks (React, Tailwind, Flutter). Use when creating or reviewing screens, components, navigation, sheets, alerts, buttons, progress indicators, onboarding, or empty states; configuring color tokens, Dark Mode, Increased Contrast, Display P3, translucent glass materials, icons, images, or typography (SF/NY, Dynamic Type); writing UX copy, error messages, or Info.plist permission strings; or auditing 44pt hit targets, 4.5:1 contrast, reduced motion, and accessibility—including requests for an "Apple-like", "iOS/macOS feel", or clean native polish.
allowed-tools: Read, Grep, Glob
---

# Apple Flow (Apple HIG)

Design, build, and audit interfaces that feel clear, humane, responsive, and native across Apple platforms and cross-platform or web stacks.

## Quick Start & Workflows

Load **only** the reference file(s) needed for the active task:

### 1. Design or Build UI (Default)
1. Load the matching reference file(s) from the Reference Map below.
2. Map HIG primitives to the repo's stack using the Cross-Platform Translation Map.
3. **Verify & iterate**: **Execute** `scripts/hig_audit.py` on created or modified UI files (do not read the script source into context) and verify every item in the Universal Invariants & Pre-Delivery Gate. Fix any issues and re-run until clean.

### 2. Audit Existing UI Code
1. **Execute** (do not read into context) the zero-dependency pre-scanner first to catch mechanical issues cheaply before opening files (`<skill-dir>` is the folder containing this `SKILL.md`; requires Python 3.8+ standard library only):
   - macOS / Linux: `python3 "<skill-dir>/scripts/hig_audit.py" <target-path>`
   - Windows: `python "<skill-dir>/scripts/hig_audit.py" <target-path>`
   - Options: `--json` for structured output, `--max-findings N` (default `100`), `--fail-on Critical|Major|Polish` for non-zero exit gating.
2. Read **only** the reference file(s) covering the audited components.
3. Perform semantic review for hierarchy, feedback, copy, and adaptability.
4. Report issues ranked by severity (`Critical` / `Major` / `Polish`) with `file:line` citations and concrete fixes. **Ask for user confirmation before editing existing code or `Info.plist` strings** unless the user explicitly asked for fixes.
5. When applying fixes, re-run `hig_audit.py` and re-check the Pre-Delivery Gate to confirm zero regressions.

### 3. Write UX Copy, Permissions, or Onboarding
Read [references/privacy-copy-and-flows.md](references/privacy-copy-and-flows.md) for active-voice copy, casing rules, error recovery, skippable onboarding, and actionable empty states.

### 4. Design Tokens & Asset Setup
Read [references/visual-and-materials.md](references/visual-and-materials.md) and [references/typography-and-media.md](references/typography-and-media.md) for Light, Dark, and **Increased Contrast** tokens, type scales, `sRGB`/`Display P3` profiles, and vector/raster asset targets.

## Reference Map (Load On Demand)

| Task Focus | Reference File | Contents |
| :--- | :--- | :--- |
| Colors, Dark Mode, Glass/Materials, Brand | [references/visual-and-materials.md](references/visual-and-materials.md) | Semantic colors, color-blindness/culture, `sRGB`/`Display P3`, Dark Mode contrast & softening, Regular/Clear translucent glass, branding restraint |
| Fonts, Dynamic Type, Icons, Images | [references/typography-and-media.md](references/typography-and-media.md) | Platform size floors, SF/NY variable fonts, optical sizing/leading, Dynamic Type layout reflow, glyph craft, `@1x`/`@2x`/`@3x`, file formats |
| Layout, Nav, Modals, Buttons, Progress, Motion | [references/layout-and-components.md](references/layout-and-components.md) | Visual hierarchy, size classes, safe areas, RTL, hierarchical/flat/content nav, search, sheets/alerts, buttons, progress rules, motion |
| Privacy, Auth, UX Copy, Onboarding, Empty States | [references/privacy-copy-and-flows.md](references/privacy-copy-and-flows.md) | Just-in-time permissions, purpose string syntax, pre-alert screens, passkeys/2FA/keychain, voice/tone/casing, onboarding, empty states |

## Cross-Platform Translation Map

| HIG Concept | Apple Native (`SwiftUI` / `UIKit` / `AppKit`) | Web & Cross-Platform (`CSS` / `React` / `Tailwind` / `RN` / `Flutter`) |
| :--- | :--- | :--- |
| Hit Target `44×44 pt` | `.frame(minWidth: 44, minHeight: 44)` / `.contentShape(Rectangle())` | `min-w-[44px] min-h-[44px]` (`44×44px`), `SizedBox(width: 44, height: 44)`, `hitSlop` |
| Semantic Colors & Dark Mode | `Color.primary`, `.secondary`, `Color(.systemBackground)`, Asset Catalog | CSS variables in `:root` + `@media (prefers-color-scheme: dark)` + `(prefers-contrast: more)` |
| Translucent Control Layer | `.glassEffect()` / `.ultraThinMaterial`, `.regularMaterial` | `backdrop-filter: blur(...) saturate(...)` + `@media (prefers-reduced-transparency: reduce)` fallback |
| Dynamic Type / Text Scaling | Dynamic Type styles (`.body`, `.headline`), `@ScaledMetric` | `rem` / fluid `clamp()`, relative line-height, stack horizontal rows at larger sizes |
| Safe Areas & Size Classes | `.safeAreaInset`, `@Environment(\.horizontalSizeClass)` | `env(safe-area-inset-*)` + `viewport-fit=cover`; `SafeArea` (Flutter); `tab bar` -> `sidebar` breakpoints |
| Reduced Motion | `@Environment(\.accessibilityReduceMotion)` | `@media (prefers-reduced-motion: reduce)`, `motion-safe:`, `AccessibilityInfo.isReduceMotionEnabled` |
| Assistive Semantics | `.accessibilityLabel()`, `.accessibilityHint()`, `FocusState` | Native `<button>`/`<nav>`, `aria-label`, `:focus-visible`, `Semantics` / `accessibilityRole` |
| Secure Credentials | Keychain Services, Secure Enclave, `ASAuthorization` (Passkeys) | WebAuthn Passkeys + MFA; encrypted platform storage (`expo-secure-store` / Keychain), never plaintext |

## Examples

### Example 1: Fixing Permission Copy, Destructive Alert & Hit Target
- **Input**:
  - `NSMicrophoneUsageDescription`: `"Microphone access is needed for a better experience."`
  - Delete modal with `<button className="w-8 h-8">OK</button>` and `<span>Loading...</span>`
- **Output**:
  - `NSMicrophoneUsageDescription`: `"The app records during the night to detect snoring sounds."` (active voice, sentence case, specific benefit, ends with `.`)
  - `<button type="button" className="min-w-[44px] min-h-[44px] text-red-600">Delete Recording</button>` paired with `"Cancel"` and `"Syncing 12 recordings..."`

### Example 2: Audit Report Format
- **Input**: Pre-scanner findings + semantic check on `Controls.swift`
- **Output**:
  ```markdown
  ### Major
  - `Controls.swift:18` (`touch-target-small`): Icon button is `32×32 pt`, below the `44×44 pt` minimum hit region.
    **Fix:** Chain `.frame(minWidth: 44, minHeight: 44).contentShape(Rectangle())` on the `Button`.

  ### Polish
  - `Controls.swift:42` (`vague-progress-copy`): `"Loading..."` gives no task context.
    **Fix:** Replace with `"Loading recent projects..."` and upgrade to a determinate `ProgressView(value:)` once total count is known.
  ```

## Core Design Principles (Trade-Off Lens)

When constraints conflict, weigh trade-offs against these eight pillars:

1. **Purpose** — Solve a real user goal cleanly; prioritize core workflows over feature sprawl.
2. **Agency** — Get users straight to content, keep guided flows skippable, and make actions reversible (undo, cancel, drafts).
3. **Responsibility** — Earn trust via transparency, minimal data collection, on-device processing where feasible, and strong protection.
4. **Familiarity** — Build on real-world metaphors and standard patterns; keep visuals, controls, and feedback consistent.
5. **Flexibility** — Design inclusively across abilities, size classes, inputs (touch, pointer, keyboard, voice, remote), and locales (LTR/RTL).
6. **Simplicity** — Keep only what earns its place (utility over sterile minimalism), write concise labels, and clarify hierarchy.
7. **Craft** — Sweat visual, motion, audio, and copy details; test on real hardware.
8. **Delight** — Evoke the right emotion without letting decoration obstruct the user's task.

## Universal Invariants & Pre-Delivery Gate

Verify every deliverable against these non-negotiable rules before finishing:

- [ ] **Touch & Assistive Tech**: Interactive hit regions are `>= 44×44 pt` (`44×44 px` web) with clear spacing across touch, pointer, keyboard, and remote; every control and meaningful image has explicit states (`default`/`hover-focus`/`pressed`/`disabled`), accessibility labels/roles, and logical focus order.
- [ ] **Color & Appearance**: Foreground/background contrast is `>= 4.5:1` (`>= 7:1` target for custom small text) across Light, Dark, and **Increased Contrast**; semantic color roles stay consistent; color/motion are never the sole signal; system appearance is respected with no in-app Light/Dark toggle (rare exception: permanently dark immersive media).
- [ ] **Typography Floors (Default / Min)**: Mobile/Tablet `17 / 11 pt` · Desktop `13 / 10 pt` · TV `29 / 23 pt` · Spatial `17 / 12 pt` · Watch `16 / 12 pt`. Weights stay `Regular`–`Bold` (avoid `Ultralight`/`Thin`/`Light`); labels wrap cleanly without clipping under Dynamic Type / text scaling.
- [ ] **Glass & Layout**: Translucent glass stays on floating **control layers** (**Regular** for text-heavy chrome; **Clear** + ~35% dark dim over bright media) and out of content backgrounds (except active sliders/toggles); safe areas and bottom-edge resize clearances hold across compact/regular widths.
- [ ] **Navigation, Modality & Progress**: Nav depth stays shallow and adapts (`tab bar` <-> `sidebar`); modals never stack, dismiss safely (*Cancel*/*Close*/*Done*), and guard unsaved work; alerts serve critical/irreversible actions using explicit verbs (never *"OK"*/*"Yes"*); progress stays **determinate** where measurable and never switches circular <-> bar.
- [ ] **Privacy, Copy & Onboarding**: Permissions trigger just-in-time with active, sentence-case, `.`-ending purpose strings; buttons/menus use **Title Case** (1–3 verb words) while descriptions/errors use **Sentence case** with plain recovery steps; onboarding is skippable; empty states explain *why* and provide a primary CTA.
- [ ] **Motion**: Transitions match gesture direction, stay brief and cancelable, avoid routine high-frequency animation, and honor **Reduced Motion** and **Reduced Transparency**.
