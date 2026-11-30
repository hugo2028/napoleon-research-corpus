# Napoleon, what he wrote that day

**A research corpus: Napoleon's correspondence, dated to the day, and what language models can do with it
without betraying it.**

**[Version française](README.md)**

## The idea

Memoirs and biographies tell the story afterwards: the author knows the ending, summarises and justifies. A
letter is written *in* the moment, with what Napoleon knows that day. This repository starts from a simple,
checkable constraint:

> **Napoleon only says what he wrote, that day.**

The work is to make that constraint hold at scale: extract the letters from nineteenth-century editions, clean
them without rewriting them, date them reliably, then link them (people, places, units) without inventing links.

This is the research core of the project. The application that lets Napoleon speak from these letters lives in
a separate repository: [napoleon-story-talking](https://github.com/hugo2028/napoleon-story-talking).

## The corpus at a glance

| Step | Result |
|---|---|
| Sources | 56 files: 50 volumes or pamphlets from Gallica (BnF), 6 books from Project Gutenberg |
| Extraction | 52,001 passages, 7.9 million words, with title, date, place and recipient when present |
| AI cleaning | 51,836 passages reviewed: 36,857 kept, 14,979 rejected, each with its reason |
| Dates | 27,111 kept passages have a date; passages without a reliable date are excluded |
| Final base | 26,003 dated passages, 96.6 % to the day, plus 4,238 passages from the *Œuvres* |

Details, sources and choices: [docs/CORPUS.en.md](docs/CORPUS.en.md). The texts themselves are in French.

## Three source levels, never silently mixed

1. **Dated letters**, written in the moment: orders, letters, bulletins, proclamations. The core, the only
   level evaluated and the only one used for the graph.
2. **His own retrospective writings**: Saint Helena *Œuvres*, dictated campaign accounts.
3. **Witnesses** (Las Cases, Gourgaud, Montholon…): not in this repository.

## Repository layout

| Folder | Content |
|---|---|
| `napoleon-corpus/sources/` | Source texts (Gallica and Gutenberg HTML), public domain |
| `napoleon-corpus/metadata/` | Episodes, timeline, corrected and arbitrated dates, source policy, cleaning prompts |
| `pipeline/` | Extraction, LLM cleaning, date rescue, RAG index and evaluations |
| `scripts/` | Date checks and arbitration, coverage audit, source benchmark |
| `graphe/` | Knowledge graph: [protocol](graphe/PROTOCOLE.md), scripts, Wikidata registry, readings, evaluations |
| `finetune/` | The Mistral-7B (QLoRA) experiment, which showed that a learnt voice is not a source |
| `docs/` | Corpus construction, coverage, dates to check, unpublished letters, evaluations |

Heavy data (extracted passages, cleaned texts, datasets, manifest: ≈ 530 MB) is published in the `corpus-v1`
release: `python scripts/download_data.py`.

## What each step brings

From the model alone to the full project, step by step, on the same 37 questions: what sets this work apart
from a model plugged into a database of letters. See [docs/ETAPES.en.md](docs/ETAPES.en.md).

## Licences

Code: MIT. Data produced by the project: CC BY 4.0. Source texts: public domain; Gallica content is free for
non-commercial reuse with attribution, commercial reuse follows the BnF terms. See [LICENSE](LICENSE).

## Cite

Hugo GILBERT, *napoleon-research-corpus: Napoleon's correspondence, dated and linked*, 2026,
https://github.com/hugo2028/napoleon-research-corpus.
