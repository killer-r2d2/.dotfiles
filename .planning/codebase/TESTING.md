# Testing Patterns

**Analysis Date:** 2026-03-28

## Test Framework

**Runner:** None

This is a dotfiles repository with no automated test suite, no test framework, and no CI/CD pipeline. Validation is manual and relies on idempotent Makefile targets.

## Validation Approach

**Strategy:** Idempotent make targets with guard clauses

The `Makefile` uses defensive checks that allow targets to be re-run safely without breaking anything. This is the closest thing to "testing" in this repo.

**Guard patterns in `Makefile`:**

```makefile
# Check if a command exists before installing
@command -v brew >/dev/null || /bin/bash -c "..."

# Check if a directory exists before cloning
@[ -d "$(HOME)/.oh-my-zsh" ] || sh -c "..."

# Skip install if version already present (pyenv -s flag)
pyenv install -s 3.11.5
```

**Stow conflict detection:**
- GNU Stow itself acts as a validator. Running `stow .` will error if a target file already exists and is NOT a symlink managed by stow.
- `make unlink` cleanly removes all symlinks before relinking.

## Linting

**Shell scripts:** No shellcheck or zsh linting configured.

**Makefile:** No linting.

**Brewfile:** No validation beyond `brew bundle install` succeeding.

## CI/CD

**Pipeline:** None configured.

No GitHub Actions, no pre-commit hooks, no automated checks on push.

## Manual Testing Checklist

When modifying this repo, validate by:

1. **Brewfile changes:** Run `brew bundle install --file=Brewfile` and verify no errors
2. **Stow/symlink changes:** Run `make unlink && make link` and verify symlinks with `ls -la ~/.zshrc`
3. **Shell config changes:** Open a new terminal tab and verify:
   - Prompt loads correctly (Powerlevel10k)
   - `echo $EDITOR` returns expected value
   - PATH contains expected entries
4. **Makefile changes:** Run the specific target and verify idempotency by running it twice
5. **Full validation:** Run `make install` on a clean user account or VM

## Coverage

**Requirements:** None enforced.

**What is effectively untested:**
- `.zshrc` syntax validity (no `zsh -n` check)
- `.gitconfig` correctness
- Ghostty config validity
- Brewfile dependency conflicts
- Stow ignore regex correctness

## Recommended Improvements

**Quick wins (if testing is desired):**

```bash
# Validate zsh syntax
zsh -n ~/.zshrc

# Validate Brewfile
brew bundle check --file=Brewfile

# Dry-run stow to check for conflicts
stow -n -v -d $HOME/.dotfiles -t $HOME .
```

These could be added as a `make check` target:

```makefile
check:
	@echo "Checking zsh syntax..."
	zsh -n .zshrc
	@echo "Checking stow (dry run)..."
	stow -n -v -d $(HOME)/.dotfiles -t $(HOME) .
	@echo "All checks passed."
```

---

*Testing analysis: 2026-03-28*
