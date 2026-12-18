# ObligationTrace — Policy Obligation Change Detector

A standalone GenLayer Intelligent Contract for tracking a **single identified obligation topic** across consecutive policy or service-agreement snapshots. It distinguishes substantive changes from wording changes and preserves source evidence and assessment history. Intended for the Intelligent Contracts category, not a frontend application.

## Why GenLayer?

Meaning can change even if documents look similar, and wording can change without altering responsibilities. The contract uses GenLayer's custom leader/validator equivalence pattern (`gl.vm.run_nondet_unsafe`): validators independently interpret both complete snapshots and must agree on the same structured finding, including the presence status, cited lines, responsible parties and affected dimensions. The outcome is derived in deterministic Python, not blindly accepted from an AI response.

- Exact UTF-8 SHA-256 checks at version registration and assessment.
- Owner-controlled policy and topic registration, linear parent-linked versions.
- Permissionless assessment and bounded disputed-finding reassessment.
- Every assessment stores the two hashes and IDs, source line numbers and verbatim quotations, change facets, submitter, prior finding ID and round number.
- Malformed output, fabricated parties, bad evidence references and semantic disagreement are rejected rather than recorded as findings.

## Outcomes

| Outcome | Meaning |
|---|---|
| OBLIGATION_ADDED | Topic absent in the previous snapshot, present in the updated one |
| OBLIGATION_REMOVED | Present previously, absent in the updated snapshot |
| OBLIGATION_MODIFIED | Present in both; a material facet changed |
| SEMANTICALLY_UNCHANGED | Present in both; no material facet changed |
| INSUFFICIENT_EVIDENCE | At least one side is uncertain or the topic is absent in both |

Change facets: PARTY, ACTION, DEADLINE, CONDITION, EXCEPTION, MODALITY. Each side has PRESENT, ABSENT or UNCERTAIN status. Source quotes are materialized in deterministic code from agreed line references, rather than trusting generated quotation text.

## State design

Policies are keyed by SHA-256 of canonical JSON [owner, name]. Each policy has its own owner and latest version pointer. Versions use [policy ID, parent ID, document SHA-256] and are append-only; topics use [policy ID, topic]. Assessment pairs are identified by [topic ID, old version ID, new version ID]; assessment IDs use [pair ID, round]. Canonical JSON is UTF-8, sorted keys, compact separators, unescaped Unicode. State uses GenLayer TreeMap collections of JSON strings; view methods return serialized records or an empty string if missing.

| Write method | Arguments |
|---|---|
| register_policy | name |
| register_version | policy_id, parent_id (empty for first), text, expected_sha256, source |
| register_topic | policy_id, topic |
| assess | topic_id, old_id, new_id (must be adjacent, chronological) |
| reassess | latest assessment_id, challenge |

Read methods: get_policy, get_version, get_topic, get_assessment, get_latest. The derive_policy_id, derive_version_id, derive_topic_id view helpers compute deterministic IDs for clients. All IDs are lowercase hexadecimal without 0x. The first assessment is round 0. Reassessment creates a successor record; history is never overwritten. A maximum of three reassessments per pair and one per sender reduce abuse; this is not a Sybil-resistant dispute system.

## Run the tests

Requires Python 3.12 (standard library only).

```sh
python -m unittest discover -s tests -v
python -m py_compile contracts/obligation_trace.py
```

36 behavioral tests exercise all outcomes, normalization, hash and version checks, ownership, state integrity, duplicate protection, forged evidence, simulated independent-validator disagreement and reassessment. These mock the GenVM interface; they are not live network consensus tests.

## Deploy on GenLayer Studio

1. Open [GenLayer Studio](https://studio.genlayer.com/) (stable Studionet, chain 61999).
2. Use the built-in Studio test account and faucet if needed; no external wallet or private key required.
3. Create a new Python contract and import/paste the complete contents of [contracts/obligation_trace.py](contracts/obligation_trace.py).
4. Deploy with no constructor parameters. Wait for a successful transaction and obtain the deployed contract address from the receipt.
5. Follow [examples/studio_demo.md](examples/studio_demo.md) for a reproducible demonstration and check finalized state.
6. Record the exact deployed contract explorer URL and deployment transaction for the Builder submission. Do not substitute a transaction URL for the contract URL.

Official API references: [Equivalence Principle](https://docs.genlayer.com/developers/intelligent-contracts/equivalence-principle), [Calling LLMs](https://docs.genlayer.com/developers/intelligent-contracts/features/calling-llms), [Studio](https://docs.genlayer.com/developers/intelligent-contracts/tools/genlayer-studio).

## Scope and limitations

- MVP compares one explicitly registered obligation topic at a time. It is not an exhaustive automatic inventory of all obligations; register separate topics for individual duties.
- Exact submitted text is stored publicly and capped at 12,000 UTF-8 bytes / 80 lines. One clause per line is recommended. Do not submit confidential data. Long or ambiguous policies should be scoped into self-contained snapshots without omitting relevant exceptions.
- A source reference is supplied by the registrant, not fetched or authenticated by the contract. The hash proves integrity of the supplied bytes, not issuer authenticity, publication date or completeness.
- The absence finding is limited to the supplied snapshots. Model disagreement can delay or prevent consensus; conservative matching intentionally favors evidence integrity over availability.
- Findings are documented-policy comparisons, not legal conclusions, automatic compliance certification or enforcement.
- Reassessment reason and document text are untrusted model inputs. Delimitation and independently enforced structure mitigate, but do not eliminate, model prompt-injection risk.

MIT licensed.
