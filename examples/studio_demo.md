# Reproducible Studio demonstration

The two policy samples in demo.json are synthetic, not claims about a real provider. Copy exact text with a literal newline between the clauses, no trailing newline. Hashes are precomputed for those exact UTF-8 strings.

1. Call register_policy("Demo service terms") from the built-in account. Read the ID from the write result or call derive_policy_id with the exact account address and name.
2. Call register_version(policy_id, "", first text, first sha256, "synthetic:terms-v1"). Capture the first version ID (or derive it).
3. Call register_version(policy_id, first_version_id, second text, second sha256, "synthetic:terms-v2").
4. Call register_topic(policy_id, "Customer notification deadline").
5. Call assess(topic_id, first_version_id, second_version_id).
6. Call get_latest(topic_id, first_version_id, second_version_id), then get_assessment(result_id).
7. Expected finding: OBLIGATION_MODIFIED with DEADLINE facet, both sides PRESENT, both citing line 1 and Customer. The cited old/new text should show 30 vs 10 days. This is an expected result, not a recorded network execution.
8. Register another topic "Provider encryption duty" and assess the same pair. Expected SEMANTICALLY_UNCHANGED with line 2 evidence on both sides.
9. Call reassess with a current assessment ID and a short reason, e.g. "Check whether another line qualifies the deadline". Read the original and new IDs separately and verify the previous field and updated latest pointer.

A write must reach successful execution and finality before using it as review evidence. Record the actual transaction hash, contract address, explorer URL, status and observed result. Never publish account secrets.
