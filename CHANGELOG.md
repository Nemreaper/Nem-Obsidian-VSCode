# Changelog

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
