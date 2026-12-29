# Changelog

## v1.1.1 — 2026-12-29

- Expanded theme coverage to 428 color keys in full Dark/Light parity (`+18` worthwhile R9/Round 3 tokens, skipping noise keys).
- Fixed Explorer focus box styling with `list.focusOutline: #4A4A4A` and a borderless `#333333` selected pill via `list.focusAndSelectionOutline: #333333`.
- Refined chrome surfaces with seamless `#333333` structural dividers, clean rule-free sidebar/overview ruler/active line styling, and neutral charcoal surfaces.
- Matched exact Obsidian breadcrumb, status-bar, and ribbon luminance (`#CCCCCC` / `#B3B3B3` / `#9B9B9B`) alongside link-safe `#CD7F3220` selection highlighting.
- Polished Markdown punctuation `tokenColors` (`V20–V22`) and expanded automated WCAG 2.1 contrast validation to `59 UI + 7 semantic` checks per theme.

## v1.1.0 — 2026-12-28

- Added 58 new VS Code 1.151+ theme color tokens (`352 -> 410` total across Dark and `O4 — True Anti-Obsidian` Light with exact Dark/Light parity), covering `agents*`, `surface.*`, `tab.selected*`, and `statusBarItem.*` (including `statusBarItem.errorHoverForeground`).
- Extended `Scripts/validate_themes.py` and unit tests with WCAG 2.1 `>= 4.5:1` contrast validation across all new UI pairs (`45 UI + 7 semantic` checks per theme).

## 1.0.5 — 2026-12-24

- Improved debugging status bar contrast to WCAG AA+ in both Dark (`#0A2030` background / `#CCCCCC` foreground) and Light (`#E8F1F7` background / `#141414` foreground) themes.
- Added `list.activeSelectionIconForeground` (`#E09548`) so selected outline and sidebar icons stay legible against active selection backgrounds.
- Lowered diff editor inserted/removed line and text highlight opacity in both themes to keep diff foreground text clear.
- Added base `variable.language` scope coverage alongside language-specific `self`/`this` highlighting rules.
- Added `editor.stackFrameHighlightBackground` for paused debug lines in both Dark and Light themes.
- Added Git decoration colors for staged modified, staged deleted, and renamed files.
- Removed the unused `sideBarStickyScrollHover.background` key from both themes.
- Trimmed `.vsix` package size by excluding cover art, preview screenshots, and repository scripts in `.vscodeignore`.
- Added automated theme JSON, parity, and WCAG contrast validation (`.github/workflows/validate.yml`) and hardened `.github/workflows/publish.yml` packaging checks.

## 1.0.4 — 2026-12-19

- Switched `.github/workflows/publish.yml` to Visual Studio Marketplace Trusted Publishing (GitHub Actions OIDC via `@vscode/vsce --oidc` and `id-token: write`), removing the `VSCE_PAT` secret dependency. No theme changes.

## 1.0.3 — 2026-12-19

- Added automated GitHub Actions release pipeline (`.github/workflows/publish.yml`) for VSIX packaging, archive verification, `SHA256SUMS.txt` checksums, GitHub Release asset attachment, and VS Code Marketplace / Open VSX publishing.
- Updated `package.json` with a `qna` issues link and `.vscodeignore` to exclude `dist/**` build artifacts.
- Updated `README.md` with VS Code Marketplace, Open VSX, and checksum-verified VSIX install instructions, and removed the unused Discord invite link. No theme changes.

## 1.0.2 — 2026-12-16

- Author shown as Nemreaper, Nem Voice linked in More Nem projects, and a leaner package without repository tooling files. No theme changes.

## 1.0.1 — 2026-12-16

- Marketplace page: new illustrated dark and light cover as the hero image. Theme colors are unchanged.

## 1.0.0 — 2026-12-12

- Initial **Nem Obsidian** release for VS Code with **Nem Obsidian** (Dark) and **Nem Obsidian Light** (Anti-Obsidian Ink & Dark Shards).
- Baked all Obsidian-matched chrome refinements directly into the theme so zero user `workbench.colorCustomizations` overrides are required.
- Calibrated all 35 Dark and 35 Light TextMate rules, semantic token colors, 6-level bracket pair colors, and both 16-color terminal palettes to WCAG AA contrast.
- Fixed Markdown list highlighting so only bullet/list markers highlight in bronze while list body copy remains neutral (`#CCCCCC` Dark / `#141414` Light), matching live Obsidian.
