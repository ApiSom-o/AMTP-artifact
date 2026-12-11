# SE-COLLAB [10]: original paper vs our implementation

`baselines/se_collab_sim.py` re-implements S. Fugkeaw and J. Deevijit, "SE-COLLAB: Achieving Fine-Grained and
Efficiently Verifiable Searchable Encryption With Boolean Multi-Keyword Search for Collaborative IIoT Data Sharing",
IEEE Access, vol. 13, pp. 126012–126029, 2025.

**Summary.** The code follows all eight phases of the paper and Algorithms 1–2, with the same libraries as the paper
(Charm `abenc_bsw07` and PyCryptodome). The counts of the main operations match Table 4 of the paper. Every
difference has a reason and is tagged `[FIX]` or `[ASSUMPTION]` in the file header (items 1–11).
`python3 se_collab_sim.py selftest` passes 18 of 18 tests.

## 1. What follows the paper

| Phase | In the paper | In the code |
|---|---|---|
| 1 Setup | `PK = {g, h = g^β, f, e(g,g)^α}`, `MK = (β, g^α)` | BSW07 of Charm (the paper prints `f = g^β`; the correct value is `g^{1/β}`) |
| 2 KeyGen | `D = g^{(α+r)/β}`, `D_j = g^r·H(j)^{r_j}`, `D'_j = g^{r_j}`; DO and Cloud Proxy key pairs; `PRE_{A→B} = PK_B^{x_A}` | same |
| 3 Encrypt + index | `C_i = AES(SymK, D_i)`, `CT_key = CP-ABE(SymK, P)`, `I(w) = PRF(SymK, w)` → `Enc(id)`, BPL, Merkle root of the index | same (CP-ABE wraps SymK as a hybrid, since BSW07 encrypts only elements of GT) |
| 4 Trapdoor | `3T_E + T_P`, independent of the number of keywords, + signature + ZKP | 3 exponentiations + 1 pairing (DU side only); constant in kQ, as in Fig. 3 of the paper |
| 4 Proxy admission | checks the signature and the ZKP, no pairing | same |
| 4 Algorithm 1 (PRE) | `C3' = g^ReKey × C3` | as written |
| 5 Algorithm 2 | fetch BPL → ConvertToBitwise → evaluate AND / OR / NOT → fetch ciphertexts → log | line by line (comments cite the line numbers) |
| 6 Verify | one Merkle path per file against the root on the chain, names the modified file, incremental update | same (selftests `t_tamper_detected`, `t_incremental_merkle`); `--proof-mode paths` (default) is the paper's method, `multi` (multiproof) is an optional optimization not in the paper |
| 7 Decrypt | CP-ABE → SymK → AES | same |
| 8 Revocation | `RT_k = H(DU ‖ T ‖ Domain)`, Bloom filter then smart contract, lazy re-encryption, update of the affected attribute keys | same (selftest `t_revocation`) |

## 2. Where the paper is inconsistent or silent

| Item | Problem in the paper | What the code does |
|---|---|---|
| `C3 = PK_DU^r = g^{αr}` (Phase 4) | the DU does not hold `g^α` (a master key of the attribute authority) | `C3 = PK_DU^r` with the DU's own `PK_DU = g^{s_u}` |
| C2 and ExtractKeyword | how the proxy reads W_q from C2 is not given | C2 encrypts the query (leaves = PRF tokens) under `KDF(PK_Cloud^r)`; still 3 exponentiations |
| ZKP (Phase 4) | the equations do not balance (δ' lacks W_q and B_q; V2' ≠ V2) | Chaum-Pedersen DLEQ NIZK (Fiat-Shamir); the signature σ is Schnorr in G1 |
| ZKP over (T'q, R) (Phase 6) | no details | a Schnorr signature of the proxy over the result set (2 exponentiations, no pairing) |
| Lazy re-encryption (Phase 8) | a new SymK, yet C_i is not re-encrypted (contradictory) | rotates the key that wraps SymK (one new CT_key) and bumps the attribute version |
| Attribute key update (Phase 8) | only the affected attribute components are regenerated | a new key set for the users holding that attribute (does not affect the experiments) |
| Multi-authority | a DU combines keys of several authorities into one trapdoor | BSW07 binds a ciphertext to one authority, so one DO is bound to one authority; a DU may hold keys of several |
| Blockchain | Ganache + Solidity + Web3.py | a hash-chained ledger simulated in Python |
| Pairing group | not specified | Charm SS512 |
| Large N | not evaluated beyond 10,000 files | keywords with df < N/64 are stored as postings and converted to BPL at query time (ConvertToBitwise) |
| Verification cost (Table 4) | `E + P_e + f_ct·H`, without saying what "ZKP over (T'q, R)" does | Merkle paths + a Schnorr proof (2E); no pairing without a purpose, so our verification time is a lower bound of Table 4 |
| Multi-word keywords | keywords are single words | consecutive words in a query without an operator between them form one keyword (RAKE phrases) |

## 3. Notes for the comparison with AMTP

- **Omitted results are not detected.** Section V-B of [10] states that the DU detects that "no valid result is
  omitted", but the Phase 6 mechanism checks only the Merkle paths of the returned ciphertexts and does not use the
  index root, so a server that leaves results out is not caught. The code follows the mechanism, so it shows this
  (selftest `t_omission_not_detected`). This is why SE-COLLAB misses the "hidden files" attack of Experiment 2.
- **Search time.** The server search time of SE-COLLAB in the AMTP paper is its posting retrieval + Boolean
  evaluation (`search_no_fetch`), without proxy admission, PRE transform, proof generation or ciphertext retrieval,
  the same exclusion as for AMTP.
- **Multi-domain queries.** Each domain is one data owner. As in Phase 4 and Table 4 of [10], one trapdoor,
  signature, NIZK, proxy check and PRE transform serve the whole query; the index search, Merkle proof and Merkle
  check repeat per owner.

## 4. Differences from the original experiments

- The original paper evaluates 10–40 files (Fig. 2) and 25–200 keywords per query (Figs. 3–4) with Python 3.8 on an
  Intel Xeon E-2336. `python3 se_collab_sim.py paper` reproduces the settings of Figs. 2–6 as a sanity check.
- We use the arXiv dataset and the experiments of the AMTP paper, on the same AWS machine type as every other scheme.
