# Studio Rights and Acquisition OS

Independent Netflix-oriented reference; no actual Netflix integration, franchise licence, talent contract, studio agreement or payment service is provided. This local operator-only layer complements the seven existing creative domains, and deliberately leaves their original-only generation gate intact. Licensed films and interactive cuts may be submitted after separately authorized external production; the existing generation engine cannot generate protected franchises through this extension.

![Studio commerce architecture](graphics/studio-commerce.svg)

## Architecture and lifecycle

```mermaid
flowchart TD
 A[Operator-reviewed performer and IP catalogue] --> B[Scoped contracts and parent franchise graph]
 B --> C[Territory language use and window validation]
 D[Existing original-only CineVerse studio] --> E[Final reviewed MP4 and provenance inventory]
 X[Externally authorized licensed production] --> E
 C --> F[Acquisition submission]
 E --> F
 F --> G[Independent buyer agreement review]
 G --> H[Manual delivery manifest]
 G --> I[Verified net studio receipts]
 I --> J[Talent and studio royalty ledger]
 J --> K[External settlement reconciliation]
 J --> L[Studio revenue analytics]
 B --> M[Lexical two-hop rights retrieval]
```

## Implemented contracts

| Component | Implementation |
|---|---|
| Shared creator commerce | Root commerce.py: reviewed actor registry, licence consent and expiry, disclosure, duplicate screening, YouTube public upload adapter, manual Meta handoff, imported revenue and royalty accounting |
| Digital actor and talent catalogue | Studio property records for performer, writer, director, studio, franchise, music and other assets |
| Franchise licensing | Parent property graph; all declared parent rights required; film, sequel, spin-off, promotion and interactive uses explicitly scoped |
| Territorial rights | Explicit country and language code sets, agreement term covering present and full intended release window, revocation check at each handoff |
| Interactive cinema | Existing original-only branch engine; separate licensed acquisition manifests validate bounded acyclic reachable branch graphs and referenced provenance hashes; no new generation provider |
| Acquisition workflow | Local private catalogue, review, separately recorded signed buyer agreement and manual delivery manifest bound to file hash and scope |
| Provenance | Operator-reviewed scene, provider/model, source inventory hash and output hash, bound to final video hash; hashes are not proof of origin or signatures |
| Rights GraphRAG baseline | Lexical retrieval with two-hop parent expansion and contract evidence hashes; no embeddings or LLM legal reasoning |
| Talent compensation | Integer minor units, contractual basis-point allocations by role/payee, residual creator share, duplicate receipt and period checks |
| Studio analytics | Aggregation by project, currency, role and payee with externally paid/accounted status |
| Settlement | Reconcile exact external allocation; no money transfer |

## Run

From the repository root, use Python 3.10+ and a private SQLite database outside the checkout. Review underlying legal documents outside the program; do not commit them. Input schemas and fictional examples are in tests/test_studio_commerce.py and tests/test_commerce.py. The operator must verify rights, provenance, consent, the final rendered file and source project/revision independently; the submit-local command checks the existing owner, current revision, final-film approval and completed local assembly before creating the manifest. External productions use the independently reviewed submit command; neither route changes the web API or enables licensed generation.

```sh
python studio_commerce.py --db /private/studio.db property --input property.json
python studio_commerce.py --db /private/studio.db contract --input contract.json
python studio_commerce.py --db /private/studio.db rights-graph --query "original world"
python studio_commerce.py --db /private/studio.db submit --input submission.json --video /private/movie.mp4
python studio_commerce.py --db /private/studio.db submit-local --input submission.json # alternative for existing approved local assembly
python studio_commerce.py --db /private/studio.db catalogue
python studio_commerce.py --db /private/studio.db acquisition --input acquisition.json --video /private/movie.mp4
python studio_commerce.py --db /private/studio.db handoff-studio --id submission --video /private/movie.mp4
python studio_commerce.py --db /private/studio.db studio-receipt --input receipt.json
python studio_commerce.py --db /private/studio.db studio-settlement --input settlement.json
python studio_commerce.py --db /private/studio.db studio-dashboard
python commerce.py --help
python -m unittest discover -s tests -p 'test*commerce.py'
```

## Operational boundaries

Only authorized operators may access the database and reviewed media files. The catalogue is a private acquisition queue, not an open marketplace. Reviewers and payees are locally recorded identifiers, not independently authenticated parties; signed documents and actual permissions require separate verification. The territory rules gate delivery manifests, not geofencing an actual streaming service. Existing posts cannot be recalled automatically; withdrawal requires external takedown action. Receipt import covers nonnegative final net amounts, not tax, refunds, minimum guarantees, residual schedules, union requirements, advances, partial payments or FX. No external Netflix API, studio bidding, digital twin cloning or actual licensing/payout transaction is implemented. Do not use the prototype for real transactions without security, legal, accounting, provider and end-to-end acceptance testing.

See [shared commercial workflow](COMMERCIAL_STUDIO.md) for the optional creator-oriented publishing lane.
