---
description: "Security posture, safe handling guidance, and current application limitations."
---

# Security and limitations

## Intended use

The current default-branch application is a local, single-user CLI. It is not a network service and does not implement user accounts, authentication, authorization, or remote access controls.

Do not assume that local JSON persistence is suitable for shared or multi-user use.

## Data handling

- Task descriptions are stored as plain text in `tasks.json`.
- The task file is excluded from version control by `.gitignore`.
- Treat task descriptions as potentially sensitive if they contain personal or confidential information.
- Protect the repository directory and backups using the operating system's access controls.

## Secrets

The current CLI does not require API keys, passwords, or OAuth credentials. Do not add secrets to source files or commit them to Git. If future integrations require credentials, use environment variables or a dedicated secret store and document token storage and revocation procedures.

## Persistence and integrity

The application rejects malformed JSON, invalid task records, and duplicate task IDs. However, writes are currently direct rather than atomic, and the application does not provide file locking or recovery from partial writes.

Keep independent backups of important task data.

## Production-readiness boundary

The current implementation does not provide:

- Authentication or authorization.
- Multi-user tenancy or concurrent-write safety.
- Encryption at rest at the application layer.
- Centralized audit logging or monitoring.
- A backup and disaster-recovery mechanism.

These are explicit scope limitations, not implemented features. Reassess the architecture before exposing task data through a network interface or using it for sensitive workloads.
