# Figures of the paper

Built by `baselines/plot_paper_figures.py` from `../data/` (png + pdf, TrueType fonts); every plotted number is in
`figure_points.csv`. The points are those of the `plot_p32.py` figure named in the last column, without the
Chen et al. series (not compared in the paper).

| Paper | File | Same points as |
|---|---|---|
| Fig. 3, Exp. 1: single-domain conjunctive server search vs kQ | `fig3_single_domain_search` | `e1_single_kq_search` |
| Fig. 4(a), Exp. 1: (A∨B)∧(C∨D) over 4 domains | `fig4a_multi_domain_and_of_or` | `e1_multi_AND_of_OR_search` |
| Fig. 4(b), Exp. 1: (A∧B)∨(C∧D) over 4 domains | `fig4b_multi_domain_or_of_and` | `e1_multi_OR_of_AND_search` |
| Fig. 5(a), Exp. 2: DU verification vs returned files, one domain | `fig5a_verify_one_domain` | `e2_single_verify_verify` |
| Fig. 5(b), Exp. 2: DU verification vs returned files, 4 domains | `fig5b_verify_four_domains` | `e2_multi_verify_verify` |
| Fig. 5(c), Exp. 2: attack types detected in every run | `fig5c_tamper_detection` | `e2_tamper_attack_types` |
| Fig. 6, Exp. 3: update time per batch, skew 0.95 | `fig6_ablation_skew095` | `e4_batches_skew0.95` |
| Fig. 7, Exp. 4: end-to-end time vs number of domains D | `fig7_multi_domain_e2e` | `e5_query_e2e` |
