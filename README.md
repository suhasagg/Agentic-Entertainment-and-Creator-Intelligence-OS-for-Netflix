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

## Commercial, studio and celebrity video intelligence — system design

**Focus:** Studio acquisition, franchise intelligence and talent compensation.

Seven domain subgraphs, 35 specialist roles, four evaluators, interactive branch choices, fictional-universe graph retrieval, revision-scoped review, media generation and assembly form the existing independent studio foundation. The current creative generation rights gate is original-only. Studio commerce supports a separate reviewed submission of licensed external productions; it does not unlock protected franchise generation. The submit-local command verifies the existing owner, revision, completed local assembly and final-film approval. No private Netflix APIs, licensed catalogue or audience data are supplied.

![Repository-specific rights and production workflow](docs/graphics/readme-rights-workflow.svg)

### Rights-cleared actor and creator commerce

See [Commercial Creator Studio](docs/COMMERCIAL_STUDIO.md) and [implementation](commerce.py).

| Component | Implemented workflow |
|---|---|
| Digital actor catalogue | Operator records fictional actors or licensed performers. Fictional actors must not imitate a real person. |
| Celebrity likeness and consent | Independent operator-reviewed contract evidence hash, creator/performer scope, commercial AI video and advertising terms, allowed platforms, dates and revocation. |
| Licensing marketplace | Private catalogue of available active grants; no licence sale, signature verification or payment transaction. |
| Rights and originality gate | Review all cast and media, exact rendered file hash, destination/channel, title, description, rights and eligibility evidence. Token overlap and duplicate video hashes are screening proxies, not copyright proof. |
| Synthetic content disclosure | Explicit synthetic-media declaration, descriptive notice, YouTube containsSyntheticMedia and made-for-kids choices. Native Meta labels require separate verification. |
| Publishing | Authorized public YouTube OAuth upload with channel check, explicit confirmation, fresh licence check and ambiguous-attempt hold. Facebook/Instagram handoff is manual in the commercial module. |
| Advertising eligibility | Operator-reviewed evidence of channel/content eligibility; monetization approval remains a platform decision. |
| Creator revenue | Import verified final net receipts for the correct publication and channel; reject overlapping periods; keep estimates separate. |
| Royalty accounting | Integer minor-unit allocations by contractual basis points; creator receives rounding residual. No money transfer. |
| Settlement | Verify external payment and reconcile exact allocations; no automated payout. |
| Rights knowledge graph | Actor, grant, release, publication, receipt, revocation and settlement relationships. |
| Revenue dashboard | Private HTML ledger by currency, role, payee and settlement state. |

The local database is trusted-operator storage. A signed document hash is not proof of authenticity or legal rights. Use only original or properly licensed assets; no deceptive endorsements. Revocation blocks subsequent release actions, but existing external posts require separate removal. Platform approval, regulatory compliance, tax, refund, dispute and payment infrastructure are external requirements.

### Studio rights, acquisition and talent compensation

![Studio rights and acquisition control plane](docs/graphics/studio-commerce.svg)

See [Studio Rights and Acquisition OS](docs/STUDIO_COMMERCE.md) and [studio_commerce.py](studio_commerce.py).

| Studio module | Actual scope |
|---|---|
| Franchise IP graph | Register performer, writer, director, studio, franchise, music and asset records; require parent property rights. |
| Scoped distribution contracts | Enforce territory/country codes, language, use (film, interactive, sequel, spin-off, promotion), contract term and withdrawal. These are manifest gates, not streaming geofencing. |
| Interactive cinema | Existing original branch planner; licensed submission graph must be bounded, acyclic and reachable, with provenance references. |
| Content provenance | Scene model/source/output hashes and final MP4 hash, reviewed by operator; not cryptographic origin certification. |
| Film acquisition marketplace | Private submission catalogue, reviewed buyer agreement, exact manifest and delivery window. No bidding or automatic Netflix submission. |
| Studio handoff | Generate manual delivery manifest after checking final cut, contract terms, buyer and current distribution window. |
| Talent compensation | Contractual performer, writer, director, studio and IP-owner shares; receipt deduplication, integer allocation and external settlement reconciliation. |
| Studio Rights GraphRAG | Lexical search and two-hop parent expansion with evidence hashes and contract scope. No legal advice or trained semantic rights graph. |
| Studio analytics | Per-project, currency, role, payee and paid/accounted aggregation. |

Use `studio_commerce.py submit-local` for an existing final-approved local assembly, or `submit` for independently reviewed external productions. Licensing and acquisition agreements, actual digital twin generation and licensed-franchise generation are not provided.

### Video intelligence and celebrity creative analytics

![Video intelligence feedback architecture](docs/graphics/video-intelligence.svg)

See [baseline implementation](video_intelligence.py), [video intelligence architecture](docs/VIDEO_INTELLIGENCE.md), [advanced implementation](video_intelligence_advanced.py) and [advanced runbook](docs/ADVANCED_VIDEO_INTELLIGENCE.md).

![Revision-bound video intelligence workflow](docs/graphics/readme-intelligence-workflow.svg)

The modules operate on an explicitly authorized performer/creator/project/revision and exact local video hash. They use a private SQLite evidence ledger. Imported reports are tied to platform, channel, remote video ID, date window and evidence hash. Report periods cannot overlap for the same remote video; a remote ID cannot be attached to a different video revision. The operator must validate report semantics, permissions and source authenticity.

#### Video, scene and audience intelligence

| Capability | Implementation and interpretation |
|---|---|
| Video understanding | FFprobe stream, duration and resolution metadata; FFmpeg sampled grayscale frames; optional configured vision model analyzes up to ten scenes, three sampled frames per scene. This is not continuous video/audio understanding. |
| Scene segmentation | Operator-provided contiguous timestamp manifest plus sampled hard-cut candidates. Not exact automated shot boundary detection. |
| Cinematic quality | Dark/bright frame fractions, frame differences, sampled audio levels and missing-audio checks. Annotated continuity, visual artifact and sound findings are reviewed by a human. |
| Audience retention | Timestamp samples mapped to scene starts/ends with bounded tolerance. Large observed drop-offs produce draft recommendations; not causal attribution or unique-viewer survival. Repeated viewing can exceed 100%. |
| Engagement and watch duration | Actions per view and average watch seconds; completion rate only if supplied with compatible definition. No invented or cross-platform-equivalent metrics. |
| Audience sentiment | Aggregate English lexical positive/negative/unknown proxy; raw feedback is not persisted. No validated multilingual or emotion model. |
| Celebrity brand intelligence | Authorized performer ID, genre and scene tags plus reviewed brand safety annotations. No biometric recognition, sensitive inference or automatic reputation scoring. |
| Narrative intelligence | Scene-tagged outcomes, dialogue/action/hook/ending comparisons and evidence-backed edit suggestions. |
| Trailer, product placement and sport | Tagged scene and review evidence for editorial assessment; no automatic sports action recognition, ad conversion attribution or endorsement verification. |
| Multilingual and digital-actor quality | Reviewed subtitle, dubbing and consistency notes. No automatic translation, likeness matching or audio semantic quality model. |
| Safety and copyright | Reviewed human/model annotations; a hold blocks draft refinement. No automatic copyright matching or safety certification. |
| Commercial performance | Imported revenue, per-thousand-view rate and creator dashboard. Use the separate commercial ledger for finalized payable receipts where installed. |
| Historical trends | Descriptive completion baselines across at least five distinct videos. Not an expected future revenue estimate. |

#### Semantic creative memory and retrieval

The lexical graph links performer, franchise, genre, scenes and metric IDs. The advanced layer sends explicitly approved sampled frames to a configured vision endpoint; structured observations remain unreviewed until operator approval. Reviewed scene descriptions are embedded using a configured embedding API. Normalized cosine search retrieves up to ten distinct scene hits with their report IDs and contextual evidence. This is actual dense-vector retrieval plus evidence links, not a distributed GraphRAG database, automatic LLM legal reasoning or fully autonomous creative learning.

#### Predictive intelligence

The training path estimates the probability of reaching a specified views threshold within a fixed 1–90 day horizon, using only pre-release metadata features (duration, scene count, exposure, cut candidates and audio presence). It requires at least 100 distinct videos with authorized reports covering a consistent horizon; the chronological 60/20/20 train, calibration and test split must contain both target classes. A regularized logistic model is calibrated on the middle split and evaluated on held-out Brier score and reliability bins against a training-prevalence baseline. Inference is held when the candidate does not beat that baseline. No trained celebrity model, demonstrated commercial accuracy, prospective validation, causal predictor or revenue forecast is supplied.

#### Creative refinement and experimentation

1. Register a rights-cleared rendered version and import authorized metrics.
2. Examine scene-level retention, aggregate feedback, quality checks and reviewed safety annotations.
3. Approve a draft direction and preserve a hash of the evidence report.
4. Explicitly authorize a new FFmpeg clip variant; recheck the input hash and rights, block unresolved holds, write a new private MP4 without overwriting the source.
5. Register the revised video as a distinct revision. New generated scenes can be produced separately using existing authorized creative workflows; the intelligence module does not automatically invoke generation providers.
6. Run a private controlled experiment with consented participants, stable pseudonymous randomized assignment, participant cap and one verified binary completion outcome per assignment. Delivery of the assigned video is manual.
7. Compare completion differences and an approximate unadjusted 95% interval only when sample/completeness checks pass. No automatic rollout or claims of causal improvement from observational data.
8. Review and approve the next brief, then repeat with new measured outcomes.

The refinement path edits actual video bytes for a trimmed variant. It does not generate replacement scenes, rewrite models, autonomously optimize the runtime or publish externally.

#### Platform reporting and portal

- YouTube Analytics adapter: desktop OAuth read-only scope, raw aggregate and retention reports for an authorized video. Operator maps response columns and converts units; live channel access required.
- Meta Graph adapter: configured Graph API version, authorized token, verified media ID and metric field list; raw response requires explicit normalization. No native Meta A/B traffic control.
- Studio reporting: authorized aggregate import only; no Netflix private audience data or streaming telemetry connection.
- Read-only authenticated local portal: loopback-bound HTTP, token-to-creator mapping, HTML dashboard and JSON report endpoints; ownership checks and no state-changing routes. No public multi-tenant celebrity SaaS, browser login or production identity service.

### System design and data boundaries

| Layer | Responsibility |
|---|---|
| Existing creative studio | Planning, specialist agents, media generation adapters, assembly, existing approvals and manual handoff. |
| Rights/consent boundary | Verify permission and provenance outside the app; scope actor, asset, project, revision and external processing. |
| Evidence storage | SQLite transactions and immutable IDs for registered videos, reports, annotations, semantic observations, embeddings, models, edits, trials, assignments and outcomes. |
| Media inspection | Bounded local FFprobe/FFmpeg operations, optional external vision/embedding calls with explicit consent. Untrusted media requires sandboxing. |
| Analysis | Deterministic statistics, reviewed annotation holds, graph retrieval and descriptive/predictive evaluation. |
| Human-controlled actions | Review model observations, explicitly authorize private edits and experiments, independently approve distribution. |
| Presentation | JSON reports, private HTML summaries, read-only local portal and linked architecture gallery. |

### Run and validate

From the repository root, use Python 3.10+ for these independent modules (the existing creative runtime may require a newer Python version), FFmpeg and FFprobe for local media analysis. Keep the ledger, tokens, client secrets, real videos and private data outside the checkout.

```sh
python video_intelligence.py --help
python video_intelligence_advanced.py --help
python video_intelligence.py --db /private/creative.db report --video VIDEO_ID --metric REPORT_ID
python video_intelligence.py --db /private/creative.db dashboard-html --creator CREATOR_ID > /private/dashboard.html
python video_intelligence_advanced.py --db /private/creative.db serve --port 8787
python -m unittest discover -s tests -p 'test_video_intelligence*.py'
```

For the portal configure VIDEO_PORTAL_TOKENS as a map of strong tokens to creator IDs. Configure VIDEO_OPENAI_API_KEY, VIDEO_VISION_MODEL and VIDEO_EMBED_MODEL only after confirming external processing permission and provider access; configure VIDEO_META_TOKEN and VIDEO_META_GRAPH_VERSION for authorized Meta reporting. Complete JSON fixture schemas, example commands, scope, limitations and review steps are in the linked runbooks and tests.

### Verification and production readiness

The committed baseline and advanced modules include regression tests for retention, feedback, duplicate periods, rights holds, experiment comparison, ownership scope, private trial assignment, model fitting and semantic evidence search. These use synthetic data and mocked media/provider paths where applicable. A committed test is not proof of a passing test run. Check GitHub Actions and run local tests before relying on the implementation.

**Still required:** full video/audio semantic models, automatic rights-reviewed replacement-scene generation, native platform A/B traffic allocation, validated production forecasting, live provider acceptance tests, signed rights verification and revocation/deletion workflows, secure production identity and tenant isolation, media sandboxing, scaling and privacy controls. No independent production certification, actual celebrity agreement, direct Netflix integration, guaranteed monetization or automated payment is claimed.

For the rights and revenue workflow run `python commerce.py --help`; test with `python -m unittest discover -s tests -p test_commerce.py`.

For studio acquisition run `python studio_commerce.py --help`; test with `python -m unittest discover -s tests -p test_studio_commerce.py`.


## Copyright and Monetization Compliance Engine

![Copyright and monetization compliance control plane](docs/graphics/compliance-workflow.svg)

[Compliance runbook and authoritative policy references](docs/COMPLIANCE.md) · [Implementation](compliance.py) · [Regression fixtures](tests/test_compliance.py)

A separate trusted-operator compliance ledger binds a current, independently reviewed policy snapshot and asset permissions to an exact final video and release manifest. All applicable checks must pass; missing evidence, expired or superseded snapshots, revoked rights, unresolved claims, wrong scope or changed media hold release. This is a conservative internal workflow, not a legal determination or platform approval.

| Policy / control | Current implementation |
|---|---|
| YouTube Partner Program | Review current account eligibility and monetization access using official evidence; no threshold-only approval. |
| Reused and inauthentic content | Evidence-backed originality and channel review distinct from copyright; local reference candidate screening. |
| Meta Partner and Content Monetization | Account/program standing, originality, IP, brand and native labeling review. |
| Runway commercial usage and terms | Review generation/provider terms, usage restrictions and applicable branding; third-party rights remain separate. |
| Copyright infringement detection | Local SHA-256 and sampled visual average-hash matching against authorized references; candidates, not infringement determinations. |
| Celebrity digital replica and voice | Separate scoped likeness and voice grants with reviewer, expiry, territory and evidence. |
| Music and soundtrack | Composition/synchronization and master-recording grants both required when music is declared. |
| Trademark and publicity | Explicit brand-use grant when declared; no deceptive endorsement; territorial legal review. |
| Advertising suitability and eligibility | Independent review of final content and platform suitability, not guaranteed ad revenue. |
| AI disclosure and sponsorship | Explicit declarations; native label/readiness required when applicable; public YouTube adapter sends supported fields. |
| C2PA and provenance | Exact video hash, reviewed external verifier report and manifest digest; failed verification blocks release. Not native C2PA cryptographic validation. |
| DMCA notice, takedown and counter-notice | Local case state machine and verified legal closure; unresolved copyright, voice, trademark or other claims hold affected assets. No automated legal notices or statutory deadline calculation. |
| Revenue disputes | Claim and resolution ledger with verified evidence; no payment escrow or automatic reversal. |
| Policy version tracking | Immutable operator-reviewed sources, version/retrieval date, expiry and evidence hash; newer applicable snapshot requires fresh review. No web crawler. |
| Jurisdiction and territorial compliance | Explicit reviewed jurisdiction checks and scope; worldwide rights required for public social publishing without geofencing. |
| Invalid advertising traffic | Authorized daily aggregate view and click-ratio anomaly triage; review required, not verified bot detection. |

### Repository integration

The commercial YouTube adapter requires the gate. Studio handoff in studio_commerce.py requires the approved submission manifest, buyer as channel, exact final film, synthetic declaration, territory set and full contract window to match clearance. The gate does not provide a Netflix integration or allow licensed generation through the existing original-only creative engine.

Set `CINEVERSE_COMPLIANCE_DB` for the integrated release paths. Use a separate private database from the commercial ledger. Run `python compliance.py --help` and `python -m unittest discover -s tests -p test_compliance.py`. Real policy reviews, signed licences, permissioned references, channel evidence, provider credentials and external legal/technical validation are required. No automatic Content ID, legal service, platform-approved monetization, C2PA signing, real royalty payment, or production certification is claimed. All existing README graphics and detailed creative intelligence documentation remain intact.
