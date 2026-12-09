# Architecture

## System overview

The system is organized as independently testable services. The initial implementation keeps the API small; external providers are added behind adapters so vendors can be changed without rewriting product logic.

```text
Next.js dashboard
      |
      v
FastAPI application
      |
      +-- Trend intelligence
      +-- Research and script agents
      +-- Production orchestration
      +-- YouTube integration
      +-- Analytics learning loop
      |
      +-- PostgreSQL (persistent records)
      +-- Redis / Celery (background jobs)
      +-- Object storage (media and renders)
      |
      +-- AI / TTS / media provider adapters
      +-- YouTube Data API + Google OAuth
```

## Main domain objects

- **Channel:** connected YouTube channel and its language / content preferences.
- **TrendCandidate:** topic, language, geography, evidence links, observed signals, timestamps, and score breakdown.
- **ResearchBrief:** claims, source references, collection dates, and unresolved questions.
- **VideoProject:** target format, selected topic, scripts, assets, render status, and approval state.
- **Asset:** media file, origin, license / permission metadata, and attribution requirements.
- **PublishJob:** upload metadata, visibility, approval record, and YouTube video ID.
- **PerformanceSnapshot:** authorized analytics measurements used by the learning loop.

## Viral Opportunity Score

The score is a transparent heuristic from 0 to 100, not a prediction guarantee. A first version should expose a breakdown rather than only a single number:

- Momentum and engagement signals
- Topic freshness
- Competition / saturation
- Audience and channel fit
- Evidence quality and source coverage

Missing signals must be marked as unavailable, not silently treated as positive. The scoring formula and weights should be versioned.

## Agent boundaries

1. Trend discovery returns candidates and evidence; it does not write scripts.
2. Research validates claims and stores source references.
3. Script generation consumes an approved research brief.
4. Production consumes an approved script and rights-cleared assets.
5. YouTube publishing requires an explicit approval record.
6. Analytics reads only data authorized by the connected channel owner.

## Security

- Store secrets only in environment variables or a managed secret store.
- Use least-privilege OAuth scopes and encrypted token storage.
- Do not log access tokens, refresh tokens, or raw secrets.
- Validate uploads and file sizes; isolate media processing.
- Keep publishing private / unlisted unless the user explicitly approves public visibility.
- Add audit events for OAuth, upload, visibility changes, and approvals.

## Deployment direction

- Run API and worker as separate processes.
- Use PostgreSQL for durable state and Redis for job coordination.
- Store source media and rendered videos in object storage, not in Git.
- Add retries, idempotency keys, job checkpoints, and cleanup policies before production use.
