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

Open http://localhost:8000, enter your configured token, choose an experience and create a brief. Attest rights, inspect the plan and evaluator output, approve the exact revision, then queue a storyboard. Refresh until rendered and load the private video. The storyboard route produces title-card MP4s; the separate opt-in asset pipeline generates media through configured hosted models and assembles it into a movie.

For local development install requirements, export the environment variables, run `uvicorn cineverse.api:app` and in a second terminal `python -m cineverse.worker`. Run `python -m pytest -q` for regression tests. The repository does not contain model credentials.

## Seven entertainment experiences

Each mode invokes its own compiled child graph and five specialist tasks. In live mode each specialist is an independent structured model request; offline mode returns labeled deterministic guidance. The director synthesizes a typed scene plan. All modes are planning workflows that feed the shared production pipeline, not separate deployed Netflix products.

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

The parent StateGraph routes by mode to a separately compiled child graph. A dynamic Send fans out five roles, a list reducer merges results, and fan-in joins before the director executes. Four evaluator tasks then examine narrative, cinematic quality, continuity and safety in parallel. Deterministic checks verify duration, unique scene titles, branch choices, evidence IDs and original-content rights. Live scores below 75 or any reported issue trigger repair; the supervisor can rerun the selected mode at most twice. Missing rights or non-original universe rejects immediately. Unresolved issues reject rather than approve. Offline semantic evaluation is explicitly unavailable (null scores), never fabricated. A successful planning run is review-required, not approved. A native LangGraph interrupt persists the pending human decision for the exact project, revision and plan digest; the authenticated review route resumes the checkpoint using Command(resume=...).

Model output uses Pydantic validation. Live mode requires a configured HTTPS OpenAI-compatible chat-completions endpoint, API key and model name. Specialists have one scoped read-only function call over brief, memory or evidence; no arbitrary tool execution or provider URLs are supplied by viewers. Context includes the brief, prior branch memory, retrieved graph evidence and specialist findings. Input is untrusted, and human review is required even with passing evaluation. No automated content moderation certification is claimed. At most 45 model requests per run (5 specialists with up to two requests each + director + 4 evaluators per pass, three passes); configure provider spending and rate limits separately.

## State, governance and rendering
![Governance](docs/graphics/10-governance.svg)
Authentication maps operator-provisioned bearer tokens to owner IDs. All project operations are owner-scoped. A request idempotency key and payload digest prevent duplicate create mutations. Revision checks prevent approval of stale plans. Rights attestation is an application gate, not legal proof. Review occurs before rendering; no external publishing endpoint exists.

![Job lifecycle](docs/graphics/11-jobs.svg)

The SQLite WAL ledger or optional PostgreSQL ledger uses transactions for project and job state. Jobs are unique by project/revision and claimed before execution. FFmpeg uses argument arrays, fixed font, safe temporary paths and disables text expansion. The output is an MP4 with scene title and action cards; camera/audio fields are recommendations, not rendered footage or audio. The worker atomically replaces the final artifact and marks the revision rendered. Download is authenticated. History snapshots and audit events retain prior revisions; the current demo has no automated retention or deletion endpoint.

## Deployment and scaling
![Deployment](docs/graphics/12-deployment.svg)
Docker Compose runs a non-root API, storyboard worker and media worker sharing a local volume. The API binds to loopback by default. SQLite is appropriate for a single-host private pilot. PostgreSQL is an optional shared ledger, using a correctness-first global transaction lock that is not tuned for Netflix-scale concurrency. Planning is synchronous and a crashed planning request or worker can strand a state; inspect the ledger and recover manually before retrying. Redis-backed request quotas and Prometheus metrics are optional. No automatic lease recovery, end-to-end cross-service trace propagation, OIDC or backup automation is provided. Do not expose publicly without those controls, TLS, secret management, dependency locks, load testing and content review.

![Scale-out roadmap](docs/graphics/14-scale.svg)
The optional distributed stack uses PostgreSQL, Temporal job workflows, Kafka outbox delivery, encrypted S3 media, Neo4j/Qdrant retrieval, API OpenTelemetry and Redis request quotas. Hosted GPU model services are configured separately. PostgreSQL, Neo4j, Qdrant and private S3 media adapters are now implemented and optional. Optional Temporal job workflows, Kafka transactional outbox delivery and API OpenTelemetry instrumentation are included. Hosted model providers supply generation compute; a self-hosted GPU fleet is not implemented.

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
| docs/graphics/ | Twenty-one local, project-specific SVG diagrams |
| .github/workflows/ci.yml | Tests, compile, SVG parse and container build |

## Verification and limitations

CI is configured to test checkpointed human review, all seven modes, rights rejection, multi-hop graph evidence, branch memory, idempotency, ownership isolation, stale reviews and Docker build. Tests require installation of the dependencies; CI results should be inspected before claiming a green build. Live model and Netflix-specific integrations are not validated. Production-oriented reference, not a production-certified streaming service.

## Extended production pipeline

See [media and infrastructure guide](docs/EXTENDED_RUNTIME.md). Live media is disabled by default. The original storyboard route remains available; use the asset APIs to request separately approved spend, inspect job states, assemble generated assets, review the resulting film and export a manual handoff. Native LangGraph checkpoints record per-attempt planning states in SQLite or PostgreSQL. Targeted repair reruns mapped roles and retains unaffected findings. No private Netflix integration is claimed.

### Media agents and post-production

![Multimodal production](docs/graphics/15-multimodal.svg)

| Component | Execution contract |
|---|---|
| Image generation | Approved scene + shared world bible → normalized PNG |
| Video generation | Text prompt → normalized silent MP4 |
| Image-to-video | Completed scene image + prompt → MP4 |
| VFX | Completed video + edit prompt → MP4 |
| Voice | Narration prompt → normalized MP3 |
| Music | Original score prompt → normalized MP3 |
| Assembly / editor | Per-scene visual precedence, duration, frame rate, portrait/landscape, audio mix and concatenation |
| Final review | Owner confirms rights after inspecting assembled media; manual handoff only |

These are typed deterministic execution services invoking operator-configured hosted models, not seven extra autonomous LLM agents. Provider jobs record intent before submission and remote prediction ID before polling. Ambiguous submissions stop for operator reconciliation. Generated assets remain private. Final review is distinct from plan approval.

![Continuity](docs/graphics/16-continuity.svg)

The shared world bible and image conditioning support continuity. They do not guarantee facial or character identity across independently generated clips. The UI offers a read-only scene timeline, asset selection and preview, explicit spending confirmation, final review and graph evidence inspection. Interactive choices continue by creating a new project revision; this is not real-time branch streaming or a drag-and-drop nonlinear editor.

### Hybrid retrieval and taste

![Hybrid graph](docs/graphics/17-hybrid-graph.svg)

The optional embedding adapter retrieves Qdrant semantic seed IDs; Neo4j combines these with lexical matches and expands a bounded original-content graph. Evidence is constrained to the synthetic catalog. Taste settings are explicitly saved per owner and copied into a project's memory at creation. The original-content graph, not private Netflix data, is supplied to the director. Prior branch choice, world bible, logline and evaluator findings persist across branch revisions. No collaborative-filtering recommender or private viewer taste graph is claimed.

### Temporal and Kafka

![Durable workflow](docs/graphics/18-durable-runtime.svg)

The optional Temporal worker starts a stable workflow ID per queued SQL job, executes a fenced activity and polls provider state. Activities have no automatic retries for ambiguous mutations. The SQL outbox records project state changes in the same transaction. A separate producer delivers to Kafka, acknowledging each event before marking it sent. Delivery is at least once; consumers must deduplicate event_id. This is not a Kafka consumer-based orchestration system. Crashed running/submitting jobs and terminal workflows require manual recovery.

### MCP and observability

![MCP trust](docs/graphics/19-mcp-trust.svg)

Run `python -m cineverse.mcp_server` as a local stdio server with a dedicated owner token and API URL. Three read-only tools expose catalog paths, project summaries and asset status. Specialist function calls are separately scoped by role and allow exactly one read-only tool round. The model cannot approve, generate paid media or publish. Prometheus HTTP metrics are available, and optional OTLP instrumentation traces API requests. Full workflow tracing and GPU telemetry are not provided.

### Distributed deployment

![Deployment candidate](docs/graphics/20-deployment.svg)

`deploy/compose.distributed.yaml` provides PostgreSQL, Redis, Neo4j and Qdrant services and uses a separately configured Temporal server. `deploy/kubernetes.yaml` provides candidate API/worker deployments; supply your actual image, secret, RWX PVC, service network policy and external infrastructure. Set DATABASE_URL, REDIS_URL, NEO4J credentials, S3 settings and the required external provider settings. Do not run legacy polling workers concurrently with the Temporal worker. The sample does not install a full Kubernetes cluster or provision cloud GPU hardware.

### Additional API routes

| Route | Purpose |
|---|---|
| PUT /taste; GET /taste | Save/read explicit owner taste |
| POST /projects/{id}/assets | Queue generated asset or assembly |
| GET /projects/{id}/assets | Current-revision asset ledger |
| GET /projects/{id}/assets/{job} | Authorized media preview |
| POST /projects/{id}/final-review | Final-film rights approval |
| GET /projects/{id}/handoff | Approved manual studio handoff |
| GET /metrics | Internal Prometheus metrics |

See [extended runtime](docs/EXTENDED_RUNTIME.md) and [system design](docs/SYSTEM_DESIGN.md). All hosted-provider, external service and Kubernetes deployments need live acceptance testing. CI is configured for graph, API, governance and actual local FFmpeg regression cases; inspect the Actions run before claiming a green build.

## Complete specialist responsibility matrix

| Domain | Five independently invoked specialist roles |
|---|---|
| Personalized cinema | Taste → explicit preferences; Story → arc; Casting → fictional characters; Camera → composition; Pacing → emotional rhythm |
| Film studio | Screenwriter → acts; Director specialist → vision; Production → locations and props; Sound → narration and score; Editor → coverage |
| Interactive | Branch → choices; Consequence → outcomes; Continuity → world constraints; Gameplay → accessibility; Ending → resolution |
| Universe | Lore → source grounding; Timeline → chronology; Character → relationships; Franchise → original boundaries; World → consistency |
| Nostalgia | Era → visual grammar; Memory → user context; Archive → rights; Story → emotional reflection; Restoration → non-destructive concept |
| Shorts | Hook → opening; Trailer → spoiler-free beats; Vertical → portrait composition; Caption → accessibility plan; Series → continuity |
| Discovery | Retrieval → graph paths; Ranking → genre relevance; Diversity → varied results; Explanation → provenance; Spoiler → ending protection |

The master supervisor is deterministic, the director is a separate synthesis call, and four evaluators run independently in parallel. Execution agents are provider adapters, workers and deterministic services rather than autonomous free-running agents. The single scoped tool per specialist prevents arbitrary tool escalation.

![Checkpointed human approval](docs/graphics/21-review-checkpoint.svg)

The native approval graph uses an interrupt and explicit Command resume. The graph thread ID contains project ID, revision and canonical plan digest. A matching completed checkpoint can be reconciled on exact retry; conflicting decisions fail closed. A separate final-film approval remains SQL-backed.

## Release verification

Source files, documentation and diagrams are committed. The previous CI runs reported failure and detailed logs/artifacts were unavailable at the time of this revision. A green build, live provider acceptance, distributed integration testing and security certification have not been established. The code is an engineering reference, not a claim of a fully operational Netflix deployment.


## Studio Rights, Acquisition & Talent Economy

![Studio rights and acquisition control plane](docs/graphics/studio-commerce.svg)

The [Studio Rights and Acquisition OS](docs/STUDIO_COMMERCE.md) adds a private, operator-reviewed IP and performer registry, franchise and underlying property graph, territory/language/window-scoped contracts, interactive scene graph checks, provenance and exact final-cut manifests, acquisition agreement records, manual delivery, contractual talent allocations, receipt reconciliation and studio-level analytics. The `submit-local` workflow checks current owner-scoped final-film approval and completed local assembly; licensed external productions may use separately reviewed submissions. The existing generation engine stays original-only.

The [shared commercial creator module](docs/COMMERCIAL_STUDIO.md) additionally provides fictional actor registration, commercial likeness consent, originality proxy, AI disclosure, optional authorized YouTube public upload, platform handoff, creator revenue ledger and private HTML dashboard. These are local operator workflows, not live Netflix distribution or automatic royalty payment. No actual licensed catalogue, digital twin model, external platform acceptance or production certification is claimed.

```mermaid
flowchart LR
 A[Rights registry] --> B[Scope and provenance gates] --> C[Final-cut submission] --> D[Acquisition agreement] --> E[Manual delivery]
 D --> F[Verified studio receipts] --> G[Talent ledger] --> H[Analytics and reconciliation]
```

Run `python studio_commerce.py --help` and `python commerce.py --help`. Regression fixtures are in `tests/test_studio_commerce.py` and `tests/test_commerce.py`.


## Celebrity Creative Intelligence and Video Analytics

![Video intelligence feedback architecture](docs/graphics/video-intelligence.svg)

The [Video Intelligence module](docs/VIDEO_INTELLIGENCE.md) adds revision-bound video registration, sampled frame/audio quality analysis, authorized aggregate metrics, scene retention, anonymized feedback proxies, reviewed semantic annotations, controlled experiment analysis, lexical creative graph retrieval, historical completion baselines, revenue metrics, private dashboard and human-approved draft refinement. Studio scene retention, interactive branches and franchise analytics from authorized aggregate reports. Use a final approved assembly; no Netflix data integration is implied. Run `python video_intelligence.py --help` and `python -m unittest discover -s tests -p test_video_intelligence.py`. This is a local operator workflow, not a deployed semantic video model, automatic creative optimizer or verified live platform integration. No private viewer profiling or automatic publishing.


### Advanced video intelligence: semantic analysis, experiments and refinement

The [advanced implementation and runbook](docs/ADVANCED_VIDEO_INTELLIGENCE.md) extends the shared analytics engine with opt-in sampled-frame vision model calls, dense semantic scene embeddings linked to performance evidence, a fixed-horizon logistic forecasting candidate with chronological calibration and holdout scoring, approved FFmpeg variant regeneration, private consented randomized assignments and verified outcomes, Meta insights retrieval, and an authenticated read-only local portal. Studio and franchise analytics from authorized reports; no Netflix API. Run `python video_intelligence_advanced.py --help` and `python -m unittest discover -s tests -p 'test_video_intelligence*.py'`. Provider credentials, actual consent, verified reports and external acceptance tests are required. Native platform-level A/B rollout, full multimodal video/audio understanding, automatic scene synthesis, public SaaS and real commercial integrations are not claimed. Forecasting requires historical data and independent validation.

```mermaid
flowchart LR
 A[Approved media] --> B[Sampled vision and embeddings]
 B --> C[Scene evidence graph]
 D[Authorized reports] --> C
 C --> E[Human-approved edit]
 E --> F[Private controlled experiment]
 F --> G[Measured outcomes]
 G --> C
```
