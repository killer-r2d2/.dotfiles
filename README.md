# .dotfiles

Personal dotfiles managed with [GNU Stow](https://www.gnu.org/software/stow/).

## What's included

| File | Description |
|---|---|
| `.zshrc` | Zsh config (Oh My Zsh + Powerlevel10k) |
| `.zprofile` | Shell profile (Homebrew) |
| `.gitconfig` | Git user config |
| `.p10k.zsh` | Powerlevel10k theme config |
| `.config/ghostty/config` | Ghostty terminal config |
| `Brewfile` | Homebrew packages, casks, VS Code extensions |
| `Makefile` | Setup automation |

## New machine setup

### 1. Install prerequisites

```bash
xcode-select --install
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
eval "$(/opt/homebrew/bin/brew shellenv)"
brew install stow make
```

### 2. Clone and install

```bash
git clone https://github.com/killer-r2d2/.dotfiles.git ~/.dotfiles
cd ~/.dotfiles
make install
```

This will:
- Install Oh My Zsh + Powerlevel10k
- Install all Homebrew packages, casks, and VS Code extensions
- Symlink all dotfiles into `~/`
- Install Node.js v24 via nvm
- Install Python 3.11.5 via pyenv

### 3. Restart your terminal

## Commands

| Command | Description |
|---|---|
| `make install` | Full setup on a fresh Mac |
| `make brew` | Install/update Homebrew packages |
| `make link` | Symlink dotfiles into `~/` |
| `make unlink` | Remove symlinks |
| `make node` | Install Node.js via nvm |
| `make python` | Install Python via pyenv |
| `make omz` | Install Oh My Zsh + Powerlevel10k |

## Updating the Brewfile

After installing or removing packages:

```bash
cd ~/.dotfiles
brew bundle dump --file=Brewfile --force
git add Brewfile && git commit -m "update Brewfile"
```
