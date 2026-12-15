# nem-obsidian-vscode — Agent Entry Point

VS Code color-theme extension **Nem Obsidian** (`Nemreaper.nem-obsidian`). It matches Nem Obsidian
for Orca and Obsidian's `Orange` workspace, with a dark theme and an Anti-Obsidian light theme.
Remote: `https://github.com/Nemreaper/nem-obsidian-vscode.git`, branch `main`.

## Layout

| Path | Role |
|---|---|
| `package.json` | Extension manifest (`contributes.themes`, publisher, version, engines) |
| `themes/nem-obsidian-dark-color-theme.json` | Dark theme (`vs-dark`) |
| `themes/nem-obsidian-light-color-theme.json` | Light theme (`vs`) |
| `images/` | Extension icon and README preview screenshots |
| `.vscodeignore` | Files excluded from the packaged `.vsix` |
| `README.md`, `CHANGELOG.md` | Marketplace page and release history |

`*.vsix` files are build output and git-ignored.

## Package and install

There is no build script, test suite, or `node_modules`. The theme JSON is the product.

```sh
npx @vscode/vsce package                        # writes nem-obsidian-<version>.vsix
code --install-extension nem-obsidian-<version>.vsix
```

Validate by checking that both theme files parse as JSON (VS Code theme files allow comments) and
that each `contributes.themes[].path` exists. Then pick the theme with Color Theme
(`Ctrl+K Ctrl+T`) and look at it.

## Repo rules

1. **Palette parity.** Colors are shared with `../nem-obsidian-orca` and the Orange Obsidian theme
   backup in `Nem-Hub/Obsidian/themes/`. A palette change here needs the matching change there.
2. Keep light-theme text and accent pairs at WCAG AA contrast or better.
3. For a release, bump `version` in `package.json`, add a `CHANGELOG.md` entry, and update the
   `.vsix` filename in `README.md`.
4. Marketplace publishing is outward-facing. Do it only when David asks.

## Workspace routing

Part of David's AI workspace. The Nem-Hub is the master router:
`C:\Users\David\Documents\Nem-Projects\Nem-Hub\index.md` (workspace map) ·
`C:\Users\David\Documents\Nem-Projects\Nem-Hub\AGENTS.md` (skills and house rules).
