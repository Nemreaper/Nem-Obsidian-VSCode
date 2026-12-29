"""Unit tests for Scripts/validate_themes.py."""

from __future__ import annotations

import copy
import io
import json
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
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

    def test_r9_token_count_and_key_parity(self) -> None:
        dark_colors = self.base_dark["colors"]
        light_colors = self.base_light["colors"]
        self.assertEqual(len(dark_colors), 428)
        self.assertEqual(len(light_colors), 428)
        self.assertEqual(set(dark_colors.keys()), set(light_colors.keys()))

        expected_r9_sample = (
            "agents.background",
            "agentsBadge.foreground",
            "agentsChatInput.placeholderForeground",
            "agentsNewSessionButton.hoverBackground",
            "agentsPanel.foreground",
            "agentsUnreadBadge.foreground",
            "surface.background",
            "surface.border",
            "surface.foreground",
            "tab.selectedBackground",
            "tab.selectedBorderTop",
            "tab.selectedForeground",
            "statusBarItem.activeBackground",
            "statusBarItem.compactHoverBackground",
            "statusBarItem.errorHoverBackground",
            "statusBarItem.errorHoverForeground",
            "statusBarItem.prominentForeground",
            "statusBarItem.prominentHoverForeground",
            "statusBarItem.remoteHoverBackground",
            "statusBarItem.remoteHoverForeground",
            "list.focusOutline",
            "list.focusAndSelectionOutline",
            "toolbar.hoverBackground",
            "toolbar.activeBackground",
            "actionBar.toggledBackground",
            "widget.border",
            "menu.border",
            "notificationToast.border",
            "notificationCenter.border",
            "menu.selectionBorder",
            "editorSuggestWidget.focusOutline",
            "editorSuggestWidget.selectedIconForeground",
            "inputValidation.errorForeground",
            "inputValidation.warningForeground",
            "inputValidation.infoForeground",
            "editor.placeholder.foreground",
            "sideBarTitle.connectedTabsBorder",
            "tree.inactiveIndentGuidesStroke",
        )
        for key in expected_r9_sample:
            with self.subTest(key=key):
                self.assertIn(key, dark_colors)
                self.assertIn(key, light_colors)

    def test_catches_failing_contrast_on_r9_tokens(self) -> None:
        regressions = [
            ("dark", "agentsBadge.foreground", "#CD7F32", "R9 agents badge"),
            ("light", "agentsPanel.foreground", "#E0E0E0", "R9 agents panel"),
            ("dark", "surface.foreground", "#222222", "R9 surface foreground"),
            ("light", "tab.selectedForeground", "#E8DED3", "R9 tab selected"),
            ("dark", "statusBarItem.errorHoverForeground", "#CCCCCC", "R9 status bar error hover"),
            ("light", "statusBarItem.errorHoverForeground", "#141414", "R9 status bar error hover"),
            ("dark", "statusBarItem.remoteHoverForeground", "#CD7F32", "R9 status bar remote hover"),
            ("light", "statusBarItem.prominentForeground", "#DDDDDD", "R9 status bar prominent"),
        ]
        for theme_side, key, bad_hex, expected_label in regressions:
            with self.subTest(theme=theme_side, key=key):
                pkg, dark, light = self._fresh_copies()
                target = dark if theme_side == "dark" else light
                target["colors"][key] = bad_hex
                with tempfile.TemporaryDirectory() as td:
                    errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
                self.assertTrue(
                    any(expected_label in err for err in errors),
                    f"Expected {expected_label!r} contrast error, got: {errors}",
                )

    def test_catches_missing_error_hover_foreground(self) -> None:
        pkg, dark, light = self._fresh_copies()
        del dark["colors"]["statusBarItem.errorHoverForeground"]
        del light["colors"]["statusBarItem.errorHoverForeground"]
        with tempfile.TemporaryDirectory() as td:
            errors = vt.validate_repo(_write_fixture_repo(Path(td), pkg, dark, light))
        self.assertTrue(
            any("R9 status bar error hover" in err and "statusBarItem.errorHoverForeground" in err for err in errors),
            f"Expected missing statusBarItem.errorHoverForeground error, got: {errors}",
        )


def _write_vsix(path: Path, entries: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return path


def _valid_vsix_entries() -> dict[str, bytes]:
    return {
        "[Content_Types].xml": b"<Types/>",
        "extension.vsixmanifest": b"<PackageManifest/>",
        "extension/package.json": b'{"name":"nem-obsidian","version":"1.0.5"}',
        "extension/readme.md": b"# Nem Obsidian\n",
        "extension/changelog.md": b"# Changelog\n",
        "extension/LICENSE.txt": b"MIT\n",
        "extension/images/icon.png": b"\x89PNG\r\n\x1a\n",
        "extension/themes/nem-obsidian-dark-color-theme.json": b"{}",
        "extension/themes/nem-obsidian-light-color-theme.json": b"{}",
    }


class TestTagAndVsixVerification(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.base_pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
        cls.base_dark = json.loads(
            (REPO_ROOT / "themes" / "nem-obsidian-dark-color-theme.json").read_text(encoding="utf-8")
        )
        cls.base_light = json.loads(
            (REPO_ROOT / "themes" / "nem-obsidian-light-color-theme.json").read_text(encoding="utf-8")
        )

    def test_expected_tag_matches_and_writes_github_output(self) -> None:
        version = self.base_pkg["version"]
        with tempfile.TemporaryDirectory() as td:
            gh_out = Path(td) / "github_output.txt"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = vt.main([
                    str(REPO_ROOT),
                    "--expected-tag",
                    f"v{version}",
                    "--github-output",
                    str(gh_out),
                ])
            self.assertEqual(rc, 0)
            lines = dict(
                line.split("=", 1)
                for line in gh_out.read_text(encoding="utf-8").splitlines()
                if "=" in line
            )
            self.assertEqual(lines["version"], version)
            self.assertEqual(lines["extension_id"], f"{self.base_pkg['publisher']}.{self.base_pkg['name']}")
            self.assertEqual(lines["vsix_name"], f"{self.base_pkg['name']}-{version}.vsix")
            self.assertEqual(lines["vsix_path"], f"dist/{self.base_pkg['name']}-{version}.vsix")
            self.assertEqual(lines["artifact_name"], f"nem-obsidian-vsix-{version}")

    def test_catches_bad_tag_mismatch(self) -> None:
        version = self.base_pkg["version"]
        for bad_tag in ("v9.9.9", version, ""):
            with self.subTest(bad_tag=bad_tag):
                err_buf = io.StringIO()
                with redirect_stderr(err_buf):
                    rc = vt.main([str(REPO_ROOT), "--expected-tag", bad_tag])
                self.assertEqual(rc, 1)
                self.assertIn("does not match package.json version", err_buf.getvalue())

    def test_catches_missing_required_manifest_field(self) -> None:
        pkg = copy.deepcopy(self.base_pkg)
        pkg["icon"] = ""
        with tempfile.TemporaryDirectory() as td:
            fixture = _write_fixture_repo(
                Path(td), pkg, copy.deepcopy(self.base_dark), copy.deepcopy(self.base_light)
            )
            errors, _ = vt.validate_manifest_metadata(pkg, expected_tag=f"v{pkg['version']}")
            self.assertTrue(
                any("icon" in err for err in errors),
                f"Expected missing icon field error, got: {errors}",
            )
            err_buf = io.StringIO()
            with redirect_stderr(err_buf):
                rc = vt.main([str(fixture), "--expected-tag", f"v{pkg['version']}"])
            self.assertEqual(rc, 1)

    def test_valid_vsix_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vsix = _write_vsix(Path(td) / "ok.vsix", _valid_vsix_entries())
            errors = vt.verify_vsix(vsix)
            self.assertEqual(errors, [])
            out_buf = io.StringIO()
            with redirect_stdout(out_buf):
                rc = vt.main(["--verify-vsix", str(vsix)])
            self.assertEqual(rc, 0)
            self.assertIn("Verified VSIX archive", out_buf.getvalue())

    def test_catches_missing_required_vsix_entry(self) -> None:
        for missing_entry in (
            "extension/package.json",
            "extension/readme.md",
            "extension/changelog.md",
            "extension/LICENSE.txt",
            "extension/images/icon.png",
            "extension/themes/nem-obsidian-dark-color-theme.json",
            "extension/themes/nem-obsidian-light-color-theme.json",
        ):
            with self.subTest(missing_entry=missing_entry):
                entries = _valid_vsix_entries()
                del entries[missing_entry]
                with tempfile.TemporaryDirectory() as td:
                    vsix = _write_vsix(Path(td) / "missing.vsix", entries)
                    errors = vt.verify_vsix(vsix)
                self.assertTrue(
                    any(missing_entry in err and "missing" in err.lower() for err in errors),
                    f"Expected missing entry error for {missing_entry}, got: {errors}",
                )

    def test_catches_forbidden_leaked_files_in_vsix(self) -> None:
        leaked_cases = [
            "extension/AGENTS.md",
            "extension/CLAUDE.md",
            "extension/GEMINI.md",
            "extension/.gitignore",
            "extension/.gitattributes",
            "extension/pyproject.toml",
            "extension/.vscode/settings.json",
            "extension/.vscode-test/run.json",
            "extension/.claude/settings.json",
            "extension/.agents/notes.md",
            "extension/.github/workflows/publish.yml",
            "extension/.ruff_cache/CACHEDIR.TAG",
            "extension/dist/nem-obsidian-1.0.5.vsix",
            "extension/nem-obsidian-1.0.5.vsix",
            "extension/Scripts/validate_themes.py",
            "extension/Scripts/Tests/test_validate_themes.py",
            "extension/images/cover.png",
            "extension/images/preview-dark.png",
            "extension/images/preview-light.png",
            "extension/Scripts/__pycache__/validate_themes.cpython-312.pyc",
        ]
        for leaked in leaked_cases:
            with self.subTest(leaked=leaked):
                entries = _valid_vsix_entries()
                entries[leaked] = b"leaked"
                with tempfile.TemporaryDirectory() as td:
                    vsix = _write_vsix(Path(td) / "leaked.vsix", entries)
                    errors = vt.verify_vsix(vsix)
                    self.assertTrue(
                        any(leaked in err and "forbidden" in err.lower() for err in errors),
                        f"Expected forbidden leak error for {leaked}, got: {errors}",
                    )
                    err_buf = io.StringIO()
                    with redirect_stderr(err_buf):
                        rc = vt.main(["--verify-vsix", str(vsix)])
                    self.assertEqual(rc, 1)

    def test_catches_corrupt_vsix_zip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # Non-zip garbage bytes
            bad_zip = Path(td) / "not-a-zip.vsix"
            bad_zip.write_bytes(b"this is definitely not a zip archive")
            errors = vt.verify_vsix(bad_zip)
            self.assertTrue(
                any("corrupt" in err.lower() or "invalid" in err.lower() for err in errors),
                f"Expected corrupt zip error for garbage bytes, got: {errors}",
            )

            # Zip with corrupted CRC/payload
            corrupt_crc = _write_vsix(Path(td) / "bad-crc.vsix", _valid_vsix_entries())
            raw = bytearray(corrupt_crc.read_bytes())
            # Corrupt a byte inside the first local file entry payload
            raw[60] ^= 0xFF
            corrupt_crc.write_bytes(bytes(raw))
            errors_crc = vt.verify_vsix(corrupt_crc)
            self.assertTrue(
                any("corrupt" in err.lower() or "invalid" in err.lower() for err in errors_crc),
                f"Expected corrupt zip error for bad CRC, got: {errors_crc}",
            )

            # Missing VSIX path
            missing_vsix = Path(td) / "does-not-exist.vsix"
            errors_missing = vt.verify_vsix(missing_vsix)
            self.assertTrue(
                any("not found" in err.lower() for err in errors_missing),
                f"Expected not found error, got: {errors_missing}",
            )


if __name__ == "__main__":
    unittest.main()
