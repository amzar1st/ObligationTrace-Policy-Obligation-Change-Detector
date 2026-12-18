# Deployment and submission status

Checked: 2026-12-18 (Sri Lanka time).

- Implementation source commit: [48b581a9e43cba7f1e6fb31ea94c26128e4f64a5](https://github.com/amzar1st/ObligationTrace-Policy-Obligation-Change-Detector/commit/48b581a9e43cba7f1e6fb31ea94c26128e4f64a5)
- Local tests: 36 passed (mocked GenVM boundary), Python syntax compile passed.
- Studio: the exact contract source was imported as `obligation_trace.py` using the built-in account. No external wallet was connected.
- Deployment: **successful on Studionet** (chain 61999, Normal / Full Consensus). GenLayer Studio reported Contract deployed; the Explorer displayed constructor GenVM result SUCCESS, consensus Accepted, transaction status ACCEPTED.
- Contract: `0x7725DFaEAef0bC39560E024B0D8deC9877ac4812`
- Explorer contract URL: https://explorer-studio.genlayer.com/address/0x7725DFaEAef0bC39560E024B0D8deC9877ac4812
- Deployment transaction: https://explorer-studio.genlayer.com/tx/0x9c2a878b6e09cefdd1dbb6f439f1c78796284e340d6f04dacb4f3bcfde73bf82
- Creator: `0xd410A16A05022918E5F8FBC0f4aCBA41AD86F00C` (Studio built-in account).
- Explorer displayed creation on Dec 18, 2026 at 10:16:24 AM. Verified directly in Studio and Explorer. Finality beyond ACCEPTED and the live policy assessment demo have not yet been verified.

## Submission draft (Intelligent Contracts category)

**Title:** ObligationTrace — Policy Obligation Change Detector

**Summary:** ObligationTrace compares tracked policy obligations across hash-verified, parent-linked document versions. GenLayer validators independently review both complete snapshots and must agree on presence, source clause references, responsible parties and substantive change facets. Deterministic logic derives five outcomes: added, removed, modified, semantically unchanged or insufficient evidence. Every assessment retains exact source quotations, document hashes and immutable revision history. Disputes create bounded reassessments without overwriting earlier records. The standalone contract includes 36 mocked behavioral tests and a reproducible synthetic deadline-change demo. MVP evaluates one registered obligation topic per assessment; source integrity is verified, not issuer authenticity.

**Repository:** https://github.com/amzar1st/ObligationTrace-Policy-Obligation-Change-Detector

**Required evidence (verified contract URL):** https://explorer-studio.genlayer.com/address/0x7725DFaEAef0bC39560E024B0D8deC9877ac4812
