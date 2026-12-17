# Nem Obsidian for VS Code

High-contrast dark and Anti-Obsidian light themes for Visual Studio Code.

[VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=Nemreaper.nem-obsidian) · [Open VSX](https://open-vsx.org/extension/Nemreaper/nem-obsidian) · [GitHub Releases](https://github.com/Nemreaper/Nem-Obsidian-VSCode/releases/latest) · [Orca edition](https://github.com/Nemreaper/Nem-Obsidian-Orca)

![Illustrated Nem Obsidian dark and light VS Code windows](images/cover.png)

*Illustration of the dark and light themes in VS Code, built from the real theme colors. Real captures are under Screenshots.*

<details>
<summary>Screenshots</summary>

### Nem Obsidian (Dark)

![VS Code with the Nem Obsidian theme showing Rust source in a dark editor, with bronze keywords, emerald strings and a matching file tree](images/preview-dark.png)

*Real VS Code capture with the released v1.0.0 VSIX, showing Rust source from [Nem Sim Coach](https://github.com/Nemreaper/Nem-Sim-Coach). Dark surfaces keep the editor, file tree and syntax in the same palette.*

### Nem Obsidian Light (Anti-Obsidian)

![VS Code with the Nem Obsidian Light theme showing the same Rust file on a white editor with dark ink](images/preview-light.png)

*The same file in the light variant: white surfaces, dark ink and deeper syntax colors.*

</details>

## Download and install

Requires [Visual Studio Code](https://code.visualstudio.com/) **1.85.0 or newer** (see `engines.vscode` in [package.json](package.json)).

### VS Code Marketplace (auto-updates)

Install from the [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=Nemreaper.nem-obsidian), search **Nem Obsidian** (`Nemreaper.nem-obsidian`) in VS Code Extensions (`Ctrl+Shift+X`), or run:

```sh
code --install-extension Nemreaper.nem-obsidian
```

### Open VSX Registry (auto-updates for VS Code forks)

For Cursor, Windsurf, VSCodium, and other Open VSX editors, install from [Open VSX](https://open-vsx.org/extension/Nemreaper/nem-obsidian) or search **Nem Obsidian** (`Nemreaper.nem-obsidian`) in the Extensions panel.

### Manual VSIX install (fallback)

1. Download the `.vsix` package (and optional `SHA256SUMS.txt`) from [GitHub Releases](https://github.com/Nemreaper/Nem-Obsidian-VSCode/releases/latest).
2. In Extensions, open the **...** menu, choose **Install from VSIX...**, and select the downloaded file.

## Usage

Open **Color Theme** (`Ctrl+K Ctrl+T`) and pick **Nem Obsidian** or **Nem Obsidian Light**. No `workbench.colorCustomizations` overrides are needed.

### What's included

- **Nem Obsidian (Dark):** Matte `#0F0F0F` canvas, `#141414` charcoal chrome, `#CD7F32` / `#E09548` bronze accents, `#0A0A0A` terminal and code wells, `#50C878` emerald strings, `#2A8DCF` cerulean constants, `#E06C6C` crimson errors, custom semantic highlighting, and 6-level palette-matched bracket pairs.
- **Nem Obsidian Light (Anti-Obsidian):** Pure `#FFFFFF` paper canvas, `#F2F2F2` chrome, `#141414` obsidian ink (`18.42:1`), dark `#141414` active shards with `#E09548` bronze text (`7.51:1`), `#F4EFE9` active editor line, `#A24D00` burnt-orange keywords, `#823900` functions and types, `#007A33` emerald strings, `#0067A5` cerulean constants, and an AA-calibrated Light terminal palette.

## More Nem projects

**Editor Themes & Orca Plugins:**
- [Nem Obsidian for Orca](https://github.com/Nemreaper/Nem-Obsidian-Orca) · [Nem Obsidian for VS Code](https://github.com/Nemreaper/Nem-Obsidian-VSCode) · [Nem Voice for Orca](https://github.com/Nemreaper/Nem-Orca-Voice-Plugin)

**WoW Addons & Tools**:
- [Nem: DPS Alerts](https://github.com/Nemreaper/NemDpsAlerts) · [Nem: Tank Alerts](https://github.com/Nemreaper/NemTankAlerts) · [Nem: Healer Alerts](https://github.com/Nemreaper/NemHealerAlerts) · [Nem: Pet Alerts](https://github.com/Nemreaper/NemPetAlerts) · [Nem: UI Swap](https://github.com/Nemreaper/NemUISwap)
- [Nem WoW Keybinds](https://github.com/Nemreaper/Nem-WoW-Keybinds) · [Nem Sim Coach](https://github.com/Nemreaper/Nem-Sim-Coach) · [Nem PvP Coach](https://github.com/Nemreaper/Nem-PvP-Coach) · [Nem: Blitz Caller](https://github.com/Nemreaper/Nem-Blitz-Caller)

## Credits

Palette inspired by the [Orange](https://obsidian.md) Obsidian theme by Alex Frangiamore, expanded and calibrated by Nemreaper for VS Code and Orca.
