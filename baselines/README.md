# Baselines

Python re-implementations of the schemes AMTP is compared with, each written from its original paper, plus the
shared dataset loader and the plotting scripts.

| File | What it is |
|---|---|
| `du_et_al_sim.py` | Du et al. [24], *Secure and Verifiable Keyword Search in Multiple Clouds*, IEEE Systems Journal 2022 ([notes](../docs/DU_NOTES.md)) |
| `se_collab_sim.py` | SE-COLLAB [10], *Fine-Grained and Efficiently Verifiable SE With Boolean Multi-Keyword Search for Collaborative IIoT Data Sharing*, IEEE Access 2025 ([notes](../docs/SE_COLLAB_NOTES.md)) |
| `chen_et_al_sim.py` | Chen et al. [11], *Verifiable Multi-User Dynamic SSE With Forward and Backward Privacy*, IEEE TIFS 2026 ([notes](../docs/CHEN_NOTES.md)); not compared in the paper, kept as extra data |
| `amtp_dataset.py` | shared loader of the arXiv dataset: documents, keywords, insertion pool, experiment files, ground truth, run manifests |
| `wire_sizes.py` | the size rule shared by every scheme (bytes sent between the parties) |
| `plot_paper_figures.py` | the figures of the paper (Figs. 3–7) |
| `plot_p32.py` | every figure of the experiments, from `results/paper32/data/` |
| `figure_catalog.py` | writes `results/paper32/FIGURES.md` (every figure with where AMTP wins and loses) |
| `plot_results.py`, `plot_paper.py` | plotting helpers used by the scripts above |

## Same inputs for every scheme

- **Dataset.** Every scheme reads the arXiv dataset through `amtp_dataset.py` (`python3 datasets/arxiv/unpack.py`
  once, or set `AMTP_DATA`). Four domains by primary category, 125,000 initial files and 12,500 insertion files
  per domain. The keywords W(d) are extracted once with AMTP's Phase 1 procedure (RAKE, at most 20 phrases per file)
  and every scheme uses them as they are.
- **Workload files.** `datasets/arxiv/data_v4/` fixes every query, keyword and tampered file, so all schemes run the
  same queries on the same files. Every result is checked against the plaintext ground truth during the run; a
  mismatch stops the run.
- **Machine.** In the paper every scheme of a step runs on the same AWS `r7i.4xlarge` machine
  (`scripts/aws_run_all.sh`, README Section 5).

## Measurement rules (all schemes)

- **Repetitions.** Every timing is measured `--reps` times (10 in the paper) after `--warmup` unrecorded runs (3),
  with garbage collection off. Each CSV has `<metric>_ms` (mean), `<metric>_ms_median` and `<metric>_ms_std`.
- **Server search time** = the server's posting retrieval and Boolean evaluation, without proof generation and
  without fetching ciphertexts (AMTP `server_search_pf`, SE-COLLAB and Du `search_no_fetch`; Du = its slowest cloud).
- **End to end** = query generation + server + DU verification, until the user holds the verified result set.
  Decrypting the returned files is reported apart (`du_decrypt_ms`) and is not included. Network time is never
  included.
- **Unsupported queries** are written as rows with `status=N/A` (Du: AND only; SE-COLLAB: AND / OR / NOT).
- **Run manifest.** Next to every CSV, `<csv>.manifest.json` records the command line, git commit (and whether the
  tree had uncommitted changes), time, dataset and machine (CPU, cores, RAM, OS, Python).
- **Scheme labels.** The `scheme` column of the result CSVs reads `Du[7]`, `SE-COLLAB[37]` and `Chen[40]`, labels
  written when the runs were made; in the paper these schemes are [24], [10] and [11].
- **Code comments.** Bugs of the original papers fixed in the code are tagged `[FIX]`, choices for details the
  papers leave out are tagged `[ASSUMPTION]`; each file header lists all of them.

## Quick checks (no dataset needed)

```bash
python3 du_et_al_sim.py demo          # correctness + detection of cheating clouds
python3 se_collab_sim.py demo         # Phases 1-8 + tamper / omission attacks
python3 se_collab_sim.py selftest     # 18 tests
python3 se_collab_sim.py paper        # the settings of Figs. 2-6 of [10], as a sanity check
python3 chen_et_al_sim.py selftest
```

## Requirements

Installed by the main README (Section 1). Du et al. and Chen et al. need `numpy` and `cryptography`; SE-COLLAB also
needs PyCryptodome and Charm-Crypto, which needs the GMP and PBC C libraries:

```bash
# macOS
brew install gmp pbc
# Ubuntu
sudo apt-get install -y libgmp-dev libssl-dev flex bison autoconf automake libtool autoconf-archive
git clone https://github.com/blynn/pbc.git && cd pbc && ./setup && ./configure && make && sudo make install && sudo ldconfig
```

On macOS, if Charm cannot find GMP / PBC: `export CFLAGS="-I$(brew --prefix)/include" LDFLAGS="-L$(brew --prefix)/lib"`
and reinstall it.
