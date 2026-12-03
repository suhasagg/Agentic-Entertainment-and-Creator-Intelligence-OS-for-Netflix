# Cineverse — Agentic Entertainment & Creator Intelligence OS for Netflix

**Independent Netflix-oriented engineering reference · 7 domain subgraphs · 35 creative roles · 4 evaluator roles · grounded entertainment discovery · revision-scoped interactive cinema**

A runnable private-pilot foundation for original cinematic experiences, film planning, fictional universe intelligence, nostalgia, shorts and graph-based discovery. This is not an official Netflix product, affiliation, partnership or integration. No proprietary Netflix services, licensed franchises, celebrity likenesses or private viewer data are supplied.

![Platform blueprint](docs/graphics/01-platform.svg)

## Quick start

Requirements: Docker and Docker Compose, or Python 3.12 plus FFmpeg and DejaVu Sans. Copy `.env.example` to `.env` and replace the sample bearer token with a cryptographically random secret. For Docker, Compose reads the environment file. Run:

```sh
cp .env.example .env
# edit .env before starting
docker compose up --build
```

Open http://localhost:8000, enter your configured token, choose an experience and create a brief. Attest rights, inspect the plan and evaluator output, approve the exact revision, then queue a storyboard. Refresh until rendered and load the private video. The worker produces title-card storyboards, not AI-generated cinematic footage.

For local development install requirements, export the environment variables, run `uvicorn cineverse.api:app` and in a second terminal `python -m cineverse.worker`. Run `python -m pytest -q` for regression tests. The repository does not contain model credentials.

## Seven entertainment experiences

Each mode invokes its own compiled child graph and five specialist tasks. In live mode each specialist is an independent structured model request; offline mode returns labeled deterministic guidance. The director synthesizes a typed scene plan. All modes are planning workflows, not separate deployed Netflix products.

### Personalized AI Cinema
![Personalized cinema](docs/graphics/03-personalized.svg)
Explicit genre preferences, era and user prompt guide taste, story, casting, camera and pacing roles. The system does not infer sensitive attributes or ingest viewing history. Original characters and a bounded scene plan are generated in live mode.

### Agentic AI Film Studio
![Studio](docs/graphics/04-studio.svg)
Screenwriter, director, production design, sound and editing roles independently prepare recommendations. The synthesis stage outputs action, camera, audio and duration per scene. Human review is required before storyboard rendering. Optional version-pinned media provider jobs now implement image, video, image-to-video, VFX, voice and music generation; operator-validated model contracts and credentials are required.

### Adaptive Interactive Cinema
![Interactive cinema](docs/graphics/05-interactive.svg)
A branch, consequence, continuity, gameplay and ending team designs choices. After approval, selecting a valid choice creates a new immutable-revision boundary, carrying the world bible and selected choice into the new draft. Replanning and new approval are required. No live branching streaming player is claimed.

### Fictional Universe Intelligence
![Universe](docs/graphics/06-universe.svg)
Lore, timeline, character, franchise and world roles reason over original fictional concepts and supplied evidence. The current rights gate rejects non-original universe identifiers; this is not permission to generate Netflix franchise spin-offs.

### Nostalgia Cinema
![Nostalgia](docs/graphics/07-nostalgia.svg)
Era, memory, archive, story and restoration specialists use user-supplied context. No private memory access, celebrity replication or actual archive restoration is implemented.

### Cinema Shorts
![Shorts](docs/graphics/08-shorts.svg)
Hook, trailer, portrait framing, caption and series roles plan concise original content. The renderer selects portrait 720×1280 instead of landscape 1280×720. Caption and trailer recommendations are planning artifacts, not generated subtitles or real footage.

### Entertainment GraphRAG / Discovery
![Graph retrieval](docs/graphics/09-graphrag.svg)
The synthetic catalog contains titles, characters, locations, eras and a fictional universe. Lexical seed matching and bounded two-hop graph traversal produce node IDs, paths and relationship evidence. The director can reason over this context; cited IDs are checked against retrieved evidence. Example: Aurora Station → Mira Vale → Echo Harbor. The local default is lightweight graph-augmented retrieval; configured Neo4j and Qdrant adapters provide graph paths and embedding-based seed retrieval over the original demonstration catalog.

## Hierarchical orchestration and evaluation
![Agent runtime](docs/graphics/02-agent-runtime.svg)

The parent StateGraph routes by mode to a separately compiled child graph. A dynamic Send fans out five roles, a list reducer merges results, and fan-in joins before the director executes. Four evaluator tasks then examine narrative, cinematic quality, continuity and safety in parallel. Deterministic checks verify duration, unique scene titles, branch choices, evidence IDs and original-content rights. Live scores below 75 or any reported issue trigger repair; the supervisor can rerun the selected mode at most twice. Missing rights or non-original universe rejects immediately. Unresolved issues reject rather than approve. Offline semantic evaluation is explicitly unavailable (null scores), never fabricated. A successful planning run is review-required, not approved.

Model output uses Pydantic validation. Live mode requires a configured HTTPS OpenAI-compatible chat-completions endpoint, API key and model name. Specialists have one scoped read-only function call over brief, memory or evidence; no arbitrary tool execution or provider URLs are supplied by viewers. Context includes the brief, prior branch memory, retrieved graph evidence and specialist findings. Input is untrusted, and human review is required even with passing evaluation. No automated content moderation certification is claimed. At most 45 model requests per run (5 specialists with up to two requests each + director + 4 evaluators per pass, three passes); configure provider spending and rate limits separately.

## State, governance and rendering
![Governance](docs/graphics/10-governance.svg)
Authentication maps operator-provisioned bearer tokens to owner IDs. All project operations are owner-scoped. A request idempotency key and payload digest prevent duplicate create mutations. Revision checks prevent approval of stale plans. Rights attestation is an application gate, not legal proof. Review occurs before rendering; no external publishing endpoint exists.

![Job lifecycle](docs/graphics/11-jobs.svg)

The SQLite WAL ledger or optional PostgreSQL ledger uses transactions for project and job state. Jobs are unique by project/revision and claimed before execution. FFmpeg uses argument arrays, fixed font, safe temporary paths and disables text expansion. The output is an MP4 with scene title and action cards; camera/audio fields are recommendations, not rendered footage or audio. The worker atomically replaces the final artifact and marks the revision rendered. Download is authenticated. History snapshots and audit events retain prior revisions; the current demo has no automated retention or deletion endpoint.

## Deployment and scaling
![Deployment](docs/graphics/12-deployment.svg)
Docker Compose runs a non-root API and worker sharing a local volume. The API binds to loopback by default. SQLite is appropriate for a single-host private pilot, not globally distributed concurrent workloads. Planning is synchronous and a crashed planning request or worker can strand a state; inspect the ledger and recover manually before retrying. Redis-backed request quotas and Prometheus metrics are optional. No automatic lease recovery, full distributed tracing, OIDC or backup automation is provided. Do not expose publicly without those controls, TLS, secret management, dependency locks, load testing and content review.

![Scale-out roadmap](docs/graphics/14-scale.svg)
A future distributed version can replace the ledger with PostgreSQL, use Temporal/Kafka for durable orchestration, store artifacts in encrypted object storage, add Neo4j and vector retrieval, GPU-backed licensed model workers, OpenTelemetry and per-tenant quotas. PostgreSQL, Neo4j, Qdrant and private S3 media adapters are now implemented and optional. Temporal/Kafka, production GPU orchestration and full tracing require further work.

## Netflix adaptation boundary
![Netflix adaptation](docs/graphics/13-netflix.svg)

| Candidate surface | Present implementation | Future authorized integration |
|---|---|---|
| Viewer personalization | Explicit user preferences | Consent-based catalog and taste signals |
| Film production | Agent planning, local storyboard and opt-in provider generation/assembly | Studio-approved model contracts |
| Interactive cinema | Revision-based choice continuation | Streaming player and approved narrative formats |
| Universe exploration | Original synthetic knowledge graph | Licensed catalog / canon metadata |
| Shorts and nostalgia | Original storyboards and era planning | Rights-cleared editorial distribution |
| InterPositive | No integration | Verified interface and commercial authorization |

Netflix and InterPositive names describe proposed adaptation only; no official endpoints or partnerships are represented.

## API and source map

| Endpoint | Purpose |
|---|---|
| GET /health | Process liveness |
| POST /projects | Create idempotent draft |
| GET /projects | List owned projects |
| GET /projects/{id} | Inspect state and evidence |
| POST /projects/{id}/plan | Execute selected graph |
| POST /projects/{id}/review | Approve or reject current revision |
| POST /projects/{id}/choice | Create interactive branch revision |
| POST /projects/{id}/render | Queue approved storyboard |
| GET /projects/{id}/media | Authenticated MP4 |
| GET /catalog?q=... | Synthetic graph traversal |

| File | Responsibility |
|---|---|
| cineverse/agents.py | Supervisor, domain subgraphs, director, evaluators, repairs |
| cineverse/models.py | Typed brief, plan and review contracts |
| cineverse/catalog.py | Synthetic graph evidence retrieval |
| cineverse/provider.py | Structured optional model adapter |
| cineverse/store.py | Transactional ledger, history and audit |
| cineverse/api.py | Authenticated project lifecycle |
| cineverse/worker.py | Durable queue and local FFmpeg render |
| cineverse/static/index.html | Responsive browser workspace |
| tests/ | Mode, rights, graph, branch and isolation regression tests |
| docs/graphics/ | Fourteen local, project-specific SVG diagrams |
| .github/workflows/ci.yml | Tests, compile, SVG parse and container build |

## Verification and limitations

CI is configured to test all seven modes, rights rejection, multi-hop graph evidence, branch memory, idempotency, ownership isolation, stale reviews and Docker build. Tests require installation of the dependencies; CI results should be inspected before claiming a green build. Live model and Netflix-specific integrations are not validated. Production-oriented reference, not a production-certified streaming service.

## Extended production pipeline

See [media and infrastructure guide](docs/EXTENDED_RUNTIME.md). Live media is disabled by default. The original storyboard route is unchanged; use the asset APIs to request separately approved spend, inspect job states, assemble generated assets, review the resulting film and export a manual handoff. Native LangGraph checkpoints record per-attempt planning states in SQLite or PostgreSQL. Targeted repair reruns mapped roles and retains unaffected findings. No private Netflix integration is claimed.
