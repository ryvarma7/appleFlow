#!/usr/bin/env python3
"""
Lightweight, zero-dependency static pre-scanner for Apple HIG mechanical checks.

Designed for Claude Code to surface high-confidence UI, accessibility, copy,
and Info.plist issues cheaply before performing semantic code review.

Usage:
    python3 hig_audit.py <target_path> [--json] [--max-findings N] [--fail-on SEVERITY]
    python  hig_audit.py <target_path> [--json] [--max-findings N] [--fail-on SEVERITY]
"""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".next",
    ".nuxt",
    ".venv",
    "venv",
    "node_modules",
    "Pods",
    "DerivedData",
    "build",
    "dist",
    "out",
    "target",
    "__pycache__",
}

UI_EXTENSIONS = {
    ".swift",
    ".m",
    ".mm",
    ".html",
    ".htm",
    ".css",
    ".scss",
    ".sass",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".svelte",
    ".dart",
}

MARKUP_EXTENSIONS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}

# Thresholds and limits derived from Apple HIG and output safety bounds.
MAX_FILE_BYTES = 1_048_576  # 1 MiB cap to skip generated bundles and large assets.
MIN_TOUCH_TARGET_PT = 44.0  # Apple HIG minimum interactive hit region (44x44 pt/px).
MIN_DESKTOP_FONT_PT = 10.0  # Apple HIG minimum desktop font floor (11pt on mobile).
BASE_ROOT_FONT_PX = 16.0  # Standard browser 1rem baseline used for rem -> px floor checks.
MIN_FONT_REM = MIN_DESKTOP_FONT_PT / BASE_ROOT_FONT_PX  # 0.625rem == 10px at 16px root.
BUTTON_INNER_LOOKAHEAD = 64  # Characters after <button> to inspect short inline label text.
DEFAULT_MAX_FINDINGS = 100  # Default output cap to protect agent context budget.

SEVERITY_ORDER = {"Critical": 0, "Major": 1, "Polish": 2}

PLIST_PASSIVE_RE = re.compile(
    r"\b(?:is needed|is required|needed for|required for|for a better experience|improve your experience)\b",
    re.IGNORECASE,
)
PLIST_IMPERATIVE_RE = re.compile(
    r"^\s*(?:Turn on|Enable|Allow|Grant|Please allow|Give)\b",
    re.IGNORECASE,
)

GENERIC_ALERT_RE = re.compile(
    r"""(?:UIAlertAction\([^)]*title:\s*|alert\([^)]*|confirm\([^)]*|AlertDialogAction[^>]*>\s*|AlertDialog\.Action[^>]*>\s*)["']?(OK|Ok|Yes|No)["']?|(?:\bButton\(\s*["'](OK|Ok)["'])"""
)
VAGUE_PROGRESS_RE = re.compile(
    r"""(?:ProgressView|Text|title|label|placeholder|aria-label)\s*\(?\s*["'](Loading\.{0,3}|Authenticating\.{0,3}|Please wait\.{0,3})["']|>\s*(Loading\.\.\.|Authenticating\.\.\.|Please wait\.\.\.)\s*<"""
)
THIN_FONT_CODE_RE = re.compile(
    r"""(?:\.fontWeight\(\s*\.(?:ultraLight|thin|light)\b|weight:\s*\.(?:ultraLight|thin|light)\b|font-?[Ww]eight\s*:\s*['"]?(?:100|200|300|light|lighter)\b|FontWeight\.w(?:100|200|300)\b)"""
)
THIN_FONT_TAILWIND_RE = re.compile(
    r"""class(?:Name)?\s*=\s*["'][^"']*\bfont-(?:thin|extralight|light)\b"""
)
SMALL_FONT_PX_RE = re.compile(
    r"""(?:font-?[Ss]ize\s*:\s*['"]?(\d+(?:\.\d+)?)\s*(?:px|pt)?(?![a-zA-Z0-9.%])|\.font\(\s*\.system\(\s*size:\s*(\d+(?:\.\d+)?)(?![0-9.])|\btext-\[(\d+(?:\.\d+)?)(?:px|pt)\])"""
)
SMALL_FONT_REM_RE = re.compile(
    r"""font-?[Ss]ize\s*:\s*['"]?(\d+(?:\.\d+)?)\s*rem\b"""
)

SWIFT_CONTROL_START_RE = re.compile(r"""^\s*(?:Button|Toggle|NavigationLink|Link)\b""")
SWIFT_FRAME_DIM_RE = re.compile(r"""\.frame\(([^)]*)\)""")
SWIFT_DIM_VAL_RE = re.compile(r"""\b(width|height|minWidth|minHeight)\s*:\s*(\d+(?:\.\d+)?)""")

TAILWIND_CLASS_ATTR_RE = re.compile(
    r"""\bclass(?:Name)?\s*=\s*(?:["']([^"']+)["']|\{\s*["'`]([^"'`]+)["'`]\s*\})"""
)
# Tailwind spacing scale 1..10 is 4px..40px (< 44px); scale >= 11 is >= 44px.
TAILWIND_SMALL_W_RE = re.compile(r"""(?<!min-)\b(?:w|size)-(?:[1-9]|10)\b""")
TAILWIND_SMALL_H_RE = re.compile(r"""(?<!min-)\b(?:h|size)-(?:[1-9]|10)\b""")
TAILWIND_ARB_W_RE = re.compile(r"""(?<!min-)\b(?:w|size)-\[(\d+(?:\.\d+)?)px\]""")
TAILWIND_ARB_H_RE = re.compile(r"""(?<!min-)\b(?:h|size)-\[(\d+(?:\.\d+)?)px\]""")
TAILWIND_SAFE_W_RE = re.compile(
    r"""(?:\bmin-w-\[(?:(?:4[4-9]|[5-9]\d|\d{3,})px|(?:[3-9]|\d{2,})(?:\.\d+)?rem)\]|\bmin-w-(?:1[1-9]|[2-9]\d)\b|\bw-(?:1[1-9]|[2-9]\d)\b|\bsize-(?:1[1-9]|[2-9]\d)\b)"""
)
TAILWIND_SAFE_H_RE = re.compile(
    r"""(?:\bmin-h-\[(?:(?:4[4-9]|[5-9]\d|\d{3,})px|(?:[3-9]|\d{2,})(?:\.\d+)?rem)\]|\bmin-h-(?:1[1-9]|[2-9]\d)\b|\bh-(?:1[1-9]|[2-9]\d)\b|\bsize-(?:1[1-9]|[2-9]\d)\b)"""
)
BUTTON_TAG_START_RE = re.compile(r"""<button\b""")
BUTTON_INNER_OK_RE = re.compile(r"""^\s*(OK|Ok)\s*</button>""")

ANIMATION_RE = re.compile(
    r"""(?:\bwithAnimation\b|@keyframes\b|\banimation\s*:|\btransition\s*:|\banimate-[a-z-]+)"""
)
REDUCED_MOTION_RE = re.compile(
    r"""(?:accessibilityReduceMotion|prefers-reduced-motion|isReduceMotionEnabled|disableAnimations|\bmotion-safe:|\bmotion-reduce:)"""
)
HEX_COLOR_RE = re.compile(r"""#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b""")
ADAPTIVE_COLOR_RE = re.compile(
    r"""(?:prefers-color-scheme|\bdark:|data-theme|ColorScheme|\.systemBackground|\.secondarySystemBackground|UIColor\.(?:system|label|secondaryLabel)|NSColor\.|Color\.(?:primary|secondary|accentColor)|foregroundStyle\(\.(?:primary|secondary))"""
)


@dataclass
class Finding:
    severity: str
    rule: str
    file: str
    line: int
    message: str


@dataclass
class SkippedFile:
    file: str
    reason: str


def configure_stdio() -> None:
    """Ensure UTF-8 output does not raise UnicodeEncodeError on Windows consoles."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def mask_comments_preserve_newlines(text: str) -> str:
    """Replace //, /*...*/, {/*...*/}, and <!--...--> comments with spaces while keeping newlines."""
    out: list[str] = []
    n = len(text)
    i = 0
    in_quote: str | None = None
    block_end: str | None = None

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        if block_end is not None:
            if text.startswith(block_end, i):
                out.append(" " * len(block_end))
                i += len(block_end)
                block_end = None
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
            continue

        if in_quote is not None:
            out.append(ch)
            if ch == "\n" and in_quote in ('"', "'"):
                in_quote = None
                i += 1
                continue
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
            i += 1
            continue

        if ch in ('"', "'", "`"):
            in_quote = ch
            out.append(ch)
            i += 1
            continue

        if text.startswith("{/*", i):
            block_end = "*/}"
            out.append("   ")
            i += 3
            continue
        if text.startswith("<!--", i):
            block_end = "-->"
            out.append("    ")
            i += 4
            continue
        if ch == "/" and nxt == "*":
            block_end = "*/"
            out.append("  ")
            i += 2
            continue
        if ch == "/" and nxt == "/" and (i == 0 or text[i - 1] != ":"):
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def is_minified_name(name: str) -> bool:
    """Return True for minified or bundled JS/CSS artifacts."""
    lower = name.lower()
    return lower.endswith((".min.js", ".min.css", ".bundle.js", ".bundle.css"))


def iter_files(target: Path) -> tuple[list[Path], bool]:
    """Collect candidate UI/plist files beneath target while pruning skipped directories."""
    if target.is_file():
        return [target], False

    files: list[Path] = []
    has_colorset = False
    for dirpath, dirnames, filenames in os.walk(target):
        if dirpath.endswith(".colorset"):
            has_colorset = True
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        base = Path(dirpath)
        for name in sorted(filenames):
            if is_minified_name(name):
                continue
            path = base / name
            if name == "Info.plist" or path.suffix.lower() in UI_EXTENSIONS:
                files.append(path)
    return files, has_colorset


def find_plist_key_line(lines: list[str], key_name: str) -> int:
    """Locate the 1-based line number of a plist <key> element."""
    tag_needle = f">{key_name}<"
    for idx, line in enumerate(lines, start=1):
        if tag_needle in line:
            return idx
    for idx, line in enumerate(lines, start=1):
        if key_name in line:
            return idx
    return 1


def validate_usage_description(
    rel: str,
    line_no: int,
    key_name: str,
    purpose: str,
) -> list[Finding]:
    """Check one NS*UsageDescription value against Apple HIG permission copy rules."""
    findings: list[Finding] = []
    if not purpose:
        findings.append(
            Finding("Critical", "privacy-empty-purpose", rel, line_no, f"{key_name} is empty; explain how and why data is used.")
        )
        return findings

    if purpose[0].isalpha() and purpose[0].islower():
        findings.append(
            Finding("Polish", "privacy-capitalization", rel, line_no, f"{key_name} should use sentence case starting with a capital letter ('{purpose}').")
        )
    if not purpose.endswith((".", "!", "?")):
        findings.append(
            Finding("Major", "privacy-punctuation", rel, line_no, f"{key_name} should be a complete sentence ending with a period.")
        )
    if PLIST_PASSIVE_RE.search(purpose):
        findings.append(
            Finding("Major", "privacy-passive-vague", rel, line_no, f"{key_name} uses passive or vague wording ('{purpose}'). Use active voice stating specific benefit.")
        )
    if PLIST_IMPERATIVE_RE.search(purpose):
        findings.append(
            Finding("Major", "privacy-imperative", rel, line_no, f"{key_name} opens with an imperative command ('{purpose}'). Explain what the app does instead.")
        )
    return findings


def check_info_plist(path: Path, root: Path) -> tuple[list[Finding], SkippedFile | None]:
    """Validate NS*UsageDescription permission strings inside XML or binary Info.plist."""
    findings: list[Finding] = []
    rel = path.relative_to(root).as_posix() if path != root else path.name

    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        return findings, SkippedFile(rel, f"unreadable file: {exc}")

    raw_text = raw_bytes.decode("utf-8", errors="replace")
    try:
        tree = ET.fromstring(raw_text)
    except ET.ParseError as xml_err:
        # Fallback to plistlib for Apple binary plists while reporting truly malformed files.
        try:
            parsed = plistlib.loads(raw_bytes)
        except Exception as bin_err:
            return findings, SkippedFile(rel, f"malformed plist (XML: {xml_err}; binary: {bin_err})")

        if isinstance(parsed, dict):
            for key_name, val in parsed.items():
                if isinstance(key_name, str) and key_name.endswith("UsageDescription") and isinstance(val, str):
                    findings.extend(validate_usage_description(rel, 1, key_name, val.strip()))
        return findings, None

    lines = raw_text.splitlines()
    root_dict = tree.find("dict")
    if root_dict is None:
        return findings, None

    children = list(root_dict)
    i = 0
    while i < len(children) - 1:
        key_el = children[i]
        if key_el.tag != "key":
            i += 1
            continue
        val_el = children[i + 1]
        i += 2
        if val_el.tag != "string":
            continue

        key_name = (key_el.text or "").strip()
        if not key_name.endswith("UsageDescription"):
            continue

        purpose = (val_el.text or "").strip()
        line_no = find_plist_key_line(lines, key_name)
        findings.extend(validate_usage_description(rel, line_no, key_name, purpose))

    return findings, None


def count_delimiters(line: str) -> tuple[int, int]:
    """Count net parentheses and curly braces delta on a line outside strings."""
    paren_delta = 0
    brace_delta = 0
    in_quote = False
    i = 0
    while i < len(line):
        ch = line[i]
        if in_quote:
            if ch == "\\" and i + 1 < len(line):
                i += 2
                continue
            if ch == '"':
                in_quote = False
        else:
            if ch == '"':
                in_quote = True
            elif ch == "(":
                paren_delta += 1
            elif ch == ")":
                paren_delta -= 1
            elif ch == "{":
                brace_delta += 1
            elif ch == "}":
                brace_delta -= 1
        i += 1
    return paren_delta, brace_delta


def swift_modifier_tail_on_close(line: str, initial_paren: int = 0, initial_brace: int = 0) -> str:
    """Return the chained .modifier(...) slice on a line after its SwiftUI control closes."""
    paren = initial_paren
    brace = initial_brace
    opened = paren > 0 or brace > 0
    in_quote = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_quote = False
        else:
            if ch == '"':
                in_quote = True
            elif ch == "(":
                paren += 1
                opened = True
            elif ch == ")":
                paren -= 1
            elif ch == "{":
                brace += 1
                opened = True
            elif ch == "}":
                brace -= 1

            if opened and paren <= 0 and brace <= 0:
                rest = line[i + 1 :].lstrip()
                if rest.startswith("."):
                    return rest
        i += 1
    return ""


def check_swift_small_targets(lines: list[str], rel: str) -> list[Finding]:
    """Detect SwiftUI interactive controls with chained .frame dimensions below 44pt."""
    findings: list[Finding] = []
    n = len(lines)
    i = 0
    while i < n:
        if not SWIFT_CONTROL_START_RE.match(lines[i]):
            i += 1
            continue

        paren_depth, brace_depth = count_delimiters(lines[i])
        j = i
        close_initial_paren = 0
        close_initial_brace = 0
        # Advance until the control declaration and its label closure return to depth 0.
        while (paren_depth > 0 or brace_depth > 0) and j + 1 < n:
            j += 1
            close_initial_paren, close_initial_brace = paren_depth, brace_depth
            dp, db = count_delimiters(lines[j])
            paren_depth += dp
            brace_depth += db

        candidates = [j]
        k = j + 1
        while k < n and lines[k].lstrip().startswith("."):
            candidates.append(k)
            k += 1

        for line_idx in candidates:
            if line_idx == j:
                target_text = swift_modifier_tail_on_close(
                    lines[j],
                    close_initial_paren if j > i else 0,
                    close_initial_brace if j > i else 0,
                )
            else:
                target_text = lines[line_idx]

            for frame_m in SWIFT_FRAME_DIM_RE.finditer(target_text):
                frame_args = frame_m.group(1)
                for dim_m in SWIFT_DIM_VAL_RE.finditer(frame_args):
                    dim = float(dim_m.group(2))
                    if 0 < dim < MIN_TOUCH_TARGET_PT:
                        findings.append(
                            Finding(
                                "Major",
                                "touch-target-small",
                                rel,
                                line_idx + 1,
                                f"Interactive control {dim_m.group(1)} {dim:g}pt is under the 44x44pt minimum hit region.",
                            )
                        )
                        break

        i = max(i + 1, k)
    return findings


def has_small_tailwind_dim(classes: str, scale_re: re.Pattern[str], arb_re: re.Pattern[str], safe_re: re.Pattern[str]) -> bool:
    """Return True if Tailwind classes enforce a dimension below 44px without a >= 44px min override."""
    if safe_re.search(classes):
        return False
    if scale_re.search(classes):
        return True
    for arb_m in arb_re.finditer(classes):
        if 0 < float(arb_m.group(1)) < MIN_TOUCH_TARGET_PT:
            return True
    return False


def check_html_buttons(masked_text: str, rel: str) -> list[Finding]:
    """Detect multi-line <button> tags with undersized Tailwind dimensions or generic 'OK' text."""
    findings: list[Finding] = []
    n = len(masked_text)

    for m in BUTTON_TAG_START_RE.finditer(masked_text):
        start = m.start()
        line_no = masked_text.count("\n", 0, start) + 1
        i = m.end()
        brace_depth = 0
        in_quote: str | None = None
        tag_end = -1

        while i < n:
            ch = masked_text[i]
            if in_quote is not None:
                if ch == "\\" and i + 1 < n:
                    i += 2
                    continue
                if ch == in_quote:
                    in_quote = None
            else:
                if ch in ('"', "'", "`"):
                    in_quote = ch
                elif ch == "{":
                    brace_depth += 1
                elif ch == "}" and brace_depth > 0:
                    brace_depth -= 1
                elif ch == ">" and brace_depth == 0:
                    tag_end = i
                    break
            i += 1

        if tag_end == -1:
            continue

        tag_str = masked_text[start : tag_end + 1]
        for cls_m in TAILWIND_CLASS_ATTR_RE.finditer(tag_str):
            classes = cls_m.group(1) or cls_m.group(2) or ""
            small_w = has_small_tailwind_dim(classes, TAILWIND_SMALL_W_RE, TAILWIND_ARB_W_RE, TAILWIND_SAFE_W_RE)
            small_h = has_small_tailwind_dim(classes, TAILWIND_SMALL_H_RE, TAILWIND_ARB_H_RE, TAILWIND_SAFE_H_RE)
            if small_w or small_h:
                findings.append(
                    Finding("Major", "touch-target-small", rel, line_no, "<button> sets explicit small Tailwind dimension (<44px) without min-w-[44px]/min-h-[44px].")
                )

        if not tag_str.endswith("/>"):
            tail_slice = masked_text[tag_end + 1 : tag_end + 1 + BUTTON_INNER_LOOKAHEAD]
            if ok_m := BUTTON_INNER_OK_RE.match(tail_slice):
                findings.append(
                    Finding("Major", "generic-alert-label", rel, line_no, f"Generic label '{ok_m.group(1)}' on <button>; use an explicit action verb (e.g., 'Delete', 'Save').")
                )

    return findings


def check_ui_file(path: Path, root: Path) -> tuple[list[Finding], dict[str, bool], SkippedFile | None]:
    """Scan a single UI source file for mechanical HIG violations and project signals."""
    findings: list[Finding] = []
    signals = {
        "has_animation": False,
        "has_reduced_motion": False,
        "has_hex_color": False,
        "has_adaptive_color": False,
    }

    rel = path.relative_to(root).as_posix() if path != root else path.name
    try:
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            return findings, signals, SkippedFile(rel, f"exceeds {MAX_FILE_BYTES} byte limit ({size} bytes)")
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return findings, signals, SkippedFile(rel, f"unreadable file: {exc}")

    masked = mask_comments_preserve_newlines(raw)

    if ANIMATION_RE.search(masked):
        signals["has_animation"] = True
    if REDUCED_MOTION_RE.search(masked):
        signals["has_reduced_motion"] = True
    if HEX_COLOR_RE.search(masked):
        signals["has_hex_color"] = True
    if ADAPTIVE_COLOR_RE.search(masked):
        signals["has_adaptive_color"] = True

    lines = masked.splitlines()
    suffix = path.suffix.lower()

    if suffix == ".swift":
        findings.extend(check_swift_small_targets(lines, rel))
    elif suffix in MARKUP_EXTENSIONS:
        findings.extend(check_html_buttons(masked, rel))

    for idx, line in enumerate(lines, start=1):
        if not line.strip():
            continue

        if match := GENERIC_ALERT_RE.search(line):
            label = match.group(1) or match.group(2)
            findings.append(
                Finding("Major", "generic-alert-label", rel, idx, f"Generic label '{label}' in control/alert; use an explicit action verb (e.g., 'Delete', 'Save').")
            )

        if match := VAGUE_PROGRESS_RE.search(line):
            text = match.group(1) or match.group(2)
            findings.append(
                Finding("Polish", "vague-progress-copy", rel, idx, f"Vague status text '{text}'; add specific task context when helpful.")
            )

        if THIN_FONT_CODE_RE.search(line) or THIN_FONT_TAILWIND_RE.search(line):
            findings.append(
                Finding("Major", "thin-font-weight", rel, idx, "Avoid Ultralight/Thin/Light weights; prefer Regular, Medium, Semibold, or Bold for legibility.")
            )

        for m in SMALL_FONT_PX_RE.finditer(line):
            raw_size = m.group(1) or m.group(2) or m.group(3)
            if not raw_size:
                continue
            size = float(raw_size)
            if 0 < size < MIN_DESKTOP_FONT_PT:
                findings.append(
                    Finding("Major", "font-below-floor", rel, idx, f"Font size {size:g} is below the 10pt/px desktop floor (11pt mobile minimum).")
                )

        for m in SMALL_FONT_REM_RE.finditer(line):
            rem = float(m.group(1))
            if 0 < rem < MIN_FONT_REM:
                findings.append(
                    Finding("Major", "font-below-floor", rel, idx, f"Font size {rem:g}rem (~{rem * BASE_ROOT_FONT_PX:g}px) is below the 10px desktop floor (11pt mobile minimum).")
                )

    return findings, signals, None


def audit_target(target: Path) -> tuple[list[Finding], int, list[SkippedFile]]:
    """Run all checks on target file or directory."""
    if not target.exists():
        raise FileNotFoundError(f"Target path not found: {target}")

    files, has_colorset = iter_files(target)
    all_findings: list[Finding] = []
    skipped: list[SkippedFile] = []
    project_signals = {
        "has_animation": False,
        "has_reduced_motion": False,
        "has_hex_color": False,
        "has_adaptive_color": has_colorset,
    }

    root = target if target.is_dir() else target.parent
    scanned = 0

    for path in files:
        if path.name == "Info.plist":
            plist_findings, skip_reason = check_info_plist(path, root)
            if skip_reason is not None:
                skipped.append(skip_reason)
            else:
                scanned += 1
                all_findings.extend(plist_findings)
        elif path.suffix.lower() in UI_EXTENSIONS:
            file_findings, sigs, skip_reason = check_ui_file(path, root)
            if skip_reason is not None:
                skipped.append(skip_reason)
                continue
            scanned += 1
            all_findings.extend(file_findings)
            for k, v in sigs.items():
                project_signals[k] = project_signals[k] or v

    if project_signals["has_animation"] and not project_signals["has_reduced_motion"]:
        all_findings.append(
            Finding("Major", "missing-reduced-motion", "(project)", 0, "Animations detected without any Reduced Motion check (prefers-reduced-motion / accessibilityReduceMotion).")
        )
    if project_signals["has_hex_color"] and not project_signals["has_adaptive_color"]:
        all_findings.append(
            Finding("Polish", "missing-adaptive-colors", "(project)", 0, "Hardcoded hex colors found with no semantic/Dark Mode adaptation signal detected.")
        )

    all_findings.sort(key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), f.file, f.line, f.rule))
    return all_findings, scanned, skipped


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Pre-scan UI code for mechanical Apple HIG issues.")
    parser.add_argument("target", help="File or directory to audit")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument(
        "--max-findings",
        type=int,
        default=DEFAULT_MAX_FINDINGS,
        help=f"Maximum findings to print (default: {DEFAULT_MAX_FINDINGS})",
    )
    parser.add_argument(
        "--fail-on",
        choices=("Critical", "Major", "Polish"),
        default=None,
        help="Exit with status 2 if findings at or above this severity are found",
    )
    args = parser.parse_args()

    if args.max_findings < 0:
        parser.error("--max-findings must be >= 0")

    target = Path(args.target).resolve()
    try:
        findings, scanned, skipped = audit_target(target)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    limit = args.max_findings
    truncated = len(findings) > limit
    displayed = findings[:limit]

    if args.json:
        payload = {
            "files_scanned": scanned,
            "skipped_files": [asdict(s) for s in skipped],
            "total_findings": len(findings),
            "truncated": truncated,
            "findings": [asdict(f) for f in displayed],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(f"Scanned {scanned} file(s) -> {len(findings)} finding(s)")
        for f in displayed:
            loc = f"{f.file}:{f.line}" if f.line else f.file
            print(f"[{f.severity}] {loc} ({f.rule}): {f.message}")
        if truncated:
            print(f"... truncated ({len(findings) - limit} more)")
        for s in skipped:
            print(f"Warning: skipped {s.file} ({s.reason})", file=sys.stderr)

    if args.fail_on is not None:
        threshold = SEVERITY_ORDER[args.fail_on]
        if any(SEVERITY_ORDER.get(f.severity, 9) <= threshold for f in findings):
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
