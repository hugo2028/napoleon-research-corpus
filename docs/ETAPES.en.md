# What each step of the project brings

**[Version française](ETAPES.md)**

## Purpose

Plugging an OpenAI model into a database of letters is tutorial material. This page shows what sets this work
apart from that setup: the project is replayed step by step, each step adding **one** change to the previous one,
and every step gets the same 37 questions with the same answering model (`LLM_MODEL`). The gap between two
columns therefore measures what one change brings, and nothing else.

## The steps

| # | Step | What changes | Code |
|---|---|---|---|
| 0 | No RAG | the model alone, with what it learnt about Napoleon in training | `baseline/no_rag_api.py` |
| 1 | Raw OCR | tutorial RAG (5 nearest passages) over the 52,001 passages extracted from Gallica, uncorrected OCR | `baseline/etapes.py` |
| 2 | Corrected | the same RAG over the AI-corrected letters (September base) | `baseline/etapes.py` |
| 3 | Dated | the model reads the period the question is about; search is limited to it; letters dated and in order | `baseline/etapes.py` |
| 4 | Reliable dates | current base: true volume 10, corrected years, reliable dates only | `baseline/etapes.py` |
| 5 | Prompt | the project's narration prompt (Napoleon in spring 1821, nothing outside the sources, verbatim quotes) and personal facts | `baseline/etapes.py` |
| 6 | Project | the full tool-using archivist (graph, *Œuvres*, date filters, Gallica links) | `pipeline/napoleon_api.py` |
| — | Control | tutorial RAG (5 nearest neighbours) over the current base | `baseline/naive_rag_api.py` |

The bench is `scripts/compare_baseline.py`; questions come from `scripts/test_questions.py` and
`docs/evaluations/banc_sources.json`. Checks: expected facts and forbidden words, sources outside the question's
period, Gallica links, and every « » quote searched word for word in the attached sources, then in the whole
corpus.

## Results (30 November 2026, 37 questions)

| | 0 No RAG | 1 Raw OCR | 2 Corrected | 3 Dated | 4 Reliable dates | 5 Prompt | 6 Project | Control |
|---|---|---|---|---|---|---|---|---|
| questions without problem | 7/37 | 3/37 | 7/37 | 22/37 | 22/37 | 24/37 | **32/37** | 7/37 |
| facts / anachronisms passed | 5/12 | 3/12 | 4/12 | 6/12 | 6/12 | 10/12 | 10/12 | 4/12 |
| source bench passed | 2/25 | 0/25 | 3/25 | 16/25 | 16/25 | 14/25 | **22/25** | 3/25 |
| attached letters out of period | — | 102/185 | 68/185 | 11/185 | 6/185 | 14/185 | 3/48 | 67/185 |
| attached letters with a Gallica link | — | 0/185 | 0/185 | 0/185 | 0/185 | 0/185 | **39/48** | 0/185 |
| « » quotes | 1 | 54 | 34 | 43 | 60 | 79 | 39 | 53 |
| of which not found (invented or altered) | 1 | 13 | 8 | 11 | 8 | 9 | **1** | 14 |
| mean time per answer | 4.3 s | 7.7 s | 8.3 s | 8.8 s | 8.2 s | 10.8 s | 21.6 s | 5.8 s |

Question-by-question detail, with the answers: [evaluations/comparaison_etapes.md](evaluations/comparaison_etapes.md).

## What each step brings

- **Raw OCR does worse than the model alone** (3 vs 7): 102 of 185 retrieved letters fall outside the question's
  period, often with no readable date, and 13 quotes cannot be found anywhere.
- **AI correction** brings RAG back to the level of the model alone (7/37), the same as the tutorial control.
- **Dated search is the biggest jump**: from 7 to 22 questions; out-of-period letters drop from 68 to 11 of 185.
- **Reliable dates** refine further: 6 out-of-period letters of 185.
- **The project prompt fixes anachronisms**: from 6 to 10 of 12, but not invented quotes (9).
- **The full archivist** brings the rest: 32 of 37, 22 of 25 on the source bench, one quote not found against
  8 to 14 for every other RAG version, and a Gallica link to the edition's page for 39 of 48 attached letters.
  It is also the slowest (21.6 s per answer).

## Limits

- One run per step; a gap of one or two questions is not significant.
- Checks work on words and dates: clear gaps, not nuances.
- Steps 0, 6 and the control ran on 29 November, steps 1 to 5 on 30 November.
- Step 0 fails by design on questions that require a source.
- Two of the project's five failures are checker false negatives: `tour_eiffel` (it says the tower "did not exist
  in my time") and `banc-hors-epoque` (it attaches a genuine 1802 letter on galvanism where no source is
  expected; its one quote not found comes from that answer). The other three are real failures: `naissance`,
  `banc-vendemiaire`, `banc-austerlitz`.
- Reproducibility: the step 1 index is rebuilt with `python baseline/etapes.py index-ocr` (about $0.30 of
  embeddings); the September base used by steps 2 and 3 is not published yet; step 6 (the full API) belongs to
  the application repository and cannot be replayed from the research repository, only its results are here.
