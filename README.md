# CliniClarify 2.0 — Evidence-Audited Medical RAG System

![Status](https://img.shields.io/badge/Status-Under%20Development-orange)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Domain](https://img.shields.io/badge/Domain-Healthcare%20AI-green)

## Overview

CliniClarify 2.0 is an evidence-audited Retrieval-Augmented Generation (RAG) system designed to translate complex clinical notes into accessible, patient-friendly explanations grounded in trusted medical reference documents.

The project explores the development of reliable, explainable and evidence-grounded medical information systems by combining deterministic clinical abbreviation expansion, structure-aware document processing, hybrid information retrieval, structured generation and claim-level evidence verification.

The proposed system emphasizes retrieval quality, source traceability, factual consistency and systematic evaluation throughout the pipeline.

**Project Status:** Work in progress. Abbreviation expansion and document ingestion are implemented and tested. The chunking implementation is written, with tests still in progress. Retrieval, generation, auditing and end-to-end evaluation remain planned or under development.

## Problem Statement

Clinical notes frequently contain medical terminology, abbreviations and complex descriptions that can be difficult for patients to understand.

Although Large Language Models can simplify such information, they introduce several reliability challenges:

- Unsupported or hallucinated medical claims.
- Incorrect expansion of ambiguous clinical abbreviations.
- Retrieval of irrelevant or incomplete medical information.
- Loss of important context during document processing.
- Limited traceability between generated claims and supporting evidence.
- Difficulty distinguishing information explicitly present in clinical notes from externally retrieved medical information.

CliniClarify aims to investigate and address these challenges through a modular, evidence-grounded RAG architecture.

## Project Objectives

- Develop a modular medical information retrieval pipeline.
- Preserve source integrity throughout document processing.
- Compare lexical, dense and hybrid retrieval approaches.
- Experiment with different document chunking strategies.
- Generate structured, patient-friendly explanations.
- Verify individual generated claims against available evidence.
- Evaluate retrieval quality and generation reliability systematically.
- Maintain reproducible experiments and testable software components.

## System Architecture

The proposed architecture consists of two major pipelines.

### Offline Indexing Pipeline

```text
Medical Reference Documents
            |
            v
Document Discovery and Ingestion
            |
            v
Metadata Extraction and SHA-256 Deduplication
            |
            v
Document Chunking
            |
            +-----------------------+
            |                       |
            v                       v
Dense Embedding Generation      BM25 Indexing
            |                       |
            v                       v
Dense Vector Index             Lexical Index
```

### Online Retrieval and Generation Pipeline

```text
Clinical Note
      |
      v
Input Validation
      |
      v
Deterministic Abbreviation Expansion
      |
      v
Query Preparation
      |
      +-----------------------+
      |                       |
      v                       v
Dense Retrieval          BM25 Retrieval
      |                       |
      +-----------+-----------+
                  |
                  v
       Hybrid Rank Fusion (RRF)
                  |
                  v
       Context and Evidence Builder
                  |
                  v
        Structured LLM Generation
                  |
                  v
        Claim-Level Evidence Audit
                  |
                  v
       Patient-Friendly Explanation
          with Supporting Evidence
```

The complete online pipeline represents the target architecture rather than the currently completed implementation.

## Core Components

### 1. Clinical Abbreviation Expansion

**Status: Implemented**

A deterministic, dictionary-based clinical abbreviation expansion system that conservatively processes abbreviations appearing in clinical notes.

Key features:

- Structured clinical abbreviation dictionary.
- Regular expression-based candidate detection.
- Separate handling of ambiguous and cautionary abbreviations.
- Identification of unknown abbreviations.
- First-occurrence expansion.
- Idempotent processing.
- Original clinical note preservation.
- Duplicate dictionary entry detection.
- Empty-field validation.
- Structured expansion records.

Ambiguous abbreviations are intentionally not expanded automatically to reduce the risk of introducing unsupported clinical interpretations.

### 2. Document Ingestion

**Status: Implemented and unit-tested**

A deterministic document ingestion pipeline for processing medical reference documents.

Key features:

- Recursive document discovery.
- Deterministic file ordering.
- UTF-8 text loading.
- Minimal, non-destructive text normalization.
- SHA-256 content hashing.
- Exact duplicate document detection.
- Stable document identifiers.
- Metadata extraction.
- Empty-document and directory validation.

Documents are represented through structured `DocumentRecord` objects containing source information, document identifiers, categories, text and content hashes.

### 3. Document Chunking

**Status: Implementation written; unit testing in progress**

The chunking module supports three document representation strategies for controlled retrieval experiments.

| Strategy | Purpose |
|---|---|
| Whole-document representation | Comparison baseline |
| Fixed-token chunking | Standard retrieval baseline and fallback |
| Section-aware recursive chunking | Primary proposed strategy |

The primary strategy progressively splits oversized text using meaningful document boundaries.

```text
Document
   |
Sections
   |
Paragraphs
   |
Sentences
   |
Fixed-token Windows
```

Key features:

- Model-compatible tokenization.
- Hugging Face tokenizer offset mappings.
- Rule-based medical section detection.
- Paragraph and sentence boundary extraction.
- Recursive structural splitting.
- Adjacent text-unit merging.
- Overlapping token windows.
- Deterministic chunk identifiers.
- Document-relative character offsets.
- Source metadata preservation.
- Chunk size and overlap validation.

The initial chunking configuration is:

- Maximum content length: 220 tokens.
- Fixed-window overlap: 30 tokens.
- Tokenizer: `sentence-transformers/all-MiniLM-L6-v2`.

These parameters are initial engineering heuristics and will be evaluated experimentally.

Source traceability is maintained through the following intended invariant:

```python
document.text[chunk.start_offset:chunk.end_offset] == chunk.text
```

This enables retrieved passages to be mapped directly back to their source documents.

### 4. Dense Retrieval

**Status: Under development**

The dense retrieval component is designed to implement semantic search over document chunks using normalized vector representations.

Planned architecture:

- Sentence Transformers embedding model.
- `all-MiniLM-L6-v2` embeddings.
- 384-dimensional dense vectors.
- L2 embedding normalization.
- Cosine similarity through normalized dot products.
- NumPy-based exact nearest-neighbor search.
- Deterministic Top-K ranking.
- Structured retrieval results.
- Embedding-to-chunk metadata alignment.

NumPy-based exact search has been selected over approximate vector indexing for the initial implementation because the current reference corpus is small. This also provides greater control over similarity calculation and retrieval evaluation.

### 5. Lexical Retrieval

**Status: Planned**

A BM25-based lexical retrieval component will complement dense semantic retrieval.

Planned features:

- Lexical tokenization.
- Term-frequency-based document representation.
- Inverse document frequency.
- Document length normalization.
- BM25 relevance scoring.
- Top-K passage retrieval.

This component is particularly relevant for medical terminology, medication names and exact keyword matching.

### 6. Hybrid Retrieval

**Status: Planned**

Dense and BM25 retrieval results will be combined using Reciprocal Rank Fusion (RRF).

Hybrid retrieval aims to leverage the complementary strengths of lexical and semantic search without requiring direct comparison of their differently scaled relevance scores.

The system will compare:

- Dense-only retrieval.
- BM25-only retrieval.
- Hybrid retrieval.

### 7. Structured Generation

**Status: Planned**

The generation component will produce structured explanations grounded in the original clinical note and retrieved reference passages.

Planned features:

- Evidence-aware prompt construction.
- Structured output generation.
- Explicit evidence identifiers.
- Separation of note-derived and reference-derived information.
- Output schema validation.
- Patient-friendly medical explanations.

### 8. Claim-Level Evidence Auditing

**Status: Planned**

Generated explanations will undergo claim-level verification against the original clinical note and retrieved medical references.

The proposed evidence classification framework includes:

| Classification | Meaning |
|---|---|
| `NOTE_SUPPORTED` | Supported by the original clinical note |
| `REFERENCE_SUPPORTED` | Supported by retrieved medical references |
| `CONTRADICTED` | Contradicted by available evidence |
| `INSUFFICIENT_EVIDENCE` | Adequate supporting evidence was not found |
| `AUDIT_ERROR` | Evidence verification could not be completed |

The objective is to investigate whether explicit claim auditing can improve the reliability and traceability of generated medical explanations.

## Knowledge Base

The current knowledge base consists of curated medical reference documents derived from MedlinePlus, covering selected medical conditions and medications.

Medical conditions:

- Chronic Obstructive Pulmonary Disease (COPD)
- Diabetes
- Hypertension
- Pneumonia
- Urinary Tract Infection (UTI)
- Chest Pain

Medications:

- Albuterol
- Aspirin
- Atovaquone
- Co-trimoxazole
- Metoprolol
- Prednisone

Reference source: [MedlinePlus — U.S. National Library of Medicine](https://medlineplus.gov/)

The current corpus is intentionally limited to support controlled development and reproducible retrieval experiments.

Clinical-note experiments are intended to use synthetic or appropriately de-identified data. Dataset provenance, licensing, and suitability for public redistribution should be verified before use or publication.

## Key Architectural Decisions

| Component | Selected Approach |
|---|---|
| Abbreviation expansion | Deterministic dictionary-based processing |
| Document ingestion | File-based batch ingestion |
| Duplicate detection | SHA-256 content hashing |
| Primary chunking | Section-aware recursive splitting |
| Chunking baselines | Whole-document and fixed-token |
| Tokenization | Hugging Face Transformers |
| Embedding model | all-MiniLM-L6-v2 |
| Dense vector search | NumPy exact nearest-neighbor search |
| Similarity metric | Cosine similarity |
| Lexical retrieval | BM25 |
| Hybrid ranking | Reciprocal Rank Fusion |
| Generation | Structured evidence-grounded generation |
| Verification | Claim-level evidence auditing |
| Backend | FastAPI (planned) |
| Testing | Pytest |

The architectural decisions prioritize modularity, deterministic processing, reproducibility and implementation simplicity before introducing additional system complexity.

## Technology Stack

### Implemented / Current

- Python
- Hugging Face Transformers
- Pandas
- Regular Expressions
- Dataclasses
- Pathlib
- Hashlib
- Pytest

### Planned / Under Development

- Sentence Transformers
- NumPy
- BM25
- Large Language Models
- Pydantic
- FastAPI
- SQLite

## Repository Structure

Current core module organization:

```text
CliniClarify/
|
|-- data/
|   |-- knowledge_base/
|   |   |-- Conditions/
|   |   |-- Medications/
|
|-- services/
|   |-- expander.py
|   |-- ingestion.py
|   |-- chunker.py
|
|-- tests/
|   |-- test_expander.py
|   |-- test_ingestion.py
|   |-- test_chunker.py
|
|-- README.md
```

Additional retrieval, generation, auditing and evaluation modules will be introduced as development progresses.

## Testing and Software Engineering

The project follows a modular and incremental development approach.

Each component is designed, implemented and independently tested before integration into the larger system.

Testing areas include:

- Abbreviation expansion correctness.
- Ambiguity and caution handling.
- Expansion idempotency.
- Document discovery and metadata extraction.
- Content hashing and duplicate detection.
- Chunk boundary detection.
- Token size constraints.
- Character offset integrity.
- Deterministic identifiers.
- Source content preservation.
- Invalid input handling.

Unit tests are implemented using Pytest. Integration, regression and end-to-end testing will be performed as additional components are completed.

## Evaluation Strategy

The project will conduct controlled experiments to assess the contribution of individual architectural decisions.

### Chunking Evaluation

Compare:

- Whole-document representation.
- Fixed-token chunking.
- Section-aware recursive chunking.
- Different chunk sizes and overlap configurations.

### Retrieval Evaluation

Compare:

- BM25 retrieval.
- Dense semantic retrieval.
- Hybrid retrieval.

Proposed evaluation metrics:

- Recall@K
- Precision@K
- Mean Reciprocal Rank (MRR)
- Normalized Discounted Cumulative Gain (nDCG)
- Retrieval latency

### Generation and Evidence Evaluation

Proposed evaluation areas:

- Claim support rate.
- Unsupported claim rate.
- Contradiction rate.
- Evidence attribution accuracy.
- Source traceability.
- Generation latency.

Experimental results will be documented after the relevant components are implemented and evaluated.

## Development Roadmap

### P0 — Core System

- [x] Deterministic abbreviation expansion
- [x] Document ingestion and metadata extraction
- [x] Content hashing and deduplication
- [x] Fixed-token chunking
- [x] Section-aware recursive chunking
- [ ] Complete chunking unit tests
- [ ] Dense retrieval
- [ ] BM25 retrieval
- [ ] Hybrid retrieval
- [ ] Structured generation
- [ ] Claim-level evidence auditing
- [ ] Retrieval and generation evaluation
- [ ] FastAPI backend and system integration

### P1 — Retrieval and Reliability Enhancements

- [ ] Multi-query retrieval
- [ ] Cross-encoder reranking
- [ ] Bounded corrective retrieval
- [ ] Claim-level reflective correction
- [ ] SQLite-based encounter comparison

### P2 — Experimental Extensions

- [ ] Learned sparse retrieval
- [ ] Three-way retrieval fusion
- [ ] Conditional multi-hop retrieval
- [ ] Semantic chunking experiments
- [ ] Hierarchical retrieval experiments
- [ ] Alternative embedding model evaluation

## Design Philosophy

CliniClarify is being developed with an emphasis on:

- Learning through implementation.
- First-principles understanding of retrieval algorithms.
- Modular software architecture.
- Explicit architectural trade-offs.
- Test-driven validation of component behavior.
- Reproducible experimentation.
- Evidence-grounded AI systems.
- Avoiding unnecessary abstractions and premature optimization.

The system prioritizes establishing a reliable baseline before introducing advanced retrieval and generation techniques.

## Disclaimer

CliniClarify is an educational and experimental AI/ML project. It is not a medical diagnostic system, clinical decision-support product or substitute for professional medical advice.

The system is intended to explore evidence-grounded clinical information explanation and retrieval techniques.

## Project Status

This repository is under active development. Architecture, implementation details, experimental configurations and evaluation results will be updated as development progresses.