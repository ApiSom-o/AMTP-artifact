# Du et al. [24]: original paper vs our implementation

`baselines/du_et_al_sim.py` re-implements J. Du, J. Zhou, Y. Lin, W. Zhang and J. Wei, "Secure and Verifiable Keyword
Search in Multiple Clouds", IEEE Systems Journal, vol. 16, no. 2, pp. 2660–2671, 2022.

**Summary.** The code follows all three modules of the paper (file distribution, secure search, integrity
verification) and Algorithms 1–4. Places where the paper is wrong or silent are tagged `[FIX]` or `[ASSUMPTION]` in the
file header (items 1–9). `python3 du_et_al_sim.py demo` detects a cheating cloud in every case the paper says it can.

## 1. What follows the paper

| Module / algorithm | In the paper | In the code |
|---|---|---|
| File segmentation (IV-A-2) | t equal slices, the last one padded | same; the real `.txt` content of each file |
| Iterative encryption (Eqs. 1–2) | (m − 1) rounds driven by the secret vector V | same (`gen_secret_vector`) |
| Length of V (Eq. 4) | `m = ⌈1 + t + (T − 1)·log_t t!⌉`, T = 10 | same (`secret_vector_length`) |
| Redundant slices (IV-A-4) | Reed-Solomon (n, t): any t slices recover the file | same (systematic Cauchy RS over GF(256)); the demo recovers every file |
| Bloom filter (IV-B-2) | r master keys, `c·|W_i|·r` random insertions (c = 0.1, r = 7) | same |
| Alg. 1, BF tree | top-down halving, `|BF_l| − |BF_r| ≤ 1`, a node is the OR of its children | same |
| Remapping (IV-B-4) | per node and cloud a random `u.e`, `u.E = Enc(k_f, u.BF_org)` | same |
| Trapdoor (IV-B-6) | Q = positions `h(w, v_i) mod d` of every keyword of W_q | same |
| Alg. 2, SecureSearch | depth-first search, prune non-matching branches | same (with the `T.pr` fix below) |
| Filtering (IV-B-7) | the DU decrypts `u.E` and drops results with `BF_org[x] = 0` | same |
| Alg. 3, file ID encoding | `ID' = (HMAC(k_f‖j, fid) ‖ fid) ⊕ HMAC(k_f‖j, C_ij ‖ BF_i)` | same |
| Alg. 4 + cross-cloud check | decode IDs; missing or empty results are found by comparing clouds (at least one honest cloud) | same; the demo detects empty, dropped, tampered, forged and irrelevant results |

## 2. Where the paper is wrong or silent

| Item | Problem in the paper | What the code does |
|---|---|---|
| Eq. (1) | the hash / k_f condition is swapped with respect to the example of Fig. 2(a) | `[FIX]` follows Fig. 2(a): `V[k] ≠ V[k+1]` → key `H(A[V[k+1]])`, equal → `k_f` |
| Alg. 2, lines 3–4 | `T.pl` is visited twice | `[FIX]` `T.pl` and `T.pr` |
| Alg. 4, lines 10, 15 | flags a cloud as malicious when `HM' = HM`, and returns `V` | `[FIX]` `≠`, and returns `L` |
| Length of R | the HMAC is 32 bytes, but `ID = HMAC ‖ fid` is longer, so they cannot be XORed directly | `[ASSUMPTION]` R is extended to `R ‖ H(R)` and truncated |
| Cipher | not specified | AES-CTR (ciphertext length = plaintext length, needed by Reed-Solomon) |
| Remapping PRF | `h(u.e, x)` not specified | AES under `u.e` |
| Bloom-filter length | the formula of IV-B-5 multiplies by c = 0.1, which would shorten the filter | `[ASSUMPTION]` `r·(1 + c)·n' / −ln(1 − p^{1/r})` (random insertions counted as extra keywords), p = 10⁻⁶ |
| BF tree | a basic tree (Fig. 3a, every node as long as the root) and an optimized tree (Fig. 3b, each node sized by its own elements) | the optimized tree: trapdoors and `BF_org` live in the root's space of size d and every node is remapped into its own length `d_u`; a leaf's `BF_org` is stored as the list of its set positions `[ASSUMPTION]`, since a d-bit array per leaf does not fit in memory |
| Irrelevant results | to be found by "matching during filtering", but an honest cloud can also return one through a remapping collision | such results are filtered out instead of blaming the cloud |
| Domains | Du et al. is multi-cloud and has no domains | the N files of all domains form one collection whose slices go to n_c clouds (default 5, t = 3) |

## 3. Notes for the comparison with AMTP

- **Queries.** The experiments of the original paper search one keyword, but its trapdoor is defined over a keyword
  set W_q, so conjunctive (AND) queries work directly: a node must have every position of Q set. OR and nested
  expressions are not supported and are written as rows with `status=N/A`.
- **Search time** is the slowest cloud, since the clouds search in parallel. Network time is not included.
- **Completeness relies on at least one honest cloud.** Missing results are found only by comparing the clouds'
  answers. If every cloud drops the same file, the DU cannot tell (demo case `ALL collude drop`).
- **Injected files.** A non-matching file added by a cloud is removed by the DU's Bloom-filter filtering step without
  flagging the cloud (an honest cloud can also produce such an entry through a remapping collision). The final result
  stays correct, but the attack is not detected, which is why Du et al. misses the "injected files" attack of
  Experiment 2.
- **End to end** = query generation + server + verification, as for every scheme. Recovering the returned files
  (Reed-Solomon decoding and iterative decryption) is reported apart in `du_decrypt_ms`.

## 4. Differences from the original experiments

- The original paper uses an RFC dataset of 8,502 files on an Intel i7-9750H and a Xeon Silver 4110, with clouds
  simulated by network ports.
- We use the arXiv dataset of the AMTP paper (title + abstract, RAKE keywords, at most 20 phrases per file) and
  simulate the clouds in one process, on the same AWS machine type as every other scheme.
