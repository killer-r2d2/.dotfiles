# Technology Stack

**Analysis Date:** 2026-03-28

## Languages

**Primary:**
- Zsh - Shell configuration, primary user shell (`~/.zshrc`, `~/.zprofile`)
- Makefile - Setup automation (`Makefile`)

**Managed via version managers (for development work):**
- Go - Installed via Homebrew (`Brewfile` line 4), with `gopls` and `staticcheck` tooling
- PHP 8.3 / 8.4 - Installed via Homebrew (`Brewfile` lines 5-6), PHP 8.3 is the linked default
- Python 3.11.5 - Managed via pyenv (`Makefile` python target)
- Node.js v24 - Managed via nvm (`Makefile` node target)

## Runtime

**Environment:**
- macOS (Apple Silicon) - Homebrew at `/opt/homebrew` (``.zprofile`` line 2)
- Zsh shell with Oh My Zsh framework

**Package Manager:**
- Homebrew - System-level packages, casks, and VS Code extensions
- Lockfile: `Brewfile.lock.json` (gitignored)

**Language-specific version managers:**
- nvm v0.40.1 - Node.js version management (`Makefile` line 21, `.zshrc` lines 111-112)
- pyenv - Python version management (installed via Homebrew, `Makefile` lines 26-28)
- Composer - PHP dependency management (installed via Homebrew, `Brewfile` line 3)
- uv - Fast Python package installer (installed via Homebrew, `Brewfile` line 13)

## Frameworks

**Shell:**
- Oh My Zsh - Zsh framework with plugin system (``.zshrc`` line 12)
  - Theme: Powerlevel10k (``.zshrc`` line 18, config at ``.p10k.zsh``)
  - Plugins: `git` (``.zshrc`` line 80)

**Dotfile Management:**
- GNU Stow - Symlink farm manager (`Brewfile` line 8, `Makefile` lines 13-17)
  - Stow source: `~/.dotfiles`
  - Stow target: `~/`
  - Ignore patterns: ``.stow-local-ignore``

## Key Dependencies

**CLI Tools (Homebrew formulae):**
- `btop` - System resource monitor
- `superfile` - Terminal file manager
- `tmux` - Terminal multiplexer
- `tree` - Directory listing
- `tesseract` - OCR engine
- `stow` - Symlink manager (critical for dotfiles)
- `atlassian/acli/acli` - Atlassian CLI (from custom tap `atlassian/acli`)

**Desktop Applications (Homebrew casks):**
- Ghostty - GPU-accelerated terminal emulator (`Brewfile` line 18, config at `.config/ghostty/config`)
- Claude Code - Anthropic AI coding assistant (`Brewfile` line 15)
- Codex - OpenAI coding tool (`Brewfile` line 16)
- JetBrains Mono Nerd Font - Development font (`Brewfile` line 17)

**Go Tools:**
- `gopls` - Go language server (`Brewfile` line 57)
- `staticcheck` - Go static analysis (`Brewfile` line 58)

## Editors

**Primary:** Cursor (VS Code fork) - Set as `$EDITOR` in `.zshrc` line 92

**VS Code Extensions (managed via Brewfile):**
- PHP: Intelephense, PHP Tools suite (Devsense), Composer, Kirby snippets
- JavaScript/TypeScript: Prettier, Auto Rename Tag, Pretty TS Errors, Next.js snippets
- Vue/Nuxt: Volar, Nuxt MDC, Vue theme
- Go: Official Go extension
- Tailwind CSS: Official extension
- Docker: Docker extension, Remote Containers
- Git: GitLens, GitHub Pull Requests, Live Share
- AI: GitHub Copilot + Copilot Chat, AWS CodeWhisperer
- Testing: Playwright
- Data: Prisma, YAML support
- i18n: i18n Ally, Lokalise
- UI: Fluent Icons, vscode-icons, Error Lens, TODO Highlight, Lottie

**Additional AI Tools (in PATH):**
- LM Studio CLI - Local LLM inference (``.zshrc`` line 115)
- OpenCode - AI coding tool (``.zshrc`` line 120)

## Configuration

**Shell Configuration:**
- `.zprofile` - Homebrew shell environment init
- `.zshrc` - Oh My Zsh, Powerlevel10k, nvm, PATH additions, ulimit settings
- `.p10k.zsh` - Powerlevel10k prompt theme (89K, auto-generated)

**Git Configuration:**
- `.gitconfig` - User identity, pull rebase strategy

**Terminal Configuration:**
- `.config/ghostty/config` - Font set to JetBrains Mono Nerd Font Mono

**System Tuning:**
- File descriptor limit raised to 65536 for dev servers (`.zshrc` line 123)

## Platform Requirements

**Development:**
- macOS (Apple Silicon / ARM64)
- Xcode Command Line Tools (prerequisite for Homebrew)
- Internet access for initial setup (Homebrew, nvm, Oh My Zsh, Powerlevel10k)

**Setup Automation:**
- `make install` - Full fresh-machine setup (Oh My Zsh, Homebrew, symlinks, Node.js, Python)
- `make all` - Homebrew + symlinks + Node.js + Python (no Oh My Zsh reinstall)

---

*Stack analysis: 2026-03-28*
