# Coding Conventions

**Analysis Date:** 2026-03-28

## Repository Pattern

**Management Tool:** GNU Stow
- The entire repo root is the stow package. Running `stow .` from `~/.dotfiles` symlinks all non-ignored files into `$HOME`.
- Files that should NOT be symlinked are listed in `.stow-local-ignore`.

**Key Principle:** The directory structure inside this repo mirrors the home directory layout exactly. A file at `.dotfiles/.config/ghostty/config` becomes `~/.config/ghostty/config`.

## File Organization

**Root-level dotfiles (symlinked to `~/`):**
- `.zshrc` - Shell configuration
- `.zprofile` - Shell profile (early PATH setup)
- `.gitconfig` - Git user/settings
- `.p10k.zsh` - Powerlevel10k prompt theme

**Nested config directories (symlinked to `~/.config/`):**
- `.config/ghostty/config` - Terminal emulator settings

**Repo-only files (excluded from stow via `.stow-local-ignore`):**
- `Brewfile` - Homebrew package manifest
- `Makefile` - Setup automation
- `README.md` - Documentation
- `.gitignore` - Git ignore rules
- `.stow-local-ignore` - Stow exclusion list
- `LICENSE` - License file (listed but not present yet)

## Naming Patterns

**Files:**
- Dotfiles use their standard names with leading dot: `.zshrc`, `.gitconfig`, `.p10k.zsh`
- Repo management files use PascalCase or standard names: `Brewfile`, `Makefile`, `README.md`
- Config files in `.config/` subdirectories use the name `config` (no extension), following XDG conventions

**Directories:**
- Hidden directories for XDG-style configs: `.config/ghostty/`
- Hidden directories for repo tooling: `.planning/`, `.git/`

## Shell Config Style (`.zshrc`)

**Section ordering in `.zshrc`:**
1. Powerlevel10k instant prompt (must be first)
2. Oh My Zsh path and theme configuration
3. Oh My Zsh plugin list
4. `source $ZSH/oh-my-zsh.sh`
5. User configuration (EDITOR, etc.)
6. Aliases (currently commented out / empty)
7. P10k source
8. Tool-specific PATH additions (nvm, lmstudio, opencode)
9. System tuning (`ulimit`)

**Comment style:**
- Use `#` comments with a space after the hash
- Section headers use a plain `#` comment, no special delimiters
- Tool-added blocks use marker comments: `# Added by LM Studio CLI (lms)` / `# End of LM Studio CLI section`
- Commented-out options retain the Oh My Zsh template format

**Environment variables:**
- Use `export` for variables needed by child processes: `export EDITOR='cursor'`
- Use bare assignment for shell-only variables: `ZSH_THEME="powerlevel10k/powerlevel10k"`
- PATH modifications use `export PATH=...:$PATH` pattern

**Plugin declaration:**
- Single line format: `plugins=(git)`

## Git Config Style (`.gitconfig`)

**Format:** Standard INI with tab indentation for values under section headers.
- `[section]` headers on their own line
- Values indented with one tab: `\tkey = value`
- Pull strategy set to rebase: `rebase = true`

## Brewfile Style

**Ordering convention in `Brewfile`:**
1. `tap` entries (third-party taps)
2. `brew` entries (CLI formulae)
3. `cask` entries (GUI applications)
4. `vscode` entries (VS Code extensions)
5. `go` entries (Go packages)

**Formatting:**
- One package per line
- No blank lines between entries within a category
- Options use Ruby hash syntax: `brew "php@8.3", link: true`
- Cask options: `cask "ghostty", args: { appdir: "~/Applications" }`

## Makefile Style

**Conventions in `Makefile`:**
- `.PHONY` declaration at top listing all targets
- `all` target runs the common subset (not full install): `brew link node python`
- Each target has a `#` comment on the line above describing what it does
- Idempotent checks before installs: `@command -v brew >/dev/null || ...`
- Directory existence checks: `@[ -d "$(HOME)/.oh-my-zsh" ] || ...`
- Use `@` prefix to suppress command echo for cleaner output
- Use `$(HOME)` for home directory references (not `~`)
- `install` target is the full fresh-machine setup, depends on: `omz brew link node python`

## Ghostty Config Style

**Format:** Simple `key = value` pairs, one per line.
- Located at `.config/ghostty/config`
- String values quoted with double quotes: `font-family = "JetBrainsMono Nerd Font Mono"`

## Stow Ignore Pattern (`.stow-local-ignore`)

**Format:** One regex pattern per line (Perl regex syntax).
- Escape dots in filenames: `\.git`, `\.gitignore`
- Excludes repo management files that should not be symlinked to `$HOME`

## Adding New Configuration

**To add a new dotfile:**
1. Place the file in the repo at the path it should occupy relative to `$HOME`
2. If it should NOT be symlinked, add a regex entry to `.stow-local-ignore`
3. Run `make link` (or `stow -v -d $HOME/.dotfiles -t $HOME .`)

**To add a new Homebrew package:**
1. Install it with `brew install <package>`
2. Run `brew bundle dump --file=Brewfile --force` from the repo root
3. Commit the updated `Brewfile`

**To add a new Makefile target:**
1. Add the target name to the `.PHONY` list
2. Add a comment line above the target describing its purpose
3. Use idempotent checks (`@command -v ... >/dev/null || ...`)
4. Add to `install` dependency list if it should run on fresh setup

---

*Convention analysis: 2026-03-28*
