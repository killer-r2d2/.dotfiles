# Architecture

**Analysis Date:** 2026-03-28

## Pattern Overview

**Overall:** GNU Stow-based dotfiles with Makefile automation

**Key Characteristics:**
- The entire repository root IS the stow package -- every dotfile at the root mirrors its target location relative to `$HOME`
- GNU Stow creates symlinks from `~/.dotfiles/<file>` to `~/<file>`, preserving directory structure (e.g., `.config/ghostty/config` symlinks correctly)
- Non-config files (Makefile, Brewfile, README.md) are excluded from symlinking via `.stow-local-ignore`
- Homebrew `Brewfile` is the single source of truth for all system packages, casks, VS Code extensions, and Go tools
- A `Makefile` orchestrates the full bootstrap sequence for fresh macOS machines

## Deployment Mechanism (GNU Stow)

**How symlinking works:**

GNU Stow treats the dotfiles repo root as a "package." Running `stow -d ~/.dotfiles -t ~ .` creates symlinks in `$HOME` for every file in the repo that is NOT excluded by `.stow-local-ignore`.

**Stow command (from `Makefile`):**
```makefile
link:
	stow -v -d $(HOME)/.dotfiles -t $(HOME) .

unlink:
	stow -v -D -d $(HOME)/.dotfiles -t $(HOME) .
```

**Excluded from symlinking (`.stow-local-ignore`):**
- `.git`, `.gitignore`
- `Brewfile`, `Brewfile.lock.json`
- `Makefile`
- `README.md`, `LICENSE`
- `.stow-local-ignore` itself

**Result:** After `make link`, the home directory contains symlinks like:
- `~/.zshrc` -> `~/.dotfiles/.zshrc`
- `~/.gitconfig` -> `~/.dotfiles/.gitconfig`
- `~/.config/ghostty/config` -> `~/.dotfiles/.config/ghostty/config`

## Layers

**Shell Layer:**
- Purpose: Configure the Zsh shell environment
- Location: `.zshrc`, `.zprofile`, `.p10k.zsh`
- Load order: `.zprofile` (login shell, sets up Homebrew PATH) -> `.zshrc` (interactive shell, loads Oh My Zsh, plugins, prompt, aliases, PATH additions)
- `.zshrc` sources `.p10k.zsh` for Powerlevel10k prompt theming

**Git Layer:**
- Purpose: Git identity and behavior defaults
- Location: `.gitconfig`
- Contains: User name/email, pull rebase strategy

**Terminal Layer:**
- Purpose: Terminal emulator appearance
- Location: `.config/ghostty/config`
- Contains: Font configuration (JetBrainsMono Nerd Font Mono)

**Package Management Layer:**
- Purpose: Declarative system dependencies
- Location: `Brewfile`
- Contains: Homebrew formulae, casks, VS Code extensions, Go tools
- Managed via: `brew bundle dump --file=Brewfile --force`

**Automation Layer:**
- Purpose: Bootstrap and maintenance commands
- Location: `Makefile`
- Contains: Targets for full install, linking, package installation, language runtimes

## Bootstrap Flow (Fresh Machine)

**`make install` executes these targets in order:**

1. **`omz`** - Installs Oh My Zsh (if missing) and clones Powerlevel10k theme
2. **`brew`** - Installs Homebrew (if missing), then runs `brew bundle install --file=Brewfile`
3. **`link`** - Runs GNU Stow to symlink all dotfiles into `$HOME`
4. **`node`** - Installs nvm (if missing), then installs Node.js v24
5. **`python`** - Installs Python 3.11.5 via pyenv, sets it as global default

**Prerequisites (manual):**
- `xcode-select --install`
- Homebrew installation
- `brew install stow make`

## Shell Initialization Chain

**`.zprofile` (login shell):**
1. Evaluates Homebrew shellenv (`/opt/homebrew/bin/brew shellenv`) to set PATH, HOMEBREW_PREFIX, etc.

**`.zshrc` (interactive shell):**
1. Sources Powerlevel10k instant prompt cache
2. Sets `ZSH_THEME="powerlevel10k/powerlevel10k"`
3. Loads Oh My Zsh with `git` plugin
4. Sets `EDITOR='cursor'`
5. Sources `.p10k.zsh` for prompt configuration
6. Loads nvm
7. Adds LM Studio CLI to PATH
8. Adds opencode to PATH
9. Sets `ulimit -n 65536` for dev server file descriptors

## Entry Points

**`Makefile`:**
- Location: `Makefile`
- Triggers: Manual invocation (`make install`, `make link`, etc.)
- Responsibilities: Full system bootstrap, symlinking, package management

**`.zshrc`:**
- Location: `.zshrc`
- Triggers: Every new interactive Zsh session
- Responsibilities: Shell environment, prompt, plugins, PATH, aliases

## Error Handling

**Strategy:** Minimal -- guard clauses with `command -v` and directory existence checks

**Patterns:**
- `@command -v brew >/dev/null || /bin/bash -c ...` -- install only if missing
- `@[ -d "$(HOME)/.oh-my-zsh" ] || sh -c ...` -- clone only if directory absent
- `pyenv install -s` -- skip if version already installed
- `[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"` -- source only if file exists

## Cross-Cutting Concerns

**Font:** JetBrainsMono Nerd Font Mono is installed via Brewfile cask and referenced in Ghostty config. Powerlevel10k prompt also requires a Nerd Font.

**Version Managers:** Node.js managed by nvm (installed in Makefile, loaded in `.zshrc`). Python managed by pyenv (installed via Brewfile, configured in Makefile).

**Editor:** Cursor is the default editor (`EDITOR='cursor'` in `.zshrc`).

---

*Architecture analysis: 2026-03-28*
