# Week 1 Report: NileshRanjan404

## Setup
- LLM: openai/gpt-oss-20b through the Groq API. I started with llama-3.3-70b-versatile (the default in .env.example) but my key got a 404 for it, so I listed the models my key could use and switched.
- Embedding model: sentence-transformers/all-MiniLM-L6-v2 (default).
- Levels done: T0 levels 1-3, T1 levels 1-3, T2 levels 1-3, T3 levels 1-3, T4 levels 1-3, T5 levels 1-2 plus part of level 3 (the "not in my notes" test with 5 questions and one prompt experiment). All 40 tests pass (pytest tests/week1).

## Task 0: First LLM call
- chat() is a plain call to the chat completions endpoint with a retry loop (3 attempts, waiting 5 s and then 10 s between them) in case the free tier rate-limits me. Every successful call is also added to a list called LOG (model, seconds, prompt tokens, completion tokens) and summary() prints the number of calls, the average latency and the total tokens. The tests do not check this part. I tried it with a fake API client that fails once: it waited 5 seconds, retried and logged the call.
- Hallucination caught: I asked the plain model "What is the D'Esopo-Pape algorithm and when can it be slow?". It said a vertex is pushed to the front of the deque when the edge weight is negative and to the back otherwise. That is made up. In the notes (graph/desopo_pape.md) the rule depends on the vertex's state: a vertex that was already processed and then improved goes to the front, a newly reached one goes to the back. Nothing there depends on the sign of the weight. The answer was also cut off before it got to the "when is it slow" part.
- Temperature and latency: I asked the same question ("Explain what BM25 is in two sentences") twice at temperature 0.0, 0.7 and 1.2. At 0.0 both runs gave exactly the same text. At 0.7 and 1.2 the wording changed between runs, for example one run said 'ranking function' and the other said 'probabilistic information-retrieval model', but the content was the same. Calls took about 0.4 to 0.9 seconds each (first call 0.94 s, the rest 0.44 to 0.65 s), so Groq is fast enough that I never noticed the delay. That was an easy question, so I tried a harder one next.
- Temperature on a harder question: I asked the D'Esopo-Pape question again, 3 times at temperature 0.0 and 3 times at 1.2, with max_tokens set to 1500. All three runs at 0.0 came back empty. I called the API directly to see why: finish_reason was length and 1498 of the 1500 tokens went to the model's hidden reasoning, so there was no room left for the answer. At 1.2 the same call spent 814 tokens on reasoning and did write an answer (which was still cut off by the limit). So with this model max_tokens has to cover the thinking as well as the answer, and a low limit can give an empty reply instead of just a short one. This may also be part of why some plain answers earlier were cut off. I did not retry 0.0 with a bigger limit, so I can't say how those answers would have compared. The three answers at 1.2 all got D'Esopo-Pape wrong, each in a different way: front of the deque if dist[v] is smaller than dist[front], front for a negative edge, and front if the distance improved. The notes say it depends on whether the vertex was already processed. All three also said the worst case is O(VE) like Bellman-Ford, but the notes say exponential, and one answer made up benchmark numbers. Three different wrong rules suggests the model is guessing here.
- Side note: max_tokens is 800 in llm.chat(), and the plain answers kept getting cut off in the middle of an example because of it.

## Task 1: Corpus and chunking
| | fixed-size (1000/100) | headings only | headings + size rules (final) |
|---|---|---|---|
| chunks (164 articles) | 1858 | 1040 | 1118 |
| min / median / max chars | 108 / 1000 / 1000 | 31 / 974 / 15775 | 62 / 1199 / 7061 |

- Badly cut fixed-size chunks: 390 of the 1858 fixed chunks have a code fence that opens but never closes. For example algebra/balanced-ternary.md#f1 starts in the middle of a code block, and it ends in the middle of a sentence ("2 is turned i"). A search hit on a chunk like that shows half a code block with no explanation of what it is.
- Design decision: I drop the 'Practice Problems' style sections because they are only lists of links. While searching I noticed that knapsack.md uses the heading 'Practise Problems' (British spelling), which was not on the noise list, so a chunk made only of 8 links from it showed up in results for unrelated queries. The mentors confirmed this in the course chat and suggested a second check on the content, so I fixed it after my first runs. I added 'practise problems' to the noise list and made the heading check ignore a trailing colon, because headings like 'Practice problems:' slipped through in 4 articles too. That removed 3 chunks and cleaned the link lists off 2 chunks that also held code (euler_path and finding-cycle). Then I added is_link_list(), which drops a chunk when most of its non-empty lines are link bullets (at least 3 lines, so tiny chunks are safe). Link-looking lines inside code blocks are not counted as links, but code lines still count in the total: if I skipped code lines completely, as first suggested, the two chunks above would have been flagged and their code lost. The content check removed 3 more chunks (a reference list in halfplane-intersection, the 'Related problems in online judges' list in bellman_ford and a 'Literature' list in hungarian-algorithm). In total the corpus went from 1124 to 1118 chunks. After the fix the knapsack link list is no longer the top result for 'how do I order tasks so each comes after the ones it depends on'.
- Everything I measured before this fix used the 1124-chunk corpus: the RAG answers in Task 5 and the prompt experiment. The retrieval tables below were measured again after the fix.

## Task 2: BM25
- Worked example: score(["negative", "weights"]) on the 3-document example from Retrieval 101 matches the reference numbers, and the tests compare against a slow version of the formula.
- Worked: "fenwick tree prefix sum". "fenwick" is a rare word, so it dominates and the Fenwick article comes first.
- Failed: "how do I order tasks so each comes after the ones it depends on". The word "topological" is not in the query, so BM25 returned a link list from the knapsack article (that was before I fixed the chunker, see Task 1). After the fix the link list is gone, but BM25 still does not find the topological sort article. Also failed: "can I paint a graph with two colours", which matched "paint" in the tree painting article instead of the bipartite check.
- Level 3: an inverted index made one query go from about 0.55 ms to 0.011 ms (roughly 50x). Compared with rank_bm25, the top 5 overlapped 4 to 5 out of 5 per query, the differences being in how common words are weighted and in tokenisation.
- k1 and b: I tried k1 in {0.9, 1.2, 1.5, 2.0} and b in {0.3, 0.5, 0.75, 1.0} and looked at Recall@5 on all 20 questions. After the chunker fix every cell lands between 0.625 and 0.675 (before the fix it was 0.583 to 0.70), and the default 1.5 / 0.75 gives 0.625. The spread is one question, which is inside the noise for so few questions, so I kept the defaults.

## Task 3: Embeddings
| query | BM25 | embeddings |
|---|---|---|
| can I paint a graph with two colours | tree_painting first, bipartite-check at rank 4 | tree_painting first, bipartite-check not in the top 5 (it returned depth-first-search and cycle-finding articles) |
| order a list of tasks so every task comes after the ones it depends on | misses topological-sort (returned geometry and string articles) | also misses it (returned scheduling articles) |

- BM25 wins when the question uses the same rare words as the article, for example the roads and cities question (mentors-08) or an algorithm name. For the short query 'can I paint a graph with two colours' it had bipartite-check at rank 4 while dense did not have it in the top 5. Embeddings win when a long question describes the idea in different words, like mentors-10 ('painted with two colours'), where dense put the bipartite article first and BM25 put it at rank 6. They can also drift to a topic that sounds similar: for mentors-08 the embeddings went to geometry articles, and for the short query above to depth-first-search and cycle-finding.
- I built a cache for the embeddings (so the model only runs once per set of chunks) and reciprocal rank fusion. I also compared MiniLM with BAAI/bge-small-en-v1.5 (using its query prefix) in Task 4, see the tables there. On its own bge was worse than MiniLM on my questions, so its higher leaderboard score did not carry over, but bge together with BM25 in the hybrid was the best setup on both question sets.

## Task 4: Benchmark and evaluation
My 10 questions are in my pull request (benchmark/concept_set/NileshRanjan404.jsonl). They cover graphs, math, data structures, dynamic programming and strings, with 3 easy, 4 medium and 3 hard, and the validator gave 0 errors.

**Mentor questions (10), 1118 chunks:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.38 | 0.62 | 0.65 | 0.78 | 0.63 |
| dense | 0.50 | 0.63 | 0.72 | 0.77 | 0.72 |

Dense puts the right article higher up (recall@1 and MRR), but at 10 results they are about equal. Per question, dense was as good or better on 8 of 10. BM25 won only mentors-08. BM25 and dense both missed the topological sort article for mentors-06; hybrid finds it after the chunker fix.

**My 10 questions:** (I ran this by copying my file into benchmark/concept_set/ locally, without committing it to main.)

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.35 | 0.45 | 0.60 | 0.75 | 0.64 |
| dense | 0.45 | 0.70 | 0.85 | 0.90 | 0.75 |

Dense is ahead again, same as on the mentors' questions. BM25 on my questions got worse after the chunker fix (recall@5 went from 0.70 to 0.60, see Task 1): it used to find my question 01 (bipartite) only because the practice-problems link list of that article matched my words, and once that chunk was removed BM25 no longer finds it. The dense numbers did not change. BM25 did not get all the right articles into the top 5 on 6 of my questions (01, 03, 04, 05, 09, 10; on four of those it found one of the two right articles), dense on 3 (04, 08, 10). Dense fixed 01, 03, 05 and 09, where my wording was far from the article (for example 'keep going up' for the longest increasing subsequence). BM25 did better on 08: the sieve question, where dense returned garner's algorithm first. Both missed 04 (minimum spanning tree, because I never wrote 'spanning tree') and 10 (pattern search).

**Chunking experiment** (BM25, 20 questions: the mentors' 10 plus mine, measured after the chunker fix, recall@5 / recall@10 / MRR): fixed-size 0.68 / 0.78 / 0.65, headings only 0.62 / 0.87 / 0.63, final 0.62 / 0.77 / 0.64. Before the fix, headings only was 0.68 / 0.87 / 0.64 and the final one 0.68 / 0.82 / 0.66. So heading-based chunking is no longer ahead of fixed-size at recall@5 (0.62 against 0.68). The drop of 0.05 is one question out of 20: my question 01, which BM25 only found through a link list. Fixed-size chunks still contain link lists, since I did not filter them. At this size I cannot say that heading chunks retrieve better.

**All retrievers (recall@1 / recall@5 / recall@10 / mrr):**

| retriever | mentors' 10 | my 10 |
|---|---|---|
| bm25 | 0.38 / 0.65 / 0.78 / 0.63 | 0.35 / 0.60 / 0.75 / 0.64 |
| dense MiniLM | 0.50 / 0.72 / 0.77 / 0.72 | 0.45 / 0.85 / 0.90 / 0.75 |
| hybrid MiniLM | 0.50 / 0.75 / 0.85 / 0.74 | 0.45 / 0.75 / 0.85 / 0.75 |
| dense bge-small | 0.40 / 0.72 / 0.82 / 0.63 | 0.30 / 0.75 / 0.95 / 0.58 |
| hybrid bge-small | 0.58 / 0.77 / 0.80 / 0.80 | 0.60 / 0.85 / 0.85 / 0.83 |

Where recall and MRR disagree: dense bge-small on my questions has the best recall@10 (0.95) but the worst MRR (0.58). It finds the right articles but puts them low in the list. Hybrid fixes a lot of that.

**Is the difference real?** I counted, over all 20 questions with MiniLM and after the chunker fix, the questions where one retriever got all the right articles into the top 5 and the other did not. Dense won 5 that BM25 did not (my 01, 03, 05, 09 and mentors-10) and BM25 won 1 that dense did not (my 08). That is 5 against 1, so dense looks better, but only 6 questions differ so I would not call it settled. Hybrid against BM25: hybrid won 4 (my 01, my 05, mentors-06, mentors-10) and BM25 won 2 (my 08, mentors-02). Dense against hybrid: dense won 3 (my 03, my 09, mentors-02) and hybrid won 1 (mentors-06). I did not include bge in this count.

**Failure categories (my 10 questions, after the chunker fix):** BM25 failed on 6 questions: 2 where it found nothing right (01, which it only used to find through a link list, and 05, because I wrote 'keep going up' and not 'subsequence') and 4 where it found only one of the two right articles (03, 04, 09, 10). Dense with MiniLM failed on 3: 1 where it found nothing right (04, I never wrote 'spanning tree') and 2 where it found only one of the two articles (08, 10). So the most common case is finding one of the two right articles, often with a similar but wrong topic ranked high, like garner's algorithm for the primes question and suffix automaton for the pattern question. Hybrid should help most for that, and a query rewrite step would help with the wording problems.

**Which retriever should the tutor use?** Hybrid with bge-small. It has the best recall@1 and MRR on both question sets (recall@1 0.58 and 0.60, MRR 0.80 and 0.83), and its recall@5 is the same or better than MiniLM dense (0.77 against 0.72 and 0.85 against 0.85). I am not fully sure because there are only 20 questions, and hybrid with MiniLM was better than dense with MiniLM at recall@5 on the mentors' questions (0.75 against 0.72) but worse on mine (0.75 against 0.85). I would use it for now and check again on the whole class benchmark.

**5 failures (BM25, my questions):**
1. Static range sums (my 03): the right answers are the sparse table and the Fenwick tree, but only the sparse table was found. The idea of prefix sums is not in the query words.
2. Cheapest roads connecting all cities (my 04): the query never says "spanning tree", so only Prim showed up.
3. Longest stretch that keeps going up (my 05): I avoided the word "subsequence", and BM25 returned unrelated articles.
4. Closest shared ancestor in a tree (my 09): "ancestor" matched LCA articles, but not all of the ones I marked as correct were in the top 5.
5. Pattern inside a long text (my 10): "pattern" and "text" matched suffix automaton and FFT articles ahead of prefix function.

The common thread is that BM25 fails when the question describes the problem without the name of the algorithm.

## Task 5: RAG with citations
- Note: the answers below (the BM25 and dense RAG runs, the not-in-my-notes test and the prompt experiment) were generated before I fixed the chunker (see Task 1), so they used the 1124-chunk corpus. After the fix the hybrid retriever finds the topological sort article for mentors-06, which BM25 and dense still miss, but I could not re-run the answers because my Groq daily limit was used up. So I cannot say yet whether the answer for mentors-06 would now be correct.
- Summary from compare_baseline.py (mentors' 10 questions plus 2 off-topic ones, BM25 retriever): 12 questions, 8 RAG answers with at least one citation, 0 citing a source that does not exist, 4 answers saying "not in my notes".
- Not in my notes: the CSS centering and Raft questions were correctly refused (2 of 2). The other two refusals were mentors-06 (task ordering) and mentors-10 (two colours), which should have been answered. BM25 never retrieved the right article for them, so the model had nothing to cite.
- RAG clearly better: the D'Esopo-Pape question above. The plain model invented the front/back rule, while RAG gave the right slow case (exponential on some graphs, from the Complexity section) with a citation. RAG was a bit loose in one place, calling processed vertices "fixed", where the notes say their distances might not be final.
- Plain LLM better or equal: mentors-09 (knapsack loop direction), mentors-01 (negative weights) and mentors-05 (range sum with updates). For 09 and 01 the plain answer was correct and fuller, with an example. For 05 the plain answer named both Fenwick and segment tree, while RAG only mentioned the Fenwick tree even though a segment tree article was among its sources.
- RAG failed: mentors-06 and mentors-10, where it refused because of retrieval. The model was fine, the search missed.
- Dense retrieval run (same compare_baseline.py with --retriever dense, on the mentors' 10 questions only, without the 2 off-topic ones): 9 of 10 answers cited a source, 0 cited a source that does not exist, and 1 said 'not in my notes'. On the same 10 questions BM25 had 8 cited and 2 refusals, so dense rescued mentors-10 (two colours): its top source was graph/bipartite-check.md, and the answer gave the right BFS colouring steps and cited it. The plain answer was also correct and a bit fuller, because it explained the link to odd cycles, which the RAG answer left out.
- mentors-06 (task ordering) is still refused with dense. The search returned scheduling articles (schedule_one_machine, schedule_two_machines) and not topological sort, so the model was right to say it could not find it. The plain answer to 06 was correct. So the problem for this question is the retrieval, for both BM25 and dense, not the model.
- Citation check by hand, only for mentors-10: the cited source [S3] is bipartite-check.md, which is the right article. The answer has a single citation at the very end instead of one per claim, and I did not read the article against the answer line by line.
- Not in my notes test with dense retrieval (5 questions the notes cannot answer: CSS centering, Raft, reversing a linked list, training a neural network, Paxos): the bot refused 5 of 5 and answered anyway 0 of 5.
- Prompt experiment (dense, 5 sources, mentors' 10 plus those 5): I removed the rule that says to reply 'I couldn't find this in my notes' when the sources do not contain the answer. Refusals on the 5 unanswerable questions went from 5 of 5 to 0 of 5, so it answered all of them anyway, and answers with a citation on the mentors' 10 went from 9 of 10 to 7 of 10. So that one rule is what makes the bot admit it does not know. I did not read the 5 answers it gave without the rule, so I cannot say how wrong they were, and I only guess that the drop in citations is because it answered some from memory.
- Not done: the experiments with 2 and with 10 sources, the hybrid retriever in the RAG comparison, and checking 10 cited sentences by hand (I only checked 1). My Groq free-tier limit of 100 requests per day for this model ran out before I could run them.

## Reflection
- Most surprising: the plain model was as good as RAG on most standard questions, and the one place where it invented something was a niche algorithm. I expected the difference to show up everywhere. Also, a question that sounds easy to me (topological sort) was missed by BM25 and by dense, and only hybrid found it, after I removed the link-list chunks.
- Still fuzzy: why dense retrieval sometimes drifts to a totally different subject, and how to choose min and max chunk sizes without just guessing.
- Questions for my mentor:
  1. Is hybrid search usually worth it when dense and BM25 already end up equal at 10 results?
  2. How would you check citation faithfulness (does the cited chunk really say that) without reading every answer by hand?
  3. Would a model that does a query-rewrite step first (for example turning "order tasks" into "topological sort") fix the misses we saw?
