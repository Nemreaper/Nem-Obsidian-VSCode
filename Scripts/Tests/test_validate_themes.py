"""Unit tests for Scripts/validate_themes.py."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "Scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import validate_themes as vt  # noqa: E402


def _write_fixture_repo(
    tmp_dir: Path,
    pkg: dict,
    dark: dict,
    light: dict,
) -> Path:
    themes_dir = tmp_dir / "themes"
    themes_dir.mkdir(parents=True, exist_ok=True)
    (tmp_dir / "package.json").write_text(json.dumps(pkg, indent=2), encoding="utf-8")
    (themes_dir / "nem-obsidian-dark-color-theme.json").write_text(
        json.dumps(dark, indent=2), encoding="utf-8"
    )
    (themes_dir / "nem-obsidian-light-color-theme.json").write_text(
        json.dumps(light, indent=2), encoding="utf-8"
    )
    return tmp_dir


class TestValidateThemes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.base_pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
        cls.base_dark = json.loads(
            (REPO_ROOT / "themes" / "nem-obsidian-dark-color-theme.json").read_text(encoding="utf-8")
        )
        cls.base_light = json.loads(
            (REPO_ROOT / "themes" / "nem-obsidian-light-color-theme.json").read_text(encoding="utf-8")
        )

    def _fresh_copies(self) -> tuple[dict, dict, dict]:
        return (
            copy.deepcopy(self.base_pkg),
            copy.deepcopy(self.base_dark),
            copy.deepcopy(self.base_light),
        )

    def test_real_repo_passes(self) -> None:
        errors = vt.validate_repo(REPO_ROOT)
        self.assertEqual(errors, [], f"Expected zero errors on repo, got: {errors}")

    def test_wcag_contrast_math(self) -> None:
        self.assertAlmostEqual(vt.contrast_ratio("#FFFFFF", "#000000"), 21.0, places=2)
        self.assertAlmostEqual(vt.contrast_ratio("#000000", "#000000"), 1.0, places=2)
        # Approved F3 Light token: #E09548 on #141414 == 7.51:1
        self.assertAlmostEqual(vt.contrast_ratio("#E09548", "#141414"), 7.51, places=2)
        # Alpha compositing: #FFFFFF14 over #0A2030 with #CCCCCC fg
        hover_ratio = vt.contrast_ratio("#CCCCCC", "#FFFFFF14", base_bg_hex="#0A2030")
        self.assertGreater(hover_ratio, 8.0)

    def test_catches_bad_hex_formats(self) -> None:
        bad_values = ["#FFF", "CCCCCC", "#GGGGGG", "#12345", "#1234567", "#123456789", 12345]
        for bad in bad_values:
            with self.subTest(bad=bad):
                pkg, dark, light = self._fresh_copies()
                dark["colors"]["focusBorder"] = bad
                with tempfile.TemporaryDirectory() as td:
                    errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
                self.assertTrue(
                    any("colors.focusBorder" in err and "Invalid hex color" in err for err in errors),
                    f"Expected invalid hex error for {bad!r}, got: {errors}",
                )

    def test_catches_bad_hex_in_semantic_and_token_colors(self) -> None:
        pkg, dark, light = self._fresh_copies()
        dark["semanticTokenColors"]["keyword"] = "#BAD"
        light["tokenColors"][0]["settings"]["foreground"] = "not-a-hex"
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("semanticTokenColors.keyword" in err for err in errors),
            f"Expected semanticTokenColors hex error, got: {errors}",
        )
        self.assertTrue(
            any("tokenColors[Comments].settings.foreground" in err for err in errors),
            f"Expected tokenColors hex error, got: {errors}",
        )

    def test_catches_mismatched_color_keys(self) -> None:
        pkg, dark, light = self._fresh_copies()
        dark["colors"]["onlyInDark.background"] = "#111111"
        del light["colors"]["editor.stackFrameHighlightBackground"]
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("onlyInDark.background" in err for err in errors),
            f"Expected missing key error for onlyInDark.background, got: {errors}",
        )
        self.assertTrue(
            any("editor.stackFrameHighlightBackground" in err for err in errors),
            f"Expected missing key error for editor.stackFrameHighlightBackground, got: {errors}",
        )

    def test_catches_mismatched_token_scopes(self) -> None:
        pkg, dark, light = self._fresh_copies()
        for rule in light["tokenColors"]:
            if rule.get("name") == "Language self / this":
                rule["scope"] = [s for s in rule["scope"] if s != "variable.language"]
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("Language self / this" in err and "scope mismatch" in err for err in errors),
            f"Expected scope mismatch error, got: {errors}",
        )

    def test_catches_invalid_ui_theme_value(self) -> None:
        pkg, dark, light = self._fresh_copies()
        pkg["contributes"]["themes"][0]["uiTheme"] = "vs-midnight"
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("Invalid package.json uiTheme" in err for err in errors),
            f"Expected invalid uiTheme error, got: {errors}",
        )

    def test_catches_mismatched_ui_theme_vs_json_type(self) -> None:
        pkg, dark, light = self._fresh_copies()
        pkg["contributes"]["themes"][0]["uiTheme"] = "vs"  # Dark JSON has type == "dark"
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("does not match package.json uiTheme" in err for err in errors),
            f"Expected uiTheme/type mismatch error, got: {errors}",
        )

    def test_catches_failing_contrast_on_f2_f3_f11(self) -> None:
        # F2 regression: original low-contrast hover (#CCCCCC over #FFFFFF14 on #2A8DCF)
        pkg, dark, light = self._fresh_copies()
        dark["colors"]["statusBar.debuggingBackground"] = "#2A8DCF"
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("F2 debug status bar hover" in err for err in errors),
            f"Expected F2 hover contrast error, got: {errors}",
        )

        # F3 regression: dim active selection icon on #141414
        pkg, dark, light = self._fresh_copies()
        light["colors"]["list.activeSelectionIconForeground"] = "#333333"
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("F3 list active selection icon" in err for err in errors),
            f"Expected F3 icon contrast error, got: {errors}",
        )

        # F11 regression: low-contrast renamed file color on Light sidebar #F2F2F2
        pkg, dark, light = self._fresh_copies()
        light["colors"]["gitDecoration.renamedResourceForeground"] = "#90EE90"
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("F11 git renamed on sidebar" in err for err in errors),
            f"Expected F11 renamed contrast error, got: {errors}",
        )


if __name__ == "__main__":
    unittest.main()
