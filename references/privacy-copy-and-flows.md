# Privacy, Auth, UX Copy, Onboarding & Empty States

Use this guide when implementing permission prompts, pre-alert education screens, authentication/storage flows, microcopy, error messages, onboarding, or empty states.

## Privacy & Permissions

### Data Minimization & Architecture

- **Collect only what's needed**: Process sensitive data **on-device** whenever possible to eliminate risky server round trips.
- **Adopt platform security**: Rely on end-to-end encryption, secure key management, and platform-native security primitives rather than rolling custom security layers.
- **Categories requiring explicit permission**:
  - Personal data (location, health, financial, contacts, PII)
  - User-generated content (email, messages, calendar, contacts, photos, audio/video, gameplay)
  - Protected resources (Bluetooth peripherals, home automation, Wi-Fi, local network)
  - Device hardware/sensors (camera, microphone, spatial/motion tracking)
  - Cross-app advertising/tracking identifiers

### Permission Timing & Purpose Strings

- **Just-in-time prompting**: Request permission only at the moment a user invokes the feature requiring it—never upfront at app launch unless core launch functionality requires it (e.g., turn-by-turn navigation requesting location).
- **Purpose string rules**: Write one brief, complete sentence in **sentence case**, **active voice**, explaining *how* and *why* data is used, ending with a **period**:

| Example Purpose String | Rating | Why |
| :--- | :--- | :--- |
| *The app records during the night to detect snoring sounds.* | **Good** | Active voice, specific purpose, clear value, sentence case with period. |
| *Microphone access is needed for a better experience.* | **Bad** | Passive voice, vague justification. |
| *Turn on microphone access.* | **Bad** | Imperative command with zero justification. |

### Pre-Alert Context Screens

Use a pre-alert screen *only* when essential explanation is needed before triggering the system permission dialog:

- **Single neutral CTA**: Include only one button labeled *"Continue"* or *"Next"*—never *"Allow"* (which tricks users into accidentally tapping Allow on the subsequent system alert).
- **No escape buttons**: Omit *"Cancel"* or *"Close"* buttons that divert users from seeing and deciding on the actual system prompt (unless legally mandated).
- **Never coerce or spoof**: Do not offer credits/rewards for permission, withhold unrelated core features arbitrarily, or imitate/annotate system permission alerts.

### Protecting User Data & Authentication

- **Move beyond passwords alone**: Prefer **Passkeys** first, or pair passwords with **two-factor authentication (2FA)** and **biometric authentication**.
- **Never store secrets in plaintext**: Persist tokens, keys, and credentials in an encrypted **Keychain** or **Secure Enclave** (even restricted file permissions are unsafe for plaintext).
- **No custom auth schemes**: Use vetted standard authentication flows and support system autofill.

## Writing & Interface Copy

- **Plain, concise, human**: Use active voice; eliminate internal jargon, system codes, or technical implementation terms.
- **Consistent voice & tone**: Keep personality steady across navigation labels, empty states, alerts, notifications, and errors.
- **Actionable error messages**: Plainly state **what went wrong** and **what the user can do next** to fix or work around it.
- **Casing rules**:
  - **Title Case**: Short buttons, menu items, tab titles, and navigation headings.
  - **Sentence case**: Full sentences, field descriptions, subtitles, alerts body copy, and permission purpose strings.

## Onboarding & Empty States

### Onboarding

- **Brief, focused, and always skippable**: Let users dismiss walkthroughs immediately and enter the main experience.
- **Contextual discovery over upfront walls**: Replace multi-page feature tours and text walls with interactive discovery and inline contextual tips surfaced when a feature becomes relevant.

### Empty States

- **Never leave views blank**: An empty list, dashboard, or search view must never appear broken or unfinished.
- **Explain *why* + offer a next step**: Clearly state why nothing is shown (e.g., no items yet vs. active filter excluding results) and include a direct primary CTA (*"Add Item"*, *"Clear Filters"*).
