# Security and repository hygiene

This repository intentionally does not include local credentials, private connection profiles,
cloud key files, database dumps, or Python virtual environments.

- Put real credentials only in local, untracked configuration files such as `.env` or `profiles.yml`.
- Use the committed `.env.example` / `profiles.yml.example` only as an empty template. Fill credentials in your local copy.
- Never commit passwords, API tokens, AWS keys, Snowflake passwords, private keys, or service-account files.
- Python environments such as `.venv/` must be recreated locally from `requirements.txt`; they are not repository content.
- Before committing, inspect `git status --ignored` and review staged files with `git diff --cached`.

`.gitignore` prevents common accidental additions, but it cannot remove files already tracked in Git history.
If a real secret was ever pushed to a remote repository, rotate/revoke it first and purge it from Git history
using an approved history-rewrite procedure, then force-push the cleaned history and coordinate with collaborators.
