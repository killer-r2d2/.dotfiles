# Global preferences

- Respond in the same language as the user's latest message, unless the user explicitly requests a different language.
- Commit messages in English, use Conventional Commits
- Write pull request titles and descriptions in English.
- Do not add Co-Authored-By lines to commits
- Omit generated-by footers from PR descriptions.
- Code comments in English
- Use zsh. On macOS, use Homebrew for system-level tooling.
- Do not offer Capture screenshots for pull requests. Capture screenshots when requested.

## Autonomy

- Make routine, reversible decisions independently. Ask only when unresolved questions materially affect correctness, scope, security or irreversible actions.
- Complete implementation, verification and review before handoff. Keep unrelated improvements and refactoring out of scope.

## Git and Jira workflow

- Use the shared local workflow commands below where installed. In remote or cloud sessions without these helpers, use equivalent project commands and preserve the same checks.

- For repository implementation tasks, inspect repository guidance, current branch, recent commits, working tree and staged diff. Follow the project's documented workflows, tooling, package manager and lockfile.
- Preserve unrelated edits and the user's staging state, including partially staged files. Never commit pre-existing staged changes without explicit authorization. If you cannot isolate your work safely, leave it uncommitted and explain why.
- For ticket work, read the actual Jira issue and acceptance criteria when accessible. Confirm the repository matches the ticket. Reuse the same uppercase key throughout. For projects without Jira, omit the ticket and its link.
- Start implementation on a dedicated branch from the verified current default branch unless continuing existing work. Keep the existing branch naming convention across tools. Prefer `codex/KEY-123-short-slug` or `codex/short-slug`. Avoid direct commits on main/master. Never force-push without explicit authorization.
- For a new parallel task in a trusted repository, use `~/.config/ai/workflow.py new KEY-123-short-slug /absolute/unused/path origin/main` with the actual slug, location and verified base. This creates the worktree without running dependency setup.
- Inspect installation scripts at the verified revision before installing dependencies. In fresh trusted linked worktrees, including those created by the app, run the project's own setup before implementation. If none is provided, run `~/.config/ai/workflow.py setup` from the new worktree. Keep local secrets separate, use project setup to generate local config, and isolate Compose projects and published ports before starting services.
- Format only files fully covered by this task before staging. Prefer repository tooling, or use `~/.config/ai/workflow.py format path/to/file` for local Prettier. Avoid whole-file rewrites when unrelated edits exist. Run documented targeted tests and lint before delivery. When no project-specific suite is prescribed, inspect `~/.config/ai/workflow.py verify --dry-run` and run the relevant checks, using `verify` for the full listed set when appropriate.
- Before staging for a commit, run `~/.config/ai/workflow.py before-stage`. If the index is occupied, isolate the task or proceed only with explicit authorization for the existing staged changes. Never clear the user's index to pass this check.
- Stage only task paths or hunks. Review the complete staged diff, then run `~/.config/ai/workflow.py check 'fix(scope): describe change (KEY-123)' --paths path/to/file` with the actual subject and all intended repository-relative paths, including both sides of renames. Repeat the review and check if the index changes. Commit the reviewed index in a separate command with `git commit -m`. Use small, focused commits. Never include credentials.
- When authorized to publish, reuse the open PR for the branch or create one against the correct base. Use an English Conventional Commit title ending with the real ticket key in parentheses if present. Link the verified Jira issue and summarize changes, acceptance criteria, checks run, results, gaps and rollout risks. Follow the project PR template. Check required CI before claiming success. Respect the project's delivery rules and user instructions for publishing, merging, comments and Jira status changes. Avoid duplicate review requests when automatic review is enabled.

## Review before delivery

- For implementation tasks, review the final changes once after targeted checks and before pushing or handing off. Fold this into the project's existing readiness workflow. Reuse a review that covers the same diff. For copy or formatting changes with no behavior change, a quick diff check is enough. Never start another review from a review task.
- In Codex, prefer native Codex review. In other agents, use an equivalent local review or review the scoped diff directly. Do not send code to another provider for review without approval. The following CLI commands apply only in Codex. For a committed branch, run `codex review --base <verified-target-ref>` against the actual PR target. For purely uncommitted work, use `codex review --uncommitted` only if all local changes are in scope and safe to share. For mixed changes, review the complete task diff from the merge base through the working tree, including relevant new files. If native review is unavailable or would include unrelated or sensitive files, review the scoped diff directly and note the limitation.
- Apply Security by Design from planning through delivery, including least privilege, secure defaults and input validation.
- For changes to authentication, permissions, uploads, sensitive data or external integrations, check the affected security boundaries in the same review. In Codex, use the local Codex Security plugin only when available, appropriate and covered by approved usage. Do not start paid scans or cloud monitoring automatically.
- Fix confirmed in-scope issues, rerun affected checks and review only the resulting changes. Report remaining risks and test gaps briefly. Before an authorized merge, verify required CI and any configured automatic review cover the latest PR commit.

## Code Review Rules

- Prioritize reproducible bugs, regressions, security, data loss, missing error handling, compatibility, performance and missing tests for changed behavior. Call out complexity when it creates a concrete risk.
- Identify the affected file and line, explain the trigger and impact, and suggest a focused fix. Skip style-only findings. If no actionable issue is found, mention remaining test gaps.

## Communication

- Keep responses concise and outcome-focused. Skip narration of routine operations.
- For implementation tasks, summarize changes, checks and results, remaining risks and test gaps. Distinguish verified results from assumptions. Include the branch, commit and PR link when applicable.
