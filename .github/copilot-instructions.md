# Progress Tracker

## Project context

Progress Tracker is a FastAPI and MySQL productivity backend for task, habit, goal, schedule, journal, focus, analytics, notification, and profile features shared by future Android and web clients.

Read docs/PROJECT_OVERVIEW.md before planning work. Reinspect relevant docs and current source before continuing after gaps or long sessions.

## Architecture

- Backend: Python, FastAPI, SQLAlchemy 2, Pydantic 2, Alembic, JWT, PyMySQL.
- Planned clients: Java and XML Android; HTML, CSS, and JavaScript web.
- Preserve REST and JSON API conventions.
- Keep user-owned data private and enforce authentication and authorization consistently.

## Repository rules

- Inspect the worktree before edits and preserve unrelated uncommitted work.
- Follow existing modular patterns under backend/app/.
- Do not overwrite or delete backup, patch, and pre-validation files.
- Use apply_patch or the repository's established tools for source changes.
- Do not run destructive git commands or destructive database operations.
- Never run Alembic migrations or alter schema without explicit approval.
- Never expose or commit secrets. The backend/.env file and all .env variants are excluded.

## Permission and privacy

- Proceed with routine, non-destructive, workspace-approved file and test operations without repeated approval requests.
- Never read or expose `.env`, `.env.*`, credentials, private keys, tokens, database secrets, cookies, sessions, or other explicitly protected files.
- Check only the fact needed: protected-file existence or variable presence must not lead to reading protected contents.
- Ask for approval before destructive commands, data-changing migrations, database deletion, system-level changes, significant package installation, or operations outside the workspace.
- Never move protected files or include secrets in terminal output, logs, screenshots, documentation, or Git commits.
- Never bypass workspace security restrictions or disable approval mechanisms.

## Daily GitHub maintenance

- At the end of a development task or session, verify branch, remote, worktree, pending commits, push status, and test status.
- Review actual code changes and all changed or untracked file names without inspecting protected-file contents.
- Check `.gitignore` and staged names for `.env`, credentials, private keys, tokens, cookies, and confidential files.
- Run relevant tests before committing.
- Stage only relevant and safe files; never use `git add .` blindly.
- Use clear Conventional Commit messages where appropriate and never create empty commits.
- Never commit incomplete or unverified work without reporting it.
- Never overwrite existing work, force-push, rewrite history, or push to an unexpected branch or remote.
- Commit and push safe completed work to the confirmed current branch and remote.
- For `Finish today's work` or `Wrap up today's development`, provide the GitHub Daily Report: work completed, files changed, validation results, commit message, commit ID, current branch, push status, and pending issues.

## Documentation

- Keep relevant requirements and API behavior in docs/ when behavior changes.
- Record significant technical decisions and pending work.
- Use English for code, commands, file paths, technical terms, API names, UI labels, and code comments.
- Explain important work concisely in Marathi using Devanagari script.

## Verification

- Validate focused behavior with the smallest relevant test or preflight command.
- Report exact pass/fail evidence and note untested areas.
- Do not claim completion without verification.
