# System design and operational notes

## Trust boundary
Only operator-configured bearer tokens and the server-configured model endpoint are trusted. A creative brief is untrusted data. No model calls execute shell, publish content or authorize spending. Model responses are parsed into schemas. An operator must protect the environment and local data volume. Offline planning does not imply AI semantic review.

## Concurrency
The SQLite BEGIN IMMEDIATE transaction serializes short ledger operations. External model and FFmpeg work run outside transactions. Planning locks the logical state, and completion compares the revision. The unique job constraint prevents duplicate render submission. A worker crash may strand a running job; do not blindly replay before checking for output. Single-host only.

## Recovery runbook
Stop API and worker before maintenance. Back up SQLite with its backup API (not a live database file copy), preserve media and check the job and project state. Inspect running jobs and planning rows. For a confirmed terminated process, an operator can reset the appropriate job/project state in a transaction after checking for stale artifacts. No automatic recovery is implemented. Restart and confirm health, project ownership and render paths.

## Production acceptance gates
- Add identity federation, quotas, abuse prevention, retention/deletion and audit retention.
- Pin and scan dependencies and container digests; use signed releases.
- Exercise model schema failures, adversarial prompts, queue crashes, storage failure, backup restore and concurrency.
- Validate licensed provider contracts and human review of actual generated media before publication.
- Deploy distributed persistence, job leases, tracing and SLOs for multi-host scale.
- Obtain explicit permission before any Netflix integration; no scraping or reverse-engineering is part of this repository.

## Proposed scale-out
Separate synchronous API from workflow workers; use durable workflow IDs scoped by tenant and revision. Put media in an encrypted object store and stream via authorized short-lived links. Graph retrieval should enforce rights filters before retrieval and preserve evidence provenance. Measure p95 planning latency, queue wait, failed model requests, policy rejection, render failure and per-project cost. These components are design targets, not shipped features.
