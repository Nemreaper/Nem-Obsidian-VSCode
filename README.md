# Nem Obsidian for VS Code

Make code easier to distinguish with matching high-contrast dark and light themes.

[Download the VSIX](https://github.com/Nemreaper/Nem-Obsidian-VSCode/releases/latest) · [Orca edition](https://github.com/Nemreaper/Nem-Obsidian-Orca)

### Nem Obsidian (Dark)

![VS Code with the Nem Obsidian theme showing Rust source in a dark editor, with bronze keywords, emerald strings and a matching file tree](images/preview-dark.png)

*Real VS Code capture with the released v1.0.0 VSIX, showing Rust source from [Nem Sim Coach](https://github.com/Nemreaper/Nem-Sim-Coach). Dark surfaces keep the editor, file tree and syntax in the same palette.*

### Nem Obsidian Light (Anti-Obsidian)

![VS Code with the Nem Obsidian Light theme showing the same Rust file on a white editor with dark ink](images/preview-light.png)

*The same file in the light variant: white surfaces, dark ink and deeper syntax colors.*

## Start here

1. Install [Visual Studio Code](https://code.visualstudio.com/), then download the `.vsix` from the release link above.
2. In Extensions, open the **…** menu and choose **Install from VSIX…**, then select the downloaded file.
3. Open **Color Theme** (`Ctrl+K Ctrl+T`) and choose **Nem Obsidian** or **Nem Obsidian Light**.

No custom `workbench.colorCustomizations` overrides are required. For the exact supported VS Code version, see `engines.vscode` in [package.json](package.json).

## Themes Included

- **Nem Obsidian (Dark):** Matte obsidian canvas (`#0F0F0F`), charcoal chrome (`#141414`), burnished bronze sidebar and headings (`#CD7F32` / `#E09548`), deep `#0A0A0A` terminal and code wells, emerald strings and inline code (`#50C878`), AA-lifted cerulean constants and links (`#2A8DCF`), soft crimson errors (`#E06C6C`), custom semantic highlighting, 6-level palette-matched bracket pairs, and VS Code 1.149 Modern UI token coverage.
- **Nem Obsidian Light (Anti-Obsidian):** Pure `#FFFFFF` paper canvas, `#F2F2F2` chrome, crisp `#141414` obsidian ink (`18.42:1`), literal `#141414` dark obsidian shards with `#E09548` bronze text (`7.51:1`) on focused selections, Activity Bar active icon, primary buttons, and badges, `#F4EFE9` active editor line, `#A24D00` burnt-orange keywords and headings, `#823900` functions and types, `#007A33` emerald strings, `#0067A5` cerulean constants, and an AA-calibrated Light terminal palette.

## Credits

Palette inspired by the [Orange](https://obsidian.md) Obsidian theme by Alex Frangiamore, expanded and calibrated by David Kellogg for VS Code and Orca.
