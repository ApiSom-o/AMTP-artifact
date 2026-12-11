# Chen et al. [11]: original paper vs our implementation

`baselines/chen_et_al_sim.py` re-implements L. Chen, Y. Wu, H. Zhang, J. Weng and Z. Liu, "Verifiable Multi-User
Dynamic Searchable Symmetric Encryption With Forward and Backward Privacy Feasible for Cloud Storage" (VM-DSSE-FB),
IEEE TIFS, vol. 21, pp. 3797–3811, 2026.

The AMTP paper does not compare with this scheme: its server returns per-keyword identifier bitmaps that the user
intersects, rather than ciphertexts and an evaluated Boolean result. The implementation and its measurements are kept
in this repository as extra data.

**Summary.** The code follows Algorithms 1–5 of the paper (Setup, Share, Update, Search, Verify); comments cite the
algorithm lines (e.g. `[Alg.4 L20]`). Places where the paper is wrong or silent are tagged `[FIX]` or `[ASSUMPTION]` in
the file header (items 1–9). `python3 chen_et_al_sim.py selftest` passes, including a server that hides results,
skips old entries or forges the proof.

## 1. What follows the paper

| Part | In the paper | In the code |
|---|---|---|
| Bitmap + homomorphic addition (Secs. II-A, II-F) | `Enc(sk, m) = (sk + m) mod 2^γ`; deleting a document adds `−2^id mod n` (Fig. 1) | same (selftest `t_fig1`) |
| Alg. 1, Setup | `n = 2^γ`, empty CT / EDB | same |
| Alg. 2 Share / Alg. 3 Update | state chain `UT_c = H1(K_w, ST_c)`, `C_ST = H2(K_w, ST_c) ⊕ ST_{c−1}`, `e_c = Enc(H3(K'_w, c), bs)`, `vt = F1(w‖c−1) ⊕ F1(w‖c) ⊕ F1(id)`, a queue per user (CntDiffs) | line by line; an update creates an entry for every user of the AccessList → `O(N_u·m)` |
| Alg. 4, Search | the DU syncs its queue → token `(K_w, ST_c, c)` → the CS walks the chain, adds the ciphertexts, XORs the proof, replaces old entries by the sum → the DU decrypts and ANDs | same (selftests `t_aggregation`, `t_long_chain`) |
| Alg. 5, Verify | `proof' = F1(w‖−1) ⊕ F1(w‖c) ⊕ ⨁ F1(id)` compared with the CS's proof | same (selftests `t_reject_missing`, `t_reject_dropped`, `t_reject_forged`) |
| Forward privacy | a new update gets a `UT` that old tokens cannot compute | same (selftest `t_forward`) |
| Multi-user | each DU sees only the documents shared with it | same (selftest `t_multi_user`) |
| Queries | conjunctive (AND) only (Alg. 4, L42) | OR / nested expressions are rows with `status=N/A` |

## 2. Where the paper is wrong or silent

| Item | Problem in the paper | What the code does |
|---|---|---|
| `K_u` (Alg. 2, L2) | drawn anew at every Share, so data shared earlier can no longer be found | `[FIX]` drawn only at the user's first Share |
| CntDiffs (Alg. 2, L12) | stores only `Enc(w, c)`, but Alg. 4, L4 needs `ST_c` | `[FIX]` encrypts `(w, c, ST_c)` |
| Alg. 5 | returns accept after checking the first keyword | `[FIX]` checks every keyword before accepting, and rejects a response that does not carry `(Sum_e, proof)` for every keyword of q (selftest `t_reject_dropped_keyword`) |
| Bitmap length γ (Sec. II-A) | `γ = ⌈log₂ N_max⌉`, which cannot hold N files (one bit per file) | `[ASSUMPTION]` γ = N (+ room for inserted documents) |
| Key of F1 | not specified | `K'_u` (the DU can compute the proof, the CS cannot forge it) |
| Primitives | not specified | HMAC-SHA256/512 (PRF), SHA-256 (H1, H2), SHAKE-256 (H3, γ bits), AES-256-GCM, λ = 128 |
| Update | Fig. 1 shows additions and deletions, Alg. 3 only one | both ADD (`+2^id`) and DEL (`−2^id mod n`) |
| Sharing many documents | Share takes one document at a time | the initial index merges the bitmaps of one keyword into one entry; updates stay per document as in the paper (`--update-mode per-doc`) |
| Index size at large N | distinct keywords × γ bits per user | `--scope auto`: above 4 GB only the queried keywords are built, each with its complete bitmap, so search and verification times are unchanged; `cs_storage_bytes` still reports the full index (`index_scope` column) |

## 3. Notes

- The proof covers every matching document (`⨁ F1(id)`), so hidden results are detected. Modified files and old
  versions do not apply, because the scheme returns identifiers, not files.
- The bitmap is N bits long, so bitmap decryption, update encryption and the index size all grow with N.
- `du_decrypt` of this scheme is the decryption of the result bitmaps (part of Alg. 4), not file decryption, so it
  is part of its end-to-end time.

## 4. Differences from the original experiments

The original paper uses a CAN-intrusion dataset of 1,000 files (6,783 keywords) with Java + JPBC on an Intel
i7-10700. We use the arXiv dataset of the AMTP paper with Python and the `cryptography` library.
