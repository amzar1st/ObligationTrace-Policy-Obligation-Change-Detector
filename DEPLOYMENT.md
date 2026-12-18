# Deployment and submission status

Checked: 2026-12-18 (Sri Lanka time).

- Implementation source commit: [48b581a9e43cba7f1e6fb31ea94c26128e4f64a5](https://github.com/amzar1st/ObligationTrace-Policy-Obligation-Change-Detector/commit/48b581a9e43cba7f1e6fb31ea94c26128e4f64a5)
- Local tests: 36 passed (mocked GenVM boundary), Python syntax compile passed.
- Studio: the exact contract source was imported as `obligation_trace.py` using the built-in account. No external wallet was connected.
- Deployment: **not completed**. Stable Studio displayed zero validators; Clarke and Bradbury connections displayed no available validators and could not load the contract schema. Studio API requests returned HTTP 429. No contract deployment transaction was sent.
- Contract explorer URL: not yet available. Do not claim deployment or use a fabricated Explorer URL.
- Remaining steps: once the network and schema are available, deploy the source, verify successful receipt and contract address, run the demo, record final state and exact Explorer contract URL.

## Submission draft (Intelligent Contracts category)

**Title:** ObligationTrace — Policy Obligation Change Detector

**Summary:** ObligationTrace compares tracked policy obligations across hash-verified, parent-linked document versions. GenLayer validators independently review both complete snapshots and must agree on presence, source clause references, responsible parties and substantive change facets. Deterministic logic derives five outcomes: added, removed, modified, semantically unchanged or insufficient evidence. Every assessment retains exact source quotations, document hashes and immutable revision history. Disputes create bounded reassessments without overwriting earlier records. The standalone contract includes 36 mocked behavioral tests and a reproducible synthetic deadline-change demo. MVP evaluates one registered obligation topic per assessment; source integrity is verified, not issuer authenticity.

**Repository:** https://github.com/amzar1st/ObligationTrace-Policy-Obligation-Change-Detector

**Required evidence:** Add the actual deployed GenLayer Explorer contract URL after deployment.
