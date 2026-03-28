# Codebase Concerns

**Analysis Date:** 2026-03-28

## Tech Debt

**Hardcoded paths in `.zshrc`:**
- Issue: Two PATH entries use absolute user-specific paths (`/Users/rki02/.lmstudio/bin` and `/Users/rki02/.opencode/bin`) instead of `$HOME`-relative paths.
- Files: `.zshrc` (lines 115, 120)
- Impact: Breaks portability if the username or home directory changes. These dotfiles cannot be reused on another machine with a different username without manual edits.
- Fix approach: Replace `/Users/rki02` with `$HOME` in all PATH exports. For example: `export PATH="$PATH:$HOME/.lmstudio/bin"`.

**Boilerplate comments in `.zshrc`:**
- Issue: The file is ~70% default Oh My Zsh template comments that add no value and obscure the actual configuration.
- Files: `.zshrc` (lines 8-107)
- Impact: Makes it harder to scan for actual config. Increases maintenance burden when reviewing changes.
- Fix approach: Strip all default OMZ comments, keep only active configuration lines with brief inline comments explaining non-obvious choices.

**Pinned nvm version in Makefile:**
- Issue: The `node` target pins nvm install script to `v0.40.1` which will go stale over time.
- Files: `Makefile` (line 21)
- Impact: May install an outdated nvm version with known bugs or missing features. No mechanism to check for updates.
- Fix approach: Either pin to `HEAD` (`https://raw.githubusercontent.com/nvm-sh/nvm/HEAD/install.sh`) or document a process for updating the version. Alternatively, add a comment with the date it was last verified.

**Pinned Python version:**
- Issue: Python target hardcodes `3.11.5` which is already outdated (3.12+ and 3.13+ are available).
- Files: `Makefile` (line 28)
- Impact: New machine setups get an old Python version. No `.python-version` file exists to communicate the expected version to pyenv automatically.
- Fix approach: Update to a current Python version. Consider adding a `.python-version` file to the repo so pyenv picks it up automatically.

**Node.js version 24 in Makefile:**
- Issue: `nvm install 24` installs Node.js v24 which, as of analysis date, is a current/unstable release. Most projects expect LTS versions.
- Files: `Makefile` (line 22)
- Impact: May cause compatibility issues with projects expecting LTS (v20 or v22). No `.nvmrc` file exists to set a default per-project or globally.
- Fix approach: Consider installing the current LTS version instead, or install both. Add an `.nvmrc` file to the dotfiles or document the rationale.

## Known Bugs

**`make python` fails silently if pyenv is missing:**
- Symptoms: The `python` target only prints a message ("Install pyenv first") but then continues to run `pyenv install` on the next line, which will fail with a command-not-found error.
- Files: `Makefile` (lines 27-29)
- Trigger: Run `make python` on a system without pyenv installed and without having run `make brew` first.
- Workaround: Run `make brew` first to install pyenv, or run `make install` which sequences correctly.
- Fix: Add a proper guard that exits the target if pyenv is not found, e.g., `@command -v pyenv >/dev/null || { echo "Install pyenv first: make brew"; exit 1; }`.

**`make node` nvm sourcing may fail in Make context:**
- Symptoms: The `node` target tries to source nvm inside a `bash -c` subshell, but `nvm` is a shell function that may not be available depending on the shell environment Make uses.
- Files: `Makefile` (lines 21-22)
- Trigger: Running `make node` when nvm was just installed in the same Make invocation.
- Workaround: Run `make node` a second time or restart the terminal first.

## Security Considerations

**Git identity uses personal email:**
- Risk: The `.gitconfig` sets `email = killerroger4@gmail.com` globally. This email will leak into all commits, including work or client repos.
- Files: `.gitconfig` (line 3)
- Current mitigation: None.
- Recommendations: Use conditional includes (`includeIf`) to set different identities per directory (e.g., `~/work/` vs `~/personal/`). Alternatively, remove the global email and force per-repo configuration.

**No GPG signing configured:**
- Risk: Commits are not signed, making it possible for anyone to impersonate the user by setting the same name/email.
- Files: `.gitconfig`
- Current mitigation: None.
- Recommendations: Configure `commit.gpgsign = true` and set up a GPG or SSH signing key.

**`.gitignore` is minimal:**
- Risk: Only `.DS_Store` and `Brewfile.lock.json` are ignored. If sensitive files are accidentally placed in the dotfiles directory (e.g., `.env`, SSH keys, tokens), they could be committed.
- Files: `.gitignore`
- Current mitigation: The `.stow-local-ignore` prevents some files from being symlinked, but does not prevent git from tracking them.
- Recommendations: Add common sensitive file patterns to `.gitignore`: `*.pem`, `*.key`, `.env*`, `id_rsa*`, `credentials*`, `*.secret`.

**Curl-pipe-to-shell pattern in Makefile:**
- Risk: Multiple targets (`brew`, `node`, `omz`) download and execute remote scripts via `curl | bash`. These are standard install methods but are vulnerable to supply-chain attacks or MITM if the connection is compromised.
- Files: `Makefile` (lines 8, 21, 32)
- Current mitigation: All URLs use HTTPS.
- Recommendations: This is an accepted pattern for these tools. Consider pinning script checksums for critical installs if paranoia level warrants it.

## Performance Bottlenecks

**NVM sourcing on every shell startup:**
- Problem: `.zshrc` sources `$NVM_DIR/nvm.sh` on every new shell, which adds 200-500ms to shell startup time.
- Files: `.zshrc` (lines 111-112)
- Cause: nvm is a large bash function that must parse its entire script on every shell invocation.
- Improvement path: Use lazy-loading (only load nvm when `nvm`, `node`, or `npm` commands are first invoked). The `zsh-nvm` plugin supports this with `NVM_LAZY_LOAD=true`. Alternatively, consider replacing nvm with `fnm` (Fast Node Manager) which is a compiled binary and loads instantly.

**Only one Oh My Zsh plugin enabled:**
- Problem: Only the `git` plugin is loaded, but the OMZ framework overhead is still incurred.
- Files: `.zshrc` (line 80)
- Cause: OMZ loads its entire framework regardless of plugin count.
- Improvement path: Not urgent, but if startup speed matters, consider useful plugins like `zsh-autosuggestions`, `zsh-syntax-highlighting`, or switching to a lighter plugin manager.

## Fragile Areas

**Stow symlink strategy:**
- Files: `Makefile` (lines 13, 17), `.stow-local-ignore`
- Why fragile: `stow .` symlinks the entire dotfiles root into `$HOME`. Any new file added to the repo (even temporarily) gets symlinked. The `.stow-local-ignore` must be kept in sync manually. If a new config directory is added (e.g., `.config/nvim/`), it may conflict with existing non-symlinked directories in `$HOME/.config/`.
- Safe modification: Always update `.stow-local-ignore` when adding non-dotfile files. Test with `stow -v -n` (dry run) before linking.
- Test coverage: None. No validation that symlinks are correct after `make link`.

**`.stow-local-ignore` missing `.planning` directory:**
- Files: `.stow-local-ignore`
- Why fragile: The `.planning/` directory used for codebase analysis will be symlinked into `$HOME` on `make link`, creating `~/.planning/` which is undesirable.
- Fix: Add `\.planning` to `.stow-local-ignore`.

## Scaling Limits

**Single-machine assumption:**
- Current capacity: macOS (Apple Silicon) only.
- Limit: The setup assumes `/opt/homebrew/` (ARM Mac), Homebrew, and macOS-specific tools. Cannot be used on Linux or Intel Macs without modification.
- Scaling path: Add OS detection in Makefile (`uname -s`), use conditional Brewfile or package lists, and handle Linux package managers.

## Dependencies at Risk

**Oh My Zsh + Powerlevel10k:**
- Risk: Powerlevel10k is in maintenance mode (the author announced reduced activity). Oh My Zsh adds significant shell startup overhead.
- Impact: No new features or bug fixes for p10k. OMZ continues to work but is heavy.
- Migration plan: Consider `starship` as an alternative prompt (cross-shell, fast, actively maintained) or plain zsh with minimal config.

## Missing Critical Features

**No idempotency validation:**
- Problem: There is no way to verify the current state matches the expected state. Running `make link` when links already exist may produce errors or no-ops without clear reporting.
- Blocks: Cannot reliably detect drift between repo state and actual machine state.

**No backup/restore for existing dotfiles:**
- Problem: Running `make link` on a machine with existing `.zshrc`, `.gitconfig`, etc. will fail because stow refuses to overwrite existing files that are not symlinks it created.
- Blocks: Clean setup on machines that have been partially configured. Users must manually back up and remove existing files first.

**No macOS defaults/preferences management:**
- Problem: System preferences (Dock, Finder, keyboard settings, etc.) are not captured.
- Blocks: Full machine reproducibility. After setup, significant manual configuration is still needed.

**No SSH config management:**
- Problem: SSH configuration (`~/.ssh/config`) is not included in the dotfiles.
- Blocks: SSH host aliases, key configurations, and proxy settings must be recreated manually on each new machine.

## Test Coverage Gaps

**No automated testing of any kind:**
- What's not tested: Entire setup process, symlink creation, package installation, shell configuration loading.
- Files: All files (`Makefile`, `.zshrc`, `.zprofile`, `.gitconfig`)
- Risk: A typo in `.zshrc` could break all new shell sessions. A Makefile change could silently break the install process. No CI pipeline exists.
- Priority: Medium. Consider adding a GitHub Actions workflow that runs `make install` in a macOS runner to catch breakage. At minimum, add `zsh -n ~/.zshrc` syntax checking.

---

*Concerns audit: 2026-03-28*
