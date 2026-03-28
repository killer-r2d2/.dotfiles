# Codebase Structure

**Analysis Date:** 2026-03-28

## Directory Layout

```
.dotfiles/
├── .config/
│   └── ghostty/
│       └── config              # Ghostty terminal emulator config
├── .planning/
│   └── codebase/               # GSD planning documents (not stowed)
├── .gitconfig                  # Git user identity and preferences
├── .gitignore                  # Git ignore rules (Brewfile.lock.json, .DS_Store)
├── .p10k.zsh                   # Powerlevel10k prompt theme config (~90KB, wizard-generated)
├── .stow-local-ignore          # Files excluded from GNU Stow symlinking
├── .zprofile                   # Zsh login shell profile (Homebrew PATH)
├── .zshrc                      # Zsh interactive shell config (Oh My Zsh, plugins, aliases)
├── Brewfile                    # Declarative Homebrew packages, casks, VS Code extensions
├── Makefile                    # Bootstrap and maintenance automation
└── README.md                   # Setup instructions and command reference
```

## Directory Purposes

**`.config/`:**
- Purpose: XDG-style application configuration
- Contains: Subdirectories for apps that use `~/.config/` convention
- Key files: `ghostty/config` (terminal font settings)
- Stow behavior: Symlinked as `~/.config/ghostty/config`, preserving nested structure

**`.planning/`:**
- Purpose: GSD planning and codebase analysis documents
- Contains: Markdown analysis files
- Generated: Yes (by GSD tooling)
- Committed: Yes
- Not stowed (lives inside `.git`-tracked repo but `.stow-local-ignore` does not need to exclude it since `.planning` is not a dotfile target)

## Key File Locations

**Entry Points:**
- `Makefile`: Primary entry point for all setup and maintenance operations
- `.zshrc`: Shell session entry point, loaded on every interactive terminal

**Configuration (Stowed to $HOME):**
- `.zshrc`: Shell config -- Oh My Zsh, Powerlevel10k, plugins, PATH, editor, ulimit
- `.zprofile`: Login shell profile -- Homebrew shellenv initialization
- `.p10k.zsh`: Powerlevel10k prompt appearance (lean style, 1-line, transient prompt)
- `.gitconfig`: Git user name, email, pull rebase strategy
- `.config/ghostty/config`: Ghostty terminal font family

**Infrastructure (NOT stowed):**
- `Brewfile`: All Homebrew formulae, casks, VS Code extensions, Go tools
- `Makefile`: Targets: `install`, `brew`, `link`, `unlink`, `node`, `python`, `omz`
- `.stow-local-ignore`: Regex patterns for files Stow should skip
- `.gitignore`: Ignores `Brewfile.lock.json` and `.DS_Store`
- `README.md`: Setup docs and command reference

## File Details

**`Brewfile`:**
- 1 tap: `atlassian/acli`
- 13 formulae: btop, composer, go, php@8.3, php@8.4, pyenv, stow, superfile, tesseract, tmux, tree, uv, acli
- 3 casks: claude-code, codex, font-jetbrains-mono-nerd-font, ghostty
- 37 VS Code extensions
- 2 Go tools: gopls, staticcheck
- Update with: `brew bundle dump --file=Brewfile --force`

**`Makefile`:**
- `make install`: Full fresh-machine setup (omz + brew + link + node + python)
- `make brew`: Install Homebrew if missing, then `brew bundle install`
- `make link`: Run GNU Stow to create symlinks
- `make unlink`: Remove all Stow-created symlinks
- `make node`: Install nvm + Node.js v24
- `make python`: Install Python 3.11.5 via pyenv
- `make omz`: Install Oh My Zsh + Powerlevel10k theme
- `make all`: brew + link + node + python (no omz)

**`.stow-local-ignore`:**
- Uses regex patterns (not globs) to exclude non-config files from symlinking
- Excludes: `.git`, `.gitignore`, `Brewfile`, `Brewfile.lock.json`, `Makefile`, `README.md`, `LICENSE`, `.stow-local-ignore`

**`.zshrc` PATH additions:**
- `/Users/rki02/.lmstudio/bin` (LM Studio CLI)
- `/Users/rki02/.opencode/bin` (opencode)
- nvm loaded from `$HOME/.nvm/nvm.sh`

## Naming Conventions

**Files:**
- Dotfiles: Standard Unix dotfile names (`.zshrc`, `.gitconfig`, `.zprofile`)
- Config dirs: Follow XDG convention (`.config/<app>/config`)
- Infrastructure: Capitalized names (`Makefile`, `Brewfile`, `README.md`)

**Stow ignore patterns:**
- Regex syntax (backslash-escaped dots): `\.git`, `Brewfile\.lock\.json`

## Where to Add New Code

**New dotfile (e.g., `.tmux.conf`):**
- Place at repo root: `.dotfiles/.tmux.conf`
- Run `make link` to symlink it to `~/.tmux.conf`
- No changes to `.stow-local-ignore` needed (it only lists exclusions)

**New XDG app config (e.g., nvim):**
- Create directory: `.dotfiles/.config/nvim/`
- Place config files inside: `.dotfiles/.config/nvim/init.lua`
- Run `make link` to symlink to `~/.config/nvim/init.lua`

**New infrastructure file (not to be symlinked):**
- Place at repo root
- Add a regex pattern to `.stow-local-ignore` to exclude it from stowing

**New Homebrew package:**
- Install the package manually, then run `brew bundle dump --file=Brewfile --force`
- Commit the updated `Brewfile`

**New Makefile target:**
- Add to `Makefile` following existing pattern (guard clause + install command)
- Add target name to `.PHONY` declaration on line 1
- If it should run during fresh setup, add it as a dependency of `install`

## Special Directories

**`.git/`:**
- Purpose: Git version control
- Generated: Yes
- Committed: N/A (is the VCS itself)

**`.planning/codebase/`:**
- Purpose: GSD codebase analysis documents
- Generated: Yes (by GSD mapping)
- Committed: Yes

---

*Structure analysis: 2026-03-28*
