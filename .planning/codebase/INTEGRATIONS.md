# External Integrations

**Analysis Date:** 2026-03-28

## APIs & External Services

**Atlassian:**
- Atlassian CLI (`acli`) - Command-line interface for Jira/Confluence
  - Installed via: Custom Homebrew tap `atlassian/acli` (`Brewfile` lines 1, 14)
  - VS Code: Atlascode extension (`Brewfile` line 21)
  - Auth: Configured externally (not in dotfiles)

**GitHub:**
- VS Code extensions: GitHub Pull Requests, GitLens (`Brewfile` lines 28, 33)
- Git config: Pull rebase strategy enabled (`.gitconfig` line 5)
- Repository hosted at: `https://github.com/killer-r2d2/.dotfiles.git` (`README.md` line 31)

**AI Services:**
- GitHub Copilot + Copilot Chat - AI code completion in VS Code (`Brewfile` lines 31-32)
- AWS CodeWhisperer - AI coding in VS Code (`Brewfile` line 19)
- Claude Code - Anthropic AI assistant, installed as cask (`Brewfile` line 15)
- Codex - OpenAI coding tool, installed as cask (`Brewfile` line 16)
- LM Studio CLI - Local LLM inference, binary at `~/.lmstudio/bin` (`.zshrc` line 115)
- OpenCode - AI coding tool, binary at `~/.opencode/bin` (`.zshrc` line 120)

## Data Storage

**Databases:**
- Not configured in dotfiles (managed per-project)

**File Storage:**
- Local filesystem only
- Dotfiles stored in `~/.dotfiles`, symlinked to `~/` via GNU Stow

**Caching:**
- Powerlevel10k instant prompt cache at `${XDG_CACHE_HOME:-$HOME/.cache}/` (`.zshrc` lines 4-6)

## Authentication & Identity

**Git Identity:**
- User: Roger Killer (`.gitconfig` line 2)
- Email: killerroger4@gmail.com (`.gitconfig` line 3)

**Auth Providers:**
- No auth providers configured in dotfiles
- Service-specific auth (Atlassian, GitHub, AI tools) configured externally

## Monitoring & Observability

**System Monitoring:**
- `btop` - Terminal-based system resource monitor (`Brewfile` line 2)

**Logs:**
- No centralized logging configured (dotfiles repo, not a service)

## CI/CD & Deployment

**Hosting:**
- GitHub repository: `killer-r2d2/.dotfiles`

**CI Pipeline:**
- None detected

**Deployment:**
- Manual via `make install` on fresh machines
- Manual via `make link` / `make unlink` for symlink management

## Environment Configuration

**Required env vars:**
- None explicitly required (no `.env` files)
- `ZSH` - Set to `$HOME/.oh-my-zsh` (`.zshrc` line 12)
- `NVM_DIR` - Set to `$HOME/.nvm` (`.zshrc` line 111)
- `EDITOR` - Set to `cursor` (`.zshrc` line 92)

**PATH additions:**
- `/opt/homebrew/bin` and related - via `brew shellenv` (`.zprofile` line 2)
- `~/.lmstudio/bin` - LM Studio CLI (`.zshrc` line 115)
- `~/.opencode/bin` - OpenCode (`.zshrc` line 120)

**Secrets location:**
- No secrets stored in this repository
- `.gitignore` excludes `Brewfile.lock.json` and `.DS_Store` only

## External Install Scripts (fetched at setup time)

**Homebrew:**
- Source: `https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh`
- Used in: `Makefile` line 8

**nvm:**
- Source: `https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh`
- Used in: `Makefile` line 21

**Oh My Zsh:**
- Source: `https://raw.github.com/ohmyzsh/ohmyzsh/master/tools/install.sh`
- Used in: `Makefile` line 32

**Powerlevel10k:**
- Source: `https://github.com/romkatv/powerlevel10k.git` (shallow clone)
- Used in: `Makefile` line 33

## Webhooks & Callbacks

**Incoming:**
- None

**Outgoing:**
- None

---

*Integration audit: 2026-03-28*
