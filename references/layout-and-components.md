# Layout, Navigation, Components & Motion

Use this guide when structuring screen layouts, responsive breakpoints, navigation flows, modals/alerts, buttons, progress indicators, or interface animations.

## Layout & Adaptability

### Visual Hierarchy

- **Reading order first**: Place primary content and actions at the **top** and **leading** edge (auto-mirroring for right-to-left locales).
- **Align & indent**: Alignment speeds scanning during scrolling; indentation communicates parent-child hierarchy.
- **Group thoughtfully**: Separate related groups using negative space, subtle container shapes, or thin dividers.
- **Progressive disclosure**: Hide secondary complexity behind disclosure controls, menus, nested screens, or horizontal/vertical scrollable sections.
- **Separate controls from content**: Float controls using translucent surfaces or scroll-edge effects instead of heavy solid bars. Extend full-screen content/artwork behind sidebars, toolbars, and tab bars; if sidebars obscure critical image areas, mirror and blur the image edge underneath.

### Responsive Size Classes & Safe Areas

- **Adapt by available space (size classes), not device model or orientation**: Group layouts into `compact` vs `regular` width/height combinations. Keep core capabilities available everywhere—adapt presentation (e.g., tab bar in compact width -> sidebar in regular width; secondary actions -> overflow menu).
- **Respect safe areas & layout guides**: Keep interactive UI clear of notches, rounded corners, status/tab/toolbars, and avoid pinning critical controls to the **bottom edge of resizable windows** where windows may slide offscreen.
- **Scale artwork proportionally**: Never stretch or distort background images; fill the frame cleanly across tall/narrow and wide/short aspect ratios.
- **Handle environment shifts**: Test compact/regular size classes, external displays, zoom settings, largest Dynamic Text sizes (stacking horizontal views vertically, wrapping labels), and long/RTL localizations.

## Navigation & Search

### Information Architecture

Match navigation style to content structure and keep depth shallow so routine tasks take minimal taps and users always know where they are and how to navigate back:

- **Hierarchical** (navigation stack): Step-by-step drill-down into nested structures (settings, folders, mail).
- **Flat** (tab bar / sidebar): Fast switching across peer top-level sections.
- **Content-driven** (paging / direct swipe): Seamless movement between peer content items (photos, stories, cards).

### Search

- Keep search immediately discoverable and directly usable in content-heavy views.
- Support helpful **suggestions**, **recent searches**, and **scoped filters** where useful.
- Always render clear, helpful feedback when zero results match (never a dead empty list).

## Modality, Sheets & Alerts

### Modality & Sheets

- **Use modality sparingly**: Keep people in their main context; reserve sheets/modals for self-contained tasks (*Compose*, *Edit*, *Filter*, *Settings*) with clear completion or cancellation.
- **Safe dismissal**: Always offer an explicit way out (*Cancel*, *Close*, *Done*). If dismissing would lose edits, prompt before discarding.
- **Never stack modals**: Do not launch a modal view from inside another modal view.

### Alerts

- **Reserve for critical, urgent, or irreversible events**: Avoid non-essential alerts or redundant confirmations when user intent is already explicit.
- **Scannable copy**: Concise title + short explanation.
- **Explicit action-oriented buttons**: Label buttons with concrete verbs matching the outcome (*"Delete"*, *"Discard Draft"*, *"Save Changes"*), never vague *"OK"* or *"Yes"*.
- **Distinctive destructive styling**: Visually distinguish destructive actions (e.g., red/destructive role) so risk is unmistakable.

## Buttons & Feedback

- **Clear visual hierarchy**: One prominent **filled** primary button per view/group; use subtler styles (**tinted**, **bordered**, **plain**) for secondary and tertiary actions.
- **Action-oriented labels**: Short **1–3 word** verb phrases (*"Add Photo"*, *"Send Message"*).
- **Interactive states**: Implement clear **default**, **hover/focus**, **pressed**, and **disabled** states so input registration is unambiguous.
- **Non-blocking feedback**: Surface status, success, warnings, and errors cleanly without halting user flow unless action is mandatory. Combine visual cues with optional haptics or audio—never rely on one channel alone.

## Progress Indicators

All progress indicators are **transient**—show only while work runs, remove immediately on completion.

- **Determinate (linear fill leading->trailing or clockwise circular)**: Use whenever total duration or percentage is measurable so users can judge wait time.
- **Indeterminate (spinner or indeterminate bar)**: Use only when duration is unknowable. Upgrade to determinate as soon as remaining duration becomes known.
- **Never switch circular <-> bar** mid-operation; their mismatched shapes disorient users.
- **Honest, steady pacing**: Smooth out advancement—racing to 90% then stalling for minutes erodes trust.
- **Keep moving**: Stationary indicators read as frozen apps; if stalled, report the error and recovery options.
- **Context & placement**: Place progress consistently across screens with succinct status text (avoid vague *"Loading..."* or *"Authenticating..."* when specifics help).
- **Halt controls**: Provide **Cancel** when aborting is safe, or **Pause + Cancel** if canceling discards partial progress (with a confirmation alert warning about lost progress and offering **Cancel** or **Resume** options).

## Motion & Performance

- **Purposeful & optional**: Motion should clarify state/hierarchy, never distract or block. Always pair essential motion cues with non-motion alternatives (text, haptics, audio) and honor **Reduced Motion**.
- **Gesture-aligned direction**: Exit motion should reverse or match entry/gesture physics (a view sliding down from the top should dismiss upward, not sideways).
- **Brief, interruptible, selective**: Keep feedback transitions crisp; allow users to cancel or act before animations finish; omit animations on high-frequency routine interactions; consider subtle animated icons/symbols to reinforce state changes.
- **Smooth frame rates**: Target **30–60 fps** by default without requiring manual settings tweaks, and optionally let users tone down heavy visual effects to save battery.
