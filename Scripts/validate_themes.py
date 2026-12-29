#!/usr/bin/env python3
"""Deterministic validator for Nem Obsidian VS Code themes.

Checks:
1. Valid JSON syntax and required manifest/theme structure.
2. Valid hex color format (#RRGGBB or #RRGGBBAA) across colors, semanticTokenColors, and tokenColors.
3. Equal key sets (colors, semanticTokenColors, and tokenColors rule/scope parity) across Dark and Light themes.
4. Valid uiTheme values in package.json matching each theme JSON's type field.
5. WCAG 2.1 contrast ratios across key foreground/background pairs (including F2, F3, F11, and R9 tokens).
6. Optional release metadata / tag parity (--expected-tag, --github-output) and VSIX archive verification (--verify-vsix).
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
import zipfile
import zlib
from pathlib import Path
from typing import Any

HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")

VALID_UI_THEMES: dict[str, set[str]] = {
    "vs": {"light"},
    "vs-dark": {"dark"},
    "hc-black": {"hc", "hcDark"},
    "hc-light": {"hcLight"},
}

# (label, fg_key, bg_key, base_bg_key_for_alpha_bg_or_None, min_ratio)
UI_CONTRAST_CHECKS: tuple[tuple[str, str, str, str | None, float], ...] = (
    ("editor text", "editor.foreground", "editor.background", None, 4.5),
    ("editor active line text", "editor.foreground", "editor.lineHighlightBackground", "editor.background", 4.5),
    ("sidebar foreground", "sideBar.foreground", "sideBar.background", None, 4.5),
    ("workbench foreground on sidebar", "foreground", "sideBar.background", None, 4.5),
    ("activity bar foreground", "activityBar.foreground", "activityBar.background", None, 4.5),
    ("status bar foreground", "statusBar.foreground", "statusBar.background", None, 4.5),
    ("title bar active foreground", "titleBar.activeForeground", "titleBar.activeBackground", None, 4.5),
    ("input foreground", "input.foreground", "input.background", None, 4.5),
    ("button foreground", "button.foreground", "button.background", None, 4.5),
    ("terminal foreground", "terminal.foreground", "terminal.background", None, 4.5),
    ("F2 debug status bar", "statusBar.debuggingForeground", "statusBar.debuggingBackground", None, 4.5),
    (
        "F2 debug status bar hover",
        "statusBarItem.hoverForeground",
        "statusBarItem.hoverBackground",
        "statusBar.debuggingBackground",
        4.5,
    ),
    ("F3 list active selection text", "list.activeSelectionForeground", "list.activeSelectionBackground", None, 4.5),
    (
        "F3 list active selection icon",
        "list.activeSelectionIconForeground",
        "list.activeSelectionBackground",
        None,
        4.5,
    ),
    (
        "suggest widget selection",
        "editorSuggestWidget.selectedForeground",
        "editorSuggestWidget.selectedBackground",
        None,
        4.5,
    ),
    ("quick input focus", "quickInputList.focusForeground", "quickInputList.focusBackground", None, 4.5),
    ("git modified on sidebar", "gitDecoration.modifiedResourceForeground", "sideBar.background", None, 4.5),
    ("git added on sidebar", "gitDecoration.addedResourceForeground", "sideBar.background", None, 4.5),
    ("git deleted on sidebar", "gitDecoration.deletedResourceForeground", "sideBar.background", None, 4.5),
    (
        "F11 git stageModified on sidebar",
        "gitDecoration.stageModifiedResourceForeground",
        "sideBar.background",
        None,
        4.5,
    ),
    (
        "F11 git stageDeleted on sidebar",
        "gitDecoration.stageDeletedResourceForeground",
        "sideBar.background",
        None,
        4.5,
    ),
    (
        "F11 git renamed on sidebar",
        "gitDecoration.renamedResourceForeground",
        "sideBar.background",
        None,
        4.5,
    ),
    ("R9 agents badge", "agentsBadge.foreground", "agentsBadge.background", None, 4.5),
    ("R9 agents chat input", "agentsChatInput.foreground", "agentsChatInput.background", None, 4.5),
    (
        "R9 agents chat input placeholder",
        "agentsChatInput.placeholderForeground",
        "agentsChatInput.background",
        None,
        4.5,
    ),
    (
        "R9 agents new session button",
        "agentsNewSessionButton.foreground",
        "agentsNewSessionButton.background",
        None,
        4.5,
    ),
    (
        "R9 agents new session button hover",
        "agentsNewSessionButton.foreground",
        "agentsNewSessionButton.hoverBackground",
        None,
        4.5,
    ),
    ("R9 agents panel", "agentsPanel.foreground", "agentsPanel.background", None, 4.5),
    ("R9 agents unread badge", "agentsUnreadBadge.foreground", "agentsUnreadBadge.background", None, 4.5),
    ("R9 agents canvas foreground", "foreground", "agents.background", None, 4.5),
    ("R9 surface foreground", "surface.foreground", "surface.background", None, 4.5),
    ("R9 tab selected", "tab.selectedForeground", "tab.selectedBackground", None, 4.5),
    (
        "R9 tab unfocused inactive",
        "tab.unfocusedInactiveForeground",
        "tab.unfocusedInactiveBackground",
        None,
        4.5,
    ),
    ("R9 status bar no folder", "statusBar.noFolderForeground", "statusBar.noFolderBackground", None, 4.5),
    ("R9 status bar inactive", "statusBar.foreground", "statusBar.inactiveBackground", None, 4.5),
    (
        "R9 status bar prominent",
        "statusBarItem.prominentForeground",
        "statusBarItem.prominentBackground",
        None,
        4.5,
    ),
    (
        "R9 status bar prominent hover",
        "statusBarItem.prominentHoverForeground",
        "statusBarItem.prominentHoverBackground",
        None,
        4.5,
    ),
    (
        "R9 status bar remote hover",
        "statusBarItem.remoteHoverForeground",
        "statusBarItem.remoteHoverBackground",
        None,
        4.5,
    ),
    (
        "R9 status bar error hover",
        "statusBarItem.errorHoverForeground",
        "statusBarItem.errorHoverBackground",
        None,
        4.5,
    ),
    (
        "R9 status bar active bg",
        "statusBar.foreground",
        "statusBarItem.activeBackground",
        "statusBar.background",
        4.5,
    ),
    (
        "R9 status bar compact hover bg",
        "statusBar.foreground",
        "statusBarItem.compactHoverBackground",
        "statusBar.background",
        4.5,
    ),
    ("R9 activity bar active bg", "activityBar.foreground", "activityBar.activeBackground", None, 4.5),
    (
        "R9 activity bar top inactive",
        "activityBarTop.inactiveForeground",
        "activityBar.background",
        None,
        4.5,
    ),
    ("R9 chat request bubble", "foreground", "chat.requestBubbleBackground", None, 4.5),
    ("R9 chat request bubble hover", "foreground", "chat.requestBubbleHoverBackground", None, 4.5),
    ("R9 sidebar section header", "sideBarSectionHeader.foreground", "sideBarSectionHeader.background", None, 4.5),
    ("R9 list inactive selection", "list.inactiveSelectionForeground", "list.inactiveSelectionBackground", None, 4.5),
    (
        "R9 suggest widget selected icon",
        "editorSuggestWidget.selectedIconForeground",
        "editorSuggestWidget.selectedBackground",
        None,
        4.5,
    ),
    ("R9 input validation error", "inputValidation.errorForeground", "inputValidation.errorBackground", None, 4.5),
    ("R9 input validation warning", "inputValidation.warningForeground", "inputValidation.warningBackground", None, 4.5),
    ("R9 input validation info", "inputValidation.infoForeground", "inputValidation.infoBackground", None, 4.5),
    ("R9 editor placeholder", "editor.placeholder.foreground", "editor.background", None, 4.5),
    ("R9 breadcrumb foreground", "breadcrumb.foreground", "breadcrumb.background", None, 4.5),
    ("R9 activity bar inactive", "activityBar.inactiveForeground", "activityBar.background", None, 4.5),
    (
        "R9 modern activity bar active",
        "modernActivityBarItem.activeForeground",
        "modernActivityBarItem.activeBackground",
        None,
        4.5,
    ),
    ("R9 modern tab active", "modernTab.activeForeground", "modernTab.activeBackground", None, 4.5),
    ("R9 link on editor selection", "textLink.foreground", "editor.selectionBackground", "editor.background", 4.5),
    ("R9 link on editor find match", "textLink.foreground", "editor.findMatchBackground", "editor.background", 4.5),
    (
        "R9 link on editor word highlight strong",
        "textLink.foreground",
        "editor.wordHighlightStrongBackground",
        "editor.background",
        4.5,
    ),
)

SEMANTIC_CONTRAST_KEYS: tuple[str, ...] = (
    "comment",
    "string",
    "keyword",
    "function",
    "type",
    "number",
    "variable",
)

REQUIRED_MANIFEST_FIELDS: tuple[str, ...] = (
    "name",
    "publisher",
    "version",
    "displayName",
    "description",
    "license",
    "icon",
)

REQUIRED_VSIX_ENTRIES: frozenset[str] = frozenset(
    {
        "extension/package.json",
        "extension/readme.md",
        "extension/changelog.md",
        "extension/LICENSE.txt",
        "extension/images/icon.png",
        "extension/themes/nem-obsidian-dark-color-theme.json",
        "extension/themes/nem-obsidian-light-color-theme.json",
    }
)

FORBIDDEN_VSIX_EXACT: frozenset[str] = frozenset(
    {
        "extension/AGENTS.md",
        "extension/CLAUDE.md",
        "extension/GEMINI.md",
        "extension/.gitignore",
        "extension/.gitattributes",
        "extension/pyproject.toml",
        "extension/images/cover.png",
    }
)

FORBIDDEN_VSIX_PREFIXES: tuple[str, ...] = (
    "extension/.vscode/",
    "extension/.vscode-test/",
    "extension/.claude/",
    "extension/.agents/",
    "extension/.github/",
    "extension/.ruff_cache/",
    "extension/dist/",
    "extension/Scripts/",
)

FORBIDDEN_VSIX_GLOBS: tuple[str, ...] = (
    "extension/images/preview-*.png",
    "*.vsix",
    "*/__pycache__/*",
    "*/.ruff_cache/*",
)


def parse_hex_color(value: Any) -> tuple[int, int, int, float]:
    """Parse #RRGGBB or #RRGGBBAA into (r, g, b, alpha in [0, 1])."""
    if not isinstance(value, str) or not HEX_COLOR_RE.match(value):
        raise ValueError(f"Invalid hex color {value!r} (expected #RRGGBB or #RRGGBBAA)")
    raw = value[1:]
    r = int(raw[0:2], 16)
    g = int(raw[2:4], 16)
    b = int(raw[4:6], 16)
    alpha = int(raw[6:8], 16) / 255.0 if len(raw) == 8 else 1.0
    return (r, g, b, alpha)


def _linearize_channel(channel_8bit: float) -> float:
    c = channel_8bit / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    """Compute WCAG 2.1 relative luminance for an sRGB triple (0..255)."""
    r, g, b = rgb
    return (
        0.2126 * _linearize_channel(r)
        + 0.7152 * _linearize_channel(g)
        + 0.0722 * _linearize_channel(b)
    )


def composite_over(fg_hex: str, bg_rgb: tuple[float, float, float]) -> tuple[float, float, float]:
    """Alpha-composite fg_hex over opaque bg_rgb."""
    r, g, b, alpha = parse_hex_color(fg_hex)
    br, bg, bb = bg_rgb
    return (
        r * alpha + br * (1.0 - alpha),
        g * alpha + bg * (1.0 - alpha),
        b * alpha + bb * (1.0 - alpha),
    )


def contrast_ratio(
    fg_hex: str,
    bg_hex: str,
    *,
    base_bg_hex: str | None = None,
) -> float:
    """Compute WCAG 2.1 contrast ratio for fg_hex over bg_hex (with optional opaque base_bg_hex)."""
    br, bg, bb, ba = parse_hex_color(bg_hex)
    if ba < 1.0:
        if base_bg_hex is None:
            raise ValueError(f"Translucent background {bg_hex!r} requires base_bg_hex")
        base_r, base_g, base_b, base_a = parse_hex_color(base_bg_hex)
        if base_a < 1.0:
            raise ValueError(f"Base background {base_bg_hex!r} must be opaque")
        resolved_bg = composite_over(bg_hex, (float(base_r), float(base_g), float(base_b)))
    else:
        resolved_bg = (float(br), float(bg), float(bb))

    resolved_fg = composite_over(fg_hex, resolved_bg)
    l1 = relative_luminance(resolved_fg)
    l2 = relative_luminance(resolved_bg)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def validate_hex_colors(theme: dict[str, Any], label: str) -> list[str]:
    """Validate all hex colors in a theme JSON object."""
    errors: list[str] = []

    colors = theme.get("colors")
    if not isinstance(colors, dict) or not colors:
        return [f"[{label}] Missing or empty 'colors' object"]

    for key, val in colors.items():
        try:
            parse_hex_color(val)
        except ValueError as exc:
            errors.append(f"[{label}] colors.{key}: {exc}")

    semantic = theme.get("semanticTokenColors")
    if semantic is not None:
        if not isinstance(semantic, dict):
            errors.append(f"[{label}] 'semanticTokenColors' must be an object")
        else:
            for key, val in semantic.items():
                if isinstance(val, str):
                    try:
                        parse_hex_color(val)
                    except ValueError as exc:
                        errors.append(f"[{label}] semanticTokenColors.{key}: {exc}")
                elif isinstance(val, dict):
                    if "foreground" in val:
                        try:
                            parse_hex_color(val["foreground"])
                        except ValueError as exc:
                            errors.append(f"[{label}] semanticTokenColors.{key}.foreground: {exc}")
                else:
                    errors.append(
                        f"[{label}] semanticTokenColors.{key}: expected hex string or style object"
                    )

    token_colors = theme.get("tokenColors")
    if not isinstance(token_colors, list) or not token_colors:
        errors.append(f"[{label}] Missing or empty 'tokenColors' array")
    else:
        for idx, rule in enumerate(token_colors):
            if not isinstance(rule, dict):
                errors.append(f"[{label}] tokenColors[{idx}] must be an object")
                continue
            rule_name = rule.get("name", f"index {idx}")
            settings = rule.get("settings")
            if not isinstance(settings, dict):
                errors.append(f"[{label}] tokenColors[{rule_name}] missing 'settings' object")
                continue
            for field in ("foreground", "background"):
                if field in settings:
                    try:
                        parse_hex_color(settings[field])
                    except ValueError as exc:
                        errors.append(f"[{label}] tokenColors[{rule_name}].settings.{field}: {exc}")

    return errors


def validate_ui_themes(
    pkg: dict[str, Any],
    loaded_themes: list[tuple[dict[str, Any], dict[str, Any]]],
) -> list[str]:
    """Validate package.json contributes.themes uiTheme values against theme JSON types."""
    errors: list[str] = []
    if not loaded_themes:
        return ["package.json contributes.themes must define at least one theme"]

    for entry, theme in loaded_themes:
        label = entry.get("label") or entry.get("path") or "<unnamed>"
        ui_theme = entry.get("uiTheme")
        theme_type = theme.get("type")

        if not isinstance(ui_theme, str) or ui_theme not in VALID_UI_THEMES:
            errors.append(
                f"[{label}] Invalid package.json uiTheme {ui_theme!r} "
                f"(expected one of {sorted(VALID_UI_THEMES)})"
            )
            continue

        allowed_types = VALID_UI_THEMES[ui_theme]
        if not isinstance(theme_type, str) or theme_type not in allowed_types:
            errors.append(
                f"[{label}] Theme JSON type {theme_type!r} does not match package.json "
                f"uiTheme {ui_theme!r} (expected one of {sorted(allowed_types)})"
            )

    return errors


def validate_key_parity(themes_by_label: dict[str, dict[str, Any]]) -> list[str]:
    """Validate equal color, semantic token, and TextMate scope key sets across all themes."""
    errors: list[str] = []
    labels = list(themes_by_label.keys())
    if len(labels) < 2:
        return ["Expected at least 2 themes (Dark and Light) for key-parity validation"]

    ref_label = labels[0]
    ref_theme = themes_by_label[ref_label]
    ref_color_keys = set((ref_theme.get("colors") or {}).keys())
    ref_semantic_keys = set((ref_theme.get("semanticTokenColors") or {}).keys())
    ref_token_scopes = {
        rule.get("name", f"#{idx}"): (
            set(rule["scope"]) if isinstance(rule.get("scope"), list) else {rule.get("scope")}
        )
        for idx, rule in enumerate(ref_theme.get("tokenColors") or [])
        if isinstance(rule, dict)
    }

    for label in labels[1:]:
        theme = themes_by_label[label]
        color_keys = set((theme.get("colors") or {}).keys())
        missing_colors = sorted(ref_color_keys - color_keys)
        extra_colors = sorted(color_keys - ref_color_keys)
        if missing_colors:
            errors.append(f"[{label}] Missing colors keys present in '{ref_label}': {missing_colors}")
        if extra_colors:
            errors.append(f"[{label}] Extra colors keys absent from '{ref_label}': {extra_colors}")

        semantic_keys = set((theme.get("semanticTokenColors") or {}).keys())
        missing_sem = sorted(ref_semantic_keys - semantic_keys)
        extra_sem = sorted(semantic_keys - ref_semantic_keys)
        if missing_sem:
            errors.append(
                f"[{label}] Missing semanticTokenColors keys present in '{ref_label}': {missing_sem}"
            )
        if extra_sem:
            errors.append(
                f"[{label}] Extra semanticTokenColors keys absent from '{ref_label}': {extra_sem}"
            )

        token_scopes = {
            rule.get("name", f"#{idx}"): (
                set(rule["scope"]) if isinstance(rule.get("scope"), list) else {rule.get("scope")}
            )
            for idx, rule in enumerate(theme.get("tokenColors") or [])
            if isinstance(rule, dict)
        }
        missing_rules = sorted(set(ref_token_scopes.keys()) - set(token_scopes.keys()))
        extra_rules = sorted(set(token_scopes.keys()) - set(ref_token_scopes.keys()))
        if missing_rules:
            errors.append(f"[{label}] Missing tokenColors rules present in '{ref_label}': {missing_rules}")
        if extra_rules:
            errors.append(f"[{label}] Extra tokenColors rules absent from '{ref_label}': {extra_rules}")
        for rule_name in sorted(set(ref_token_scopes.keys()) & set(token_scopes.keys())):
            if ref_token_scopes[rule_name] != token_scopes[rule_name]:
                errors.append(
                    f"[{label}] tokenColors[{rule_name}] scope mismatch vs '{ref_label}': "
                    f"{sorted(token_scopes[rule_name])} != {sorted(ref_token_scopes[rule_name])}"
                )

    return errors


def validate_contrast(theme: dict[str, Any], label: str) -> list[str]:
    """Validate WCAG 2.1 contrast ratios for key UI and syntax color pairs."""
    errors: list[str] = []
    colors = theme.get("colors") or {}

    for check_name, fg_key, bg_key, base_bg_key, min_ratio in UI_CONTRAST_CHECKS:
        fg = colors.get(fg_key)
        bg = colors.get(bg_key)
        base_bg = colors.get(base_bg_key) if base_bg_key else None
        if fg is None:
            errors.append(f"[{label}] Contrast check '{check_name}': missing color key '{fg_key}'")
            continue
        if bg is None:
            errors.append(f"[{label}] Contrast check '{check_name}': missing color key '{bg_key}'")
            continue
        if base_bg_key and base_bg is None:
            errors.append(f"[{label}] Contrast check '{check_name}': missing base color key '{base_bg_key}'")
            continue
        try:
            ratio = contrast_ratio(fg, bg, base_bg_hex=base_bg)
        except ValueError as exc:
            errors.append(f"[{label}] Contrast check '{check_name}': {exc}")
            continue
        if ratio < min_ratio:
            errors.append(
                f"[{label}] Contrast check '{check_name}' failed: "
                f"{fg_key} ({fg}) on {bg_key} ({bg}"
                + (f" over {base_bg_key} {base_bg}" if base_bg_key else "")
                + f") = {ratio:.2f}:1 < {min_ratio:.2f}:1"
            )

    editor_bg = colors.get("editor.background")
    semantic = theme.get("semanticTokenColors") or {}
    if editor_bg:
        for sem_key in SEMANTIC_CONTRAST_KEYS:
            val = semantic.get(sem_key)
            fg = val.get("foreground") if isinstance(val, dict) else val
            if not isinstance(fg, str):
                errors.append(f"[{label}] Semantic contrast check '{sem_key}': missing foreground color")
                continue
            try:
                ratio = contrast_ratio(fg, editor_bg)
            except ValueError as exc:
                errors.append(f"[{label}] Semantic contrast check '{sem_key}': {exc}")
                continue
            if ratio < 4.5:
                errors.append(
                    f"[{label}] Semantic contrast check '{sem_key}' failed: "
                    f"{fg} on editor.background ({editor_bg}) = {ratio:.2f}:1 < 4.50:1"
                )

    return errors


def validate_repo(repo_root: Path) -> list[str]:
    """Run all theme validation checks against a repository root. Returns a list of error strings."""
    errors: list[str] = []
    pkg_path = repo_root / "package.json"
    if not pkg_path.is_file():
        return [f"Missing package.json at {pkg_path}"]

    try:
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON in package.json: {exc}"]

    contributes = pkg.get("contributes")
    themes_manifest = contributes.get("themes") if isinstance(contributes, dict) else None
    if not isinstance(themes_manifest, list) or not themes_manifest:
        return ["package.json contributes.themes must be a non-empty array"]

    loaded_themes: list[tuple[dict[str, Any], dict[str, Any]]] = []
    themes_by_label: dict[str, dict[str, Any]] = {}

    for entry in themes_manifest:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            errors.append(f"Invalid theme manifest entry in package.json: {entry!r}")
            continue
        label = str(entry.get("label") or entry["path"])
        theme_path = (repo_root / entry["path"]).resolve()
        if not theme_path.is_file():
            errors.append(f"[{label}] Theme file not found: {entry['path']}")
            continue
        try:
            theme_data = json.loads(theme_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"[{label}] Invalid JSON in {entry['path']}: {exc}")
            continue
        if not isinstance(theme_data, dict):
            errors.append(f"[{label}] Theme JSON root must be an object")
            continue
        loaded_themes.append((entry, theme_data))
        themes_by_label[label] = theme_data

    if errors:
        return errors

    errors.extend(validate_ui_themes(pkg, loaded_themes))
    errors.extend(validate_key_parity(themes_by_label))
    for label, theme_data in themes_by_label.items():
        errors.extend(validate_hex_colors(theme_data, label))
        errors.extend(validate_contrast(theme_data, label))

    return errors


def validate_manifest_metadata(
    pkg: dict[str, Any],
    *,
    expected_tag: str | None = None,
) -> tuple[list[str], dict[str, str]]:
    """Validate required package.json release fields and optional tag parity."""
    errors: list[str] = []
    for field in REQUIRED_MANIFEST_FIELDS:
        val = pkg.get(field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"Missing or invalid required package.json field: {field}")

    if errors:
        return errors, {}

    version = pkg["version"]
    name = pkg["name"]
    publisher = pkg["publisher"]

    if expected_tag is not None:
        expected = f"v{version}"
        if expected_tag != expected:
            errors.append(
                f"Tag '{expected_tag}' does not match package.json version '{version}' "
                f"(expected '{expected}')"
            )

    vsix_name = f"{name}-{version}.vsix"
    metadata = {
        "version": version,
        "extension_id": f"{publisher}.{name}",
        "vsix_name": vsix_name,
        "vsix_path": f"dist/{vsix_name}",
        "artifact_name": f"nem-obsidian-vsix-{version}",
    }
    return errors, metadata


def _is_forbidden_vsix_entry(name: str) -> bool:
    norm = name.replace("\\", "/")
    if norm in FORBIDDEN_VSIX_EXACT:
        return True
    if any(norm.startswith(prefix) or norm == prefix.rstrip("/") for prefix in FORBIDDEN_VSIX_PREFIXES):
        return True
    if any(fnmatch.fnmatch(norm, pat) for pat in FORBIDDEN_VSIX_GLOBS):
        return True
    segments = norm.split("/")
    return norm.endswith(".vsix") or "__pycache__" in segments or ".ruff_cache" in segments


def verify_vsix(vsix_path: Path) -> list[str]:
    """Verify VSIX archive integrity, required entries, and .vscodeignore leak exclusions."""
    if not vsix_path.is_file():
        return [f"VSIX file not found: {vsix_path}"]

    try:
        with zipfile.ZipFile(vsix_path, "r") as zf:
            bad_member = zf.testzip()
            if bad_member is not None:
                return [f"Corrupt VSIX zip entry: {bad_member}"]
            names = {name.replace("\\", "/") for name in zf.namelist()}
    except (zipfile.BadZipFile, OSError, zlib.error) as exc:
        return [f"Corrupt or invalid VSIX zip archive '{vsix_path}': {exc}"]

    errors: list[str] = []
    missing = sorted(REQUIRED_VSIX_ENTRIES - names)
    if missing:
        errors.append(f"VSIX missing expected files: {missing}")

    leaked = sorted(name for name in names if _is_forbidden_vsix_entry(name))
    if leaked:
        errors.append(f"VSIX contains forbidden files: {leaked}")

    return errors


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate Nem Obsidian VS Code themes and VSIX packages.")
    parser.add_argument(
        "repo_root",
        nargs="?",
        default=None,
        help="Optional repository root path (defaults to parent of Scripts/).",
    )
    parser.add_argument(
        "--expected-tag",
        default=None,
        help="Verify release tag matches package.json version (v<version>).",
    )
    parser.add_argument(
        "--github-output",
        default=None,
        help="Append resolved release metadata (version, extension_id, vsix_name, vsix_path, artifact_name) to this file.",
    )
    parser.add_argument(
        "--verify-vsix",
        default=None,
        help="Verify a packaged .vsix archive for integrity, required entries, and .vscodeignore exclusions.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    ns = parser.parse_args(argv)

    run_repo_checks = (
        ns.verify_vsix is None
        or ns.repo_root is not None
        or ns.expected_tag is not None
        or ns.github_output is not None
    )

    if run_repo_checks:
        repo_root = (
            Path(ns.repo_root).resolve()
            if ns.repo_root is not None
            else Path(__file__).resolve().parent.parent
        )
        errors = validate_repo(repo_root)
        metadata: dict[str, str] = {}
        pkg: dict[str, Any] | None = None
        if not errors:
            pkg = json.loads((repo_root / "package.json").read_text(encoding="utf-8"))
            if ns.expected_tag is not None or ns.github_output is not None:
                meta_errors, metadata = validate_manifest_metadata(pkg, expected_tag=ns.expected_tag)
                errors.extend(meta_errors)

        if errors:
            print(f"Theme validation FAILED ({len(errors)} error(s)):", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1

        if ns.github_output is not None:
            out_path = Path(ns.github_output)
            lines = [f"{key}={value}" for key, value in metadata.items()]
            with out_path.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(lines) + "\n")

        assert pkg is not None
        theme_entries = pkg["contributes"]["themes"]
        first_theme = json.loads((repo_root / theme_entries[0]["path"]).read_text(encoding="utf-8"))
        color_count = len(first_theme.get("colors", {}))
        print(
            f"Theme validation PASSED: {len(theme_entries)} themes, "
            f"{color_count} color keys in parity, "
            f"{len(UI_CONTRAST_CHECKS)} UI + {len(SEMANTIC_CONTRAST_KEYS)} semantic WCAG 2.1 checks per theme."
        )

    if ns.verify_vsix is not None:
        vsix_path = Path(ns.verify_vsix)
        vsix_errors = verify_vsix(vsix_path)
        if vsix_errors:
            print(f"VSIX verification FAILED ({len(vsix_errors)} error(s)):", file=sys.stderr)
            for err in vsix_errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        with zipfile.ZipFile(vsix_path, "r") as zf:
            entry_count = len(zf.namelist())
        print(f"Verified VSIX archive: {vsix_path} ({entry_count} entries)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
