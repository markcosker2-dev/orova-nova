---
name: 0030-marketing-intel-pipeline-and-knowledge-base
description: Marketing-intelligence knowledge lives in the vault with a resumable transcript pipeline; raw transcripts stay out of git
type: decision
created: 2026-12-22
status: active
tags: [adr, marketing-intel, knowledge, proposed]
---

# ADR-0030: Marketing-intelligence pipeline and knowledge base

**Status:** Proposed (draft PR, waits for Mark) · **Date:** 2026-12-22 · **Asked by:** Mark (marketing-intelligence brief, 19 Dec; "go", 21 Dec)

## Context

Mark supplied 31 video sources and asked for a traceable knowledge base,
skills and evaluations built from them. The extension-first rule asks
whether an existing abstraction fits. `knowledge/` (ADR-0005) holds compiled
structured facts, not narrative. The vault holds curated narrative. Nothing
tracks processing of external sources.

## Decision

- Narrative marketing knowledge goes in `vault/90-docs/marketing-intel/`
  (an extension of the vault), not `knowledge/`.
- One new small abstraction, justified here: a **processing register**
  (`register.json`, single owner of ingestion state; `register.md` is a
  generated projection) and `scripts/marketing_intel.py` to fill it. No
  existing table or log tracks third-party sources, and putting this in
  Nova's DB would mix it with production data for no gain.
- Raw transcripts never enter git (public repo, third-party copyright); they
  live in the shared project folder or a gitignored local folder.
- Extraction is AI work; deterministic code validates every finding
  (timestamp inside the video, known category and evidence type, a test).
- Skills are written only once the KB can fill them, each with evals.
- Future Meta API writes extend `app/client_engine/` behind deterministic
  budget and approval guards, writes off by default.

## Consequences

- Findings are traceable to a source and timestamp; opinions, anecdotes and
  verified facts stay labelled.
- Extraction can stop and resume at any section.
- Nothing changes Nova's runtime; this PR is a script, a test and docs.
