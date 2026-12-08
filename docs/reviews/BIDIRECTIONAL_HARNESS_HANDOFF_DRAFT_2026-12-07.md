# Bidirectional MonsterFlow harness handoff — preliminary design
Date: 2026-12-07 Pacific. Status: draft for owning workflow review, not a shipped spec.
Source authorization: PersonalOS task inbox:551477382:r036; Justin's December 7 backlog triage (https://github.com/Jstottlemyer/PersonalOS/blob/6d854690e4441c8f4dce0261664d6c949fb6498f/docs/operations/BACKLOG_TRIAGE_2026-12-07.md). This document does not authorize dispatch, automated merge, new schedules, credential sharing or production changes.

## 1. Baseline and problem
README blob acd9edbd25ad1783f0425b08974b14eaf892af85 describes an eight-command Claude Code workflow, with Codex as optional adversarial reviewer. scripts/autorun/CLAUDE.md blob 3f401540a41180fca6c3c6ca684419b4ec81d64e shows Claude-specific synthesis and parallel persona calls; scripts/autorun/run.sh blob cdf8e7a93c1c83c9e646deb4e507afda8231d13f drives one slug with explicit policy and dry-run contract. BACKLOG.md blob 3c66713274c7958011d5c880bc0a240fc2088ad9 already proposes feature artifact indexes/check packets/manual checkpoints; reuse those concepts, not a new task scheduler. Root AGENTS.md requires graphify report before full architecture review; graphify-out/GRAPH_REPORT.md returned 404 in cloud GitHub. Obtain report in owning checkout before formal /spec; current assessment is limited to the inspected files.

Goal: initiate or resume one feature from either Codex/ChatGPT or Claude Code, retaining one authoritative feature artifact lineage, existing review gates, and explicit runtime/approval provenance. ChatGPT may be an initiating coordination surface without claiming it can access the local checkout. Codex may be primary author where local execution is available; Claude remains first-class author/reviewer. No provider gets authority merely from a handoff document.

## 2. Minimal architecture
- Shared neutral artifact contract: existing docs/specs/<slug>/{spec.md,design.md,stage artifacts}, existing selection.json and verdicts. Do not rename internal design stage to plan or fork the spec tree per provider.
- Thin harness adapters render canonical gate input to the provider and normalize output into a versioned evidence envelope. Gate logic, artifact schema, and acceptance criteria remain provider-independent. The current Claude implementation is the compatibility baseline; extract one gate first, not eight simultaneous rewrites.
- Explicit capabilities (inspect workspace, read/write isolated artifacts, run tests, independent review, supported gate, native session receipt) and health states verified/unavailable/unknown. Provider names or a model string are not proof of capability. A hosted chat without filesystem must yield a copyable, source-pinned handoff packet, not pretend to run a CLI.
- Ownership: owning project checkout is source authority for gate artifacts; GitHub records versions, not runnable queue. PersonalOS may track cross-project work under a single approved task/claim; do not make MonsterFlow depend on PersonalOS for local operation. If two agents share a local checkout use one writer per feature/gate, separate worktrees for review/experiments, compare base SHA + input hashes before promotion. Reject stale writeback; preserve independent reviews as immutable artifacts.
- Permissions: explicit user authorization for merge/deploy/external communication. No secret in packets, no automatic Claude/Codex dispatch by default. Separate read-only review and write-author modes. Do not import transcript or home directories wholesale. Keep existing opt-in metrics privacy behavior.

## 3. Proposed packet v1 (JSON or YAML, explicit schema version)
packet_version, packet_id, project_id, repository, feature_slug, gate (existing identifiers), base_sha, source_task_id (optional), source_invocation_id (optional), artifact_inputs [{relative_path, sha256}], allowed_paths, author_provider, requested_role (author/reviewer), acceptance_ids, gate_policy, user_approval_ref (optional), expected_outputs [{relative_path, schema}], prior_verdict_ref, created_at.
Result envelope: packet_id, provider, native_execution_ref (nullable if unavailable), base_sha, input_digest, output_digests, test evidence [{command, exit_code, output_ref}], verdict, blocked_reason, checkpoint_status, unknown_metrics. Provider-native result or actual local readback is required; a generated summary is not execution evidence. Verify relative paths remain within approved worktree. No hidden defaults for unsupported capabilities or missing approvals.

## 4. Bidirectional flow
A. Claude author → Codex review: existing optional adversarial sidecar remains; adapt its result to common envelope, preserve selection/budget semantics and all findings. A missing Codex runtime is reported as skipped/unavailable, not passed.
B. Codex author → Claude review: Codex creates the same spec/design artifact and input digest; Claude receives read-only packet and writes independent findings to separate scoped path. Gate synthesis compares input digest, resolves findings, and requests owner approval when policy requires. Claude must not silently overwrite Codex authored spec. No external runtime launch in first slice; user supplies packet to already available surface.
C. Cloud ChatGPT initiator: prepare packet with verified repo ref and path; local agent verifies current head and checks out task if governed by PersonalOS. Return provider-native commit/test evidence. A chat session that cannot execute is blocked/handed off, never counted as completed.
D. Resume: reconstruct current gate from canonical artifacts and actual verdict/receipt, not latest chat timestamp. If head/artifact digest changed, invalidate stale review and produce new packet. Do not rerun paid/provider actions on unknown outcome until reconciled.

## 5. Incremental implementation proposal
1. Add pure packet validator + normalized result schema and provider-neutral fixture, read-only consumer; no invocation or install changes. Reuse existing gate identifiers and packet/index ideas from BACKLOG.
2. One bidirectional /spec-review handoff with manual dispatch, existing Claude gate as reference and Codex-authored fixture. Keep current output file format and default behavior. Add explicit capability probe per real harness, not a guessed executable.
3. Validate /blueprint (internal design), /check and /build sequentially; keep existing runtime policies and independent reviewer separation. No new auto-merge path. Only after manual evidence passes consider adapters for local autorun. Separate activation approval required for any automated provider execution.

## 6. Proposed acceptance tests (not yet run)
AC1 Existing Claude-only dry-run unchanged, all expected artifacts present and gate IDs match current contracts.
AC2 Codex author and Claude reviewer fixture round-trip same slug and input hashes; reverse fixture likewise; no duplicate spec directories.
AC3 Stale input/base SHA, path traversal, malformed packet, unknown gate, missing required output or false verdict rejected without modifying canonical state.
AC4 Unsupported/missing runtime, timeout, lost write ownership, unknown external outcome yields blocked/checkpoint with real evidence; no fake success or retry on uncertainty.
AC5 Concurrent two authors on same feature: one accepted writer; competing stale packet cannot overwrite; independent feature may progress.
AC6 Review is bound to the exact input digest; author cannot substitute self-review for independent-provider requirement; missing review must surface to user.
AC7 Existing persona selection and budget limits preserved; missing usage metrics remain unknown, no cross-provider pricing inference.
AC8 A fresh ChatGPT/Codex session resumes from artifacts + receipts, not raw conversation export; existing Claude-only path and local operation without PersonalOS remain functional.
AC9 Negative policy tests: no merge/deploy, credentials or external sends without separately recorded approval; no new scheduler/worker.

Next: owning MonsterFlow workflow retrieves graphify report, inventories existing provider adapter and spec directories, checks for overlapping branch/PR, promotes/edits this draft through /spec, then implements only slice 1 with fixture tests and explicit provider parity evidence. No implementation or execution parity is claimed here.
