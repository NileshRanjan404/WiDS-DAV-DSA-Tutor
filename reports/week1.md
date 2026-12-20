# Week 1 Report: NileshRanjan404

## Setup
- LLM provider and model: **not run yet** (no API key was set up when this was written).
- Embedding model: all-MiniLM-L6-v2 (default). **Not run yet:** the model could not be downloaded.
- Levels completed (`pytest tests/week1` = 40 passed): T0 code only, T1: 1-2-3, T2: 1-2-3 (tuning done), T3: 1-2-3 code only, T4: 1-2-3 (BM25 only), T5: code only.

## Task 0: First LLM call
- `llm.chat()` implemented with retry on errors. Hallucination hunt, system-prompt test and latency numbers still **TO DO** (need an API key).

## Task 1: Corpus and chunking
| | fixed-size (1000/100) | heading-based only | + size rules (final) |
|---|---|---|---|
| chunks (164 articles) | 1858 | 1048 | 1124 |
| min / median / max chars | 108 / 1000 / 1000 | 31 / 966 / 15775 | 62 / 1193 / 7061 |

- Badly cut fixed-size chunks: 390 of 1858 have an unclosed code fence. E.g. `algebra/balanced-ternary.md#f1` starts in the middle of a code block, and `#f1` ends mid-sentence ("`2` is turned i"). Both lose the context needed to match a query.
- Design decision: noise sections (Practice Problems etc.) are dropped. Note: `knapsack.md` "Practise Problems" (British spelling) is NOT in the noise list and shows up in BM25 results for an unrelated query. Worth adding.

## Task 2: BM25
- Worked example ("negative weights") passes the test against the reference formula.
- Worked: "fenwick tree prefix sum" (rare word "fenwick" dominates). Failed: "how do I order tasks so each comes after the ones it depends on" (no keyword "topological"; matched a link-list chunk), "can I paint a graph with two colours" (matched "paint" in tree_painting, not bipartite check).
- Level 3: speed 0.545 ms -> 0.011 ms per query (~50x) with an inverted index. Versus `rank_bm25`: top-5 overlap 4-5 of 5 per query; differences come from IDF handling of common words and tokenisation.
- k1/b grid, Recall@5 over all 20 questions: best 0.70 (several cells), worst 0.583 (k1=2.0, b=0.3). The spread among good settings is 0.025 (one question), so it is noise. Keep defaults.

## Task 3: Embeddings
Code written (cosine, normalize_rows, DenseRetriever with cache, RRF). **Comparison table not filled yet**: the model could not be downloaded.

## Task 4: Benchmark and evaluation
`benchmark/concept_set/NileshRanjan404.jsonl` (10 questions, 3+ topics, 3 easy / 4 medium / 3 hard, validator: 0 errors).

**All questions (20), BM25:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.37 | 0.58 | 0.68 | 0.82 | 0.66 |
| dense | TO DO | | | | |

**My 10 questions, BM25:** 0.35 / 0.55 / 0.70 / 0.85, MRR 0.69.

Chunking experiment (BM25, all 20 questions, Recall@5 / @10 / MRR): fixed 0.68 / 0.78 / 0.65; headings only 0.68 / 0.87 / 0.64; final 0.68 / 0.82 / 0.66. Differences are within noise at this size.

**Failures (BM25, from my questions):**
1. 03 (static range sums): gold is fenwick + sparse table, only sparse table found; "prefix sum" idea isn't in the query words.
2. 04 (minimum-cost connection): no word "spanning tree"; found Prim only.
3. 05 (longest increasing run): query avoids "subsequence"; matched unrelated articles.
4. 09 (closest shared ancestor): words "ancestor" matched LCA articles but only some of the gold ones in top 5.
5. 10 (pattern in text): "pattern", "text" matched suffix automaton/FFT before prefix-function.
Pattern: queries that describe a problem without the algorithm's name are where keyword search fails.

## Task 5: RAG with citations
Code written (`extract_citations`, `format_sources`, `build_messages`, `check_citations`). `compare_baseline.py` and the refusal test **not run yet** (need an API key).

## Reflection
- The most surprising thing this week:
- What still feels fuzzy:
- 3 questions for my mentor:
