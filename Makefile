.PHONY: install link unlink brew node python claude all

all: brew link node python
	@echo "Done! Restart your terminal."

# Install Homebrew if missing, then install all packages
brew:
	@command -v brew >/dev/null || /bin/bash -c "$$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
	brew bundle install --file=Brewfile

# Symlink all dotfiles into ~/
link:
	stow -v -d $(HOME)/.dotfiles -t $(HOME) .

# Remove symlinks
unlink:
	stow -v -D -d $(HOME)/.dotfiles -t $(HOME) .

# Install Node.js via nvm
node:
	@command -v nvm >/dev/null 2>&1 || curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
	@bash -c 'source $$HOME/.nvm/nvm.sh && nvm install 24'

# Install Python via pyenv
python:
	@command -v pyenv >/dev/null || echo "Install pyenv first: brew install pyenv"
	pyenv install -s 3.11.5
	pyenv global 3.11.5

# Install Oh My Zsh + Powerlevel10k
omz:
	@[ -d "$(HOME)/.oh-my-zsh" ] || sh -c "$$(curl -fsSL https://raw.github.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended
	@[ -d "$(HOME)/.oh-my-zsh/custom/themes/powerlevel10k" ] || git clone --depth=1 https://github.com/romkatv/powerlevel10k.git $(HOME)/.oh-my-zsh/custom/themes/powerlevel10k

# Symlink Claude Code config
claude:
	ln -sf $(HOME)/.dotfiles/.claude/CLAUDE.md $(HOME)/.claude/CLAUDE.md
	ln -sf $(HOME)/.dotfiles/.claude/settings.json $(HOME)/.claude/settings.json
	ln -sf $(HOME)/.dotfiles/.claude/settings.local.json $(HOME)/.claude/settings.local.json

# Full setup on a fresh Mac
install: omz brew link node python claude
	@echo "Setup complete! Restart your terminal."
