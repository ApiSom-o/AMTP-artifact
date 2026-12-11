# AMTP: guide to the results and the code

A guide to the results of the paper **"AMTP: Adaptive Multi-Domain Merkle Tree Partitioning for Dynamic Verifiable
Search over Encrypted Cloud Data"** and to the code that produced them.
- **Code and runs:** every experiment ran on AWS `r7i.4xlarge` at commit `74379b7` (Experiments 1, 2 and 4) or
  `c79b2a0` (Experiment 3). The ABS cost numbers ran at `8ed08b7`. The Sepolia runs are in
  [`chain/runs/`](../chain/runs/): the benchmark at `00888ca` and gas vs D at `ff7dcd5`.
- **Experiment numbers in file names:** runs, suites and figure files use the internal numbers e1-e5.
  `e1` = Experiment 1, `e2` = Experiment 2, `e4` = Experiment 3 (update ablation) and `e5` = Experiment 4
  (multi-domain). `e3` (update cost vs batch size b and vs N) is extra data and is not in the paper.

| Look here | For |
|---|---|
| [`baselines/results/paper32/paper_figures/`](../baselines/results/paper32/paper_figures/) | the result figures of the paper, Figs. 3-7 (`baselines/plot_paper_figures.py`) |
| [`baselines/results/paper32/FIGURES.md`](../baselines/results/paper32/FIGURES.md) | every figure with its picture, data and where AMTP wins or loses (computed, not typed) |
| [`baselines/results/paper32/figures/figure_points.csv`](../baselines/results/paper32/figures/figure_points.csv) | every plotted number (with Q1 / Q3) |
| [`baselines/results/paper32/data/`](../baselines/results/paper32/data/) | the result CSVs of every run, each with a `.manifest.json` (command, commit, machine, settings) |
| [`README.md`](../README.md) | install, test, demo, rebuild the figures, re-run the experiments |

## 1. Figures of the paper

The paper compares AMTP with Du et al. [24] and SE-COLLAB [10].

| Experiment | Figure in the paper | File in `paper_figures/` | Other figures with numbers quoted in the text |
|---|---|---|---|
| 1. Boolean search scalability | Fig. 3 single-domain conjunctive search vs kQ; Fig. 4 (a) (A∨B)∧(C∨D), (b) (A∧B)∨(C∧D) over 4 domains | `fig3_*`, `fig4a_*`, `fig4b_*` | `e1_single_n_search` (search vs N), `e1_single_*_e2e`, `e1_single_*_query_gen`, `e1_multi_AND_search`, `e1_multi_OR_search` |
| 2. Selective proof, verification, tamper detection | Fig. 5 (a) verification, one domain; (b) verification, 4 domains; (c) attack types detected | `fig5a_*`, `fig5b_*`, `fig5c_*` | `e2_layouts_*` (clustered / dispersed), `e2_*_proof_kb`, `e2_tamper_hide_verify` |
| 3. Adaptive partitioning under skewed growth | Fig. 6 update time of every batch, skew 0.95 | `fig6_*` | `e4_*` (other skew levels, largest partition, query side, splits and merges) |
| 4. Multi-domain scalability and isolation | Fig. 7 end-to-end time vs D | `fig7_*` | `e5_query_*` (search, verification vs D), `e5_isolation_*`, `e5_root_*`, `e5_sepolia_*` |

## 2. Results in one page

Every number is in `figure_points.csv`. Times are per query unless stated otherwise.

**Experiment 1 (N = 10⁵ per domain).**

Single-domain conjunctive server search:
- AMTP is 4.4–23× faster than SE-COLLAB and at least 11× faster than Du et al.
- From N = 10⁴ to 1.25 × 10⁵, AMTP's search time rises by 18% (0.0197 to 0.0234 ms), Du's by 27% and
  SE-COLLAB's by 4.3×.

End to end, AMTP takes 0.41–1.75 ms, 5.3–22× less than SE-COLLAB (whose query generation alone is 3.3–3.4 ms).
**Du et al. is 22–31% faster end to end for kQ ≥ 2 and at every N**, but it does not detect injected files.
Query generation: AMTP 0.035–0.27 ms, Du 0.018–0.19 ms, SE-COLLAB 3.3–3.4 ms.

Over 4 domains (SE-COLLAB is the only baseline with Boolean expressions), AMTP is faster at every kQ:
- 2.4–4.9× for AND;
- 2.8–5.1× for (A∧B)∨(C∧D);
- 1.8–7.8× for (A∨B)∧(C∨D).
- **A pure OR is faster only with 2 keywords** (SE-COLLAB 1.7 vs AMTP 4.5 ms at kQ = 16).

**Experiment 2 (N = 10⁵).**

Proof cost follows the partitions of the returned files. At rQ = 1,000, clustered (39 partitions) vs dispersed (880):
- proof generation 0.71 vs 5.7 ms;
- verification 16.7 vs 32.5 ms;
- proof size 55 vs 320 KB.

Against SE-COLLAB:
- AMTP's proof is smaller from rQ = 100 in every layout (at most 1.0 MB vs 2.8 MB at rQ = 5,000).
- AMTP generates proofs faster for the clustered layout; **slower for the dispersed layout from rQ = 100**.
- **AMTP's verification is slower from rQ = 100.**

| Scheme | Verification, one domain, real keywords, rQ = 10–10,000 (ms) |
|---|---|
| AMTP | 0.52–69.8 |
| SE-COLLAB | 1.04–28.7 |
| Du et al. | 0.75–179 |

Over 4 domains: AMTP is faster than SE-COLLAB at rQ = 10 and slower beyond (258 vs 109 ms at rQ = 10,000); its
proof is smaller from rQ = 100 (2.2 vs 5.3 MB at rQ = 10,000).

Tamper detection (t = 5–1,000 tampered files):
- AMTP detects all 4 attack types in every run and accepts every honest response.
- Du et al. misses injected files.
- SE-COLLAB misses hidden and injected files.

**Experiment 3 (25,000 documents + 250 batches of 100, then 65% of the hot group deleted; index level).**

Largest partition:
- AMTP keeps every partition at ≤ 64 entries.
- Static-MT's largest partition reaches 2,492–8,206 entries.
- Global-MT(v) is one tree of 33,000–48,000 entries.

Insertion batches cost 443–694 ms, 3.6–6.9× less than Static-MT and 9.9–15.8× less than Global-MT(v).
Deletions: Static-MT is about as fast at skew 0 (1.26 vs 1.32 s per batch); AMTP is up to 2.2× faster as the
skew grows. Splits and merges take 7–9 ms per batch, 1–2% of the update time.

**The query side is where AMTP pays:** verification is 10–16% slower than Static-MT's and about 1.8× Global-MT(v)'s;
proofs are 5–6% and 23–26% larger. Through the full protocol, the same insertion batches take 3.7–4.2 s, of which
about half is request signatures (ABS).

**Experiment 4 (queried domain fixed at 5,000 documents, D = 1–32).**

AMTP: end to end 1.35–1.40 ms, server search 0.037–0.039 ms, verification 0.81–0.84 ms; SE-COLLAB: 9.37–9.40,
0.065–0.067 and 0.99–1.00 ms. All flat in D.

Update isolation: an update never changed another domain's root. The protocol time stays at 96–103 ms, while the
full update grows from 238 to 295 ms because the contract updates the Global Root (anchoring 142 to 192 ms on the
local EVM).

Sepolia: a root update costs 86.7k gas at D = 1, about +16k per doubling of D (166.5k at D = 32), and a median of
12.0 s to be mined (9.3–23.5 s).

## 3. Security tests (functional, not timed)

These run in `amtp_code/tests/` on a small synthetic world. At `8ed08b7`: 111 passed, 1 skipped in about 25 s.

From the repository root:

```bash
(cd amtp_code && ../.venv/bin/python -m pytest -q tests/test_adversary.py tests/test_and_prune.py \
    tests/test_update_protocol.py tests/test_abort_update.py tests/test_chain_anchor.py tests/test_imt_indexed.py)
```

| Attack by the server | Rejected by | Test |
|---|---|---|
| modify a returned file | `b_ct` | `test_adversary.py` (`tamper_ct`) |
| hide a matching file / add a non-matching one | `b_comp` | `drop_result`, `extra_result` |
| remove an entry from a posting list | `b_papc` | `hide_posting` |
| claim that a keyword does not exist | `b_idx` | `false_absent`; `test_imt_indexed.py` |
| forge a partition's content | `b_part` | `forge_partition` |
| answer from an old epoch (rollback) | `b_anchor` | `stale` |
| replay an earlier response | `b_ctx` | `replay` |
| withhold or relabel a component of a pruned key, drop a neighbour, change a component, wrong tree size, no key sent in full | `b_papc` (focus evidence) | `test_and_prune.py` |
| tamper with an update proposal | DO validation | `test_update_protocol.py`, `test_abort_update.py` |
| replay an update request (nonce) | DO validation | `test_update_protocol.py` |
| skip an epoch, wrong predecessor, another domain's signer, signature on another root, malleable signature | RootAnchor contract | `test_chain_anchor.py` |

Every conjunct of Accept_Q has an attack that fails exactly there.

## 4. Paper ↔ code

| Paper | Code (`amtp_code/amtp/`) |
|---|---|
| Phase 1: setup, document encryption, CP-ABE, ABS, keyword extraction and protection | `owner.py`, `nlp.py`, `core/crypto.py`, `core/hashing.py`, `core/cpabe.py`, `core/abs.py` |
| Phase 2: partitions, Search Tree, postings, PAPC, IMT, update protocol | `engine.py`, `index.py`, `bptree.py`, `cuckoo.py`, `update.py`, `server.py` |
| DO validation and Root Anchor | `validator.py`, `chain_anchor.py` (client of [`chain/RootAnchor.sol`](../chain/RootAnchor.sol)); `anchor.py` (in-process anchor for unit tests) |
| Phase 3: split / merge, posting repair | `engine.py`, `variants.py` (AMTP, Static-MT, Global-MT policies) |
| Phase 4: search, focus set, ASPA | `server.py`, `core/boolean.py`, `core/merkle.py`, `dht.py` |
| Phase 5: verification and decryption | `user.py` |
| Malicious server (tests, demo) | `adversary.py` |

Other code:
- **Benchmarks:** `amtp_code/bench/` (`experiments.py`, `ablation.py`, `abs_bench.py`) and `amtp_code/bench_split/`
  (search-only timers).
- **Baselines:** `baselines/du_et_al_sim.py` and `baselines/se_collab_sim.py`, with notes in
  [`docs/DU_NOTES.md`](DU_NOTES.md) and [`docs/SE_COLLAB_NOTES.md`](SE_COLLAB_NOTES.md). The size rule shared by
  every scheme is in `baselines/wire_sizes.py`, and the dataset loader in `baselines/amtp_dataset.py`.
  `baselines/chen_et_al_sim.py` re-implements Chen et al. [11], which the paper does not compare with; its data stays
  in the run folders.
- **Figures:** `baselines/plot_paper_figures.py` draws the paper's figures, `baselines/plot_p32.py` every figure, and
  `baselines/figure_catalog.py` writes `FIGURES.md`.

How the comparison is kept fair:
- **Same inputs and machine.** Every scheme uses the same documents, keywords, queries, N and machine, in the same
  step.
- **Search time.** Server search time excludes proof generation and file retrieval for every scheme. Du et al. is
  measured on its slowest cloud, with a warm cache.
- **End to end.** End to end is query generation + server + DU verification. It excludes:
  - record decryption, for every scheme;
  - AMTP's root read, which is reported apart.
