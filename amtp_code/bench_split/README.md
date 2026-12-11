# bench_split: server search time apart from proof generation

This package measures the Cloud Server's search alone, without building a proof, next to the normal measurements of
`bench.experiments`. It does not change any file of `amtp/`, `bench/`, `baselines/` or `scripts/`; it only calls them.

The timer inside `amtp/server.py` (`build_response`) cannot be used for this, because its lookup phase also prepares
the proof (the AND-pruning plan, IMT paths and the posting lists to send).

| File | What it does |
|---|---|
| `search_only.py` | the server's search alone, without a proof, in three variants (below) |
| `run.py` | runs the suites of `bench.experiments` (`search1`, `xsearch`, `xdomains`, ...) with `run_query` wrapped so that the search alone is timed as well; arguments, data and queries are unchanged |
| `plot_search.py` | line charts of the server search time against the baselines |
| `run_cloud.sh` | one machine: tests, then `search1`, `xsearch`, `xdomains` and the charts |
| `test_search_split.py` | every variant must return exactly the files of the real response (AND, OR, nested queries, absent keywords) |

## Search variants

| Variant | Columns | Steps |
|---|---|---|
| plain | `server_search`, `server_search_fetch` | lookup (Cuckoo filter + B+ Search Tree) → file sets from the complete posting lists → AND / OR → fetch the ciphertexts |
| partition first (**used in the paper**) | `server_search_pf`, `server_search_pf_fetch` | lookup → the partitions where a match can lie (`boolean.focus`, from the partition sets in the Search Tree leaves) → file sets inside those partitions only → AND / OR → fetch |
| fast | `server_search_fast`, `server_search_fast_fetch` | a lookup index built once per snapshot (`SearchIndex`), then the partitions first without copying sets |

- The columns without `_fetch` exclude ciphertext retrieval. The paper reports `server_search_pf`.
- The proof is unchanged: the Cuckoo filter, Search Tree and IMT still build it in `amtp/server.py`.
- **Correctness check:** for every measured query every variant must return the same files as the real response,
  otherwise the run stops.

## Baselines under the same definition

| Scheme | Column | Note |
|---|---|---|
| AMTP | `server_search_pf` | see above |
| SE-COLLAB | `search_no_fetch` | posting retrieval + Boolean evaluation |
| Du et al. | `search_no_fetch` | Bloom-filter tree search, slowest cloud |

## Running

```bash
cd amtp_code
../.venv/bin/python -m pytest -q bench_split                                   # tests
SMOKE=1 RUN_NAME=smoke_split bash bench_split/run_cloud.sh                      # every step once, small sizes
```

For the paper's runs use `scripts/aws_run_all.sh` with `scripts/paper32_env.sh` (README, Section 5), which selects
this package through `AMTP_MOD=bench_split.run`.
