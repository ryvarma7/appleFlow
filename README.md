# apple-flow

An Agent Skill for applying Apple Human Interface Guidelines (HIG) when designing, building, or auditing UI across Apple native (`SwiftUI`, `UIKit`, `AppKit`) and web or cross-platform stacks (`React`, `Tailwind`, `Flutter`).

## Install

```bash
# Personal (all projects)
git clone https://github.com/ryvarma7/appleFlow.git ~/.claude/skills/apple-flow

# Project-scoped (remove .git before committing to your project repo)
git clone https://github.com/ryvarma7/appleFlow.git .claude/skills/apple-flow
```

## Structure

```text
apple-flow/
├── SKILL.md                              # Workflows, cross-platform map, examples, pre-delivery gate
├── references/
│   ├── visual-and-materials.md           # Color roles, Dark Mode, Increased Contrast, glass materials
│   ├── typography-and-media.md           # Font floors, SF/NY, Dynamic Type, glyphs, image formats
│   ├── layout-and-components.md          # Size classes, safe areas, navigation, sheets/alerts, motion
│   └── privacy-copy-and-flows.md         # Permissions, Info.plist copy, passkeys, UX copy, empty states
└── scripts/
    └── hig_audit.py                      # Zero-dependency static pre-scanner (Python 3.8+ stdlib)
```

## Static Pre-Scanner (`scripts/hig_audit.py`)

Pre-scans UI source files and XML/binary `Info.plist` files for mechanical HIG issues before semantic review:

- Hit targets under `44×44 pt/px` (SwiftUI controls and HTML/JSX Tailwind `<button>` elements)
- Thin font weights (`Ultralight`/`Thin`/`Light`, CSS/JS `100`–`300`) and sizes below `10 pt/px` (`< 0.625rem`)
- Generic alert/button labels (`"OK"`, `"Yes"`, `"No"`) and vague progress text (`"Loading..."`, `"Please wait..."`)
- Missing Reduced Motion checks when animations exist, and hardcoded hex colors without adaptive signals
- Empty, lowercase, unpunctuated, passive, or imperative `NS*UsageDescription` permission strings

```bash
# macOS / Linux
python3 scripts/hig_audit.py <target-path>

# Windows
python scripts/hig_audit.py <target-path>
```

Options:

- `--json` — Emit machine-readable findings and `skipped_files` diagnostics
- `--max-findings N` — Cap printed findings (default: `100`)
- `--fail-on Critical|Major|Polish` — Exit with status `2` when findings meet or exceed severity

## Security & Safety (`scripts/hig_audit.py`)

- **Read-only:** Only reads target files and never creates, modifies, or deletes files on disk.
- **Offline & zero dependencies:** Uses only Python's standard library with no third-party packages and no network calls.
- **No code execution:** Performs static text, XML, and plist parsing only—never runs shell commands or executes scanned code.
- **Bounded scanning:** Skips dependency/build folders (`node_modules`, `Pods`, `DerivedData`, `.git`, etc.) and minified bundles, skips files over `1 MiB`, and caps output at `100` findings by default (`--max-findings`).
