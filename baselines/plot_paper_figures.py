"""
plot_paper_figures.py
============================================================================
The result figures of the paper (Figs. 3-7), built from the same data and with the same rules as plot_p32.py.
The paper compares AMTP with Du et al. [24] and SE-COLLAB [10]; TrueType (Type 42) fonts.

  .venv/bin/python baselines/plot_paper_figures.py
  .venv/bin/python baselines/plot_paper_figures.py --data baselines/results/paper32/data --out baselines/results/paper32/paper_figures

  Fig. 3     fig3_single_domain_search         Exp. 1  server search vs k_Q, one domain, N = 100,000   (e1_single_kq_search)
  Fig. 4(a)  fig4a_multi_domain_and_of_or      Exp. 1  server search, (A∨B)∧(C∨D), 4 domains           (e1_multi_AND_of_OR_search)
  Fig. 4(b)  fig4b_multi_domain_or_of_and      Exp. 1  server search, (A∧B)∨(C∧D), 4 domains           (e1_multi_OR_of_AND_search)
  Fig. 5(a)  fig5a_verify_one_domain           Exp. 2  DU verification vs returned files, one domain   (e2_single_verify_verify)
  Fig. 5(b)  fig5b_verify_four_domains         Exp. 2  DU verification vs returned files, 4 domains    (e2_multi_verify_verify)
  Fig. 5(c)  fig5c_tamper_detection            Exp. 2  attack types detected in every run              (e2_tamper_attack_types)
  Fig. 6     fig6_ablation_skew095             Exp. 3  update time per batch, skew 0.95, index level   (e4_batches_skew0.95)
  Fig. 7     fig7_multi_domain_e2e             Exp. 4  end-to-end query time vs number of domains D    (e5_query_e2e)

The points of each figure are the points of the plot_p32.py figure named in brackets, without the Chen et al.
series (that scheme is not compared in the paper). The data folders use the internal experiment numbers e1-e5:
e4 is Experiment 3 of the paper and e5 is Experiment 4.
They are written to <out>/figure_points.csv.
============================================================================
"""
import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import matplotlib  # noqa: E402

matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
import plot_p32 as P  # noqa: E402

FIGS = {  # plot_p32 id -> paper figure file name
    "e1_single_kq_search": "fig3_single_domain_search",
    "e1_multi_AND_of_OR_search": "fig4a_multi_domain_and_of_or",
    "e1_multi_OR_of_AND_search": "fig4b_multi_domain_or_of_and",
    "e2_single_verify_verify": "fig5a_verify_one_domain",
    "e2_multi_verify_verify": "fig5b_verify_four_domains",
    "e2_tamper_attack_types": "fig5c_tamper_detection",
    "e4_batches_skew0.95": "fig6_ablation_skew095",
    "e5_query_e2e": "fig7_multi_domain_e2e",
}
SHORT = {"e1_single_kq_search", "e2_single_verify_verify"}   # 5.4 x 3.3 in, as in the paper

P.ORDER = ("amtp", "secollab", "du")          # the schemes compared in the paper

_subplots = P.plt.subplots
_figure = P.figure
_attack_types = P.attack_types
_current = {"id": None}


def subplots(*args, **kw):
    if kw.get("figsize") == (5.4, 4.0) and _current["id"] in SHORT:
        kw["figsize"] = (5.4, 3.3)
    return _subplots(*args, **kw)


def figure(fig_id, series, *args, **kw):
    if fig_id not in FIGS:
        return
    _current["id"] = fig_id
    series = [s for s in series if not s["label"].startswith("Chen")]
    _figure(FIGS[fig_id], series, *args, **kw)


def attack_types(*args, **kw):
    _attack_types(*args, **kw)
    for ext in ("png", "pdf"):
        src = os.path.join(P.OUT, f"e2_tamper_attack_types.{ext}")
        if os.path.exists(src):
            os.replace(src, os.path.join(P.OUT, f"{FIGS['e2_tamper_attack_types']}.{ext}"))
    for p in P.POINTS:
        if p["figure"] == "e2_tamper_attack_types":
            p["figure"] = FIGS["e2_tamper_attack_types"]


P.plt.subplots = subplots
P.figure = figure
P.attack_types = attack_types


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.path.join(HERE, "results", "paper32", "data"))
    ap.add_argument("--out", default=os.path.join(HERE, "results", "paper32", "paper_figures"))
    a = ap.parse_args()
    P.DATA, P.OUT = os.path.abspath(a.data), os.path.abspath(a.out)
    os.makedirs(P.OUT, exist_ok=True)
    P.exp1()
    P.exp2()
    P.exp4()
    P.exp5(False)
    P.POINTS[:] = [p for p in P.POINTS if p["figure"] in FIGS.values()]   # some panels add points directly
    with open(os.path.join(P.OUT, "figure_points.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["figure", "series", "x", "y", "q1", "q3"])
        w.writeheader()
        w.writerows(P.POINTS)
    made = sorted({p["figure"] for p in P.POINTS})
    print(f"-> {os.path.relpath(P.OUT)}: {len(made)} figures, {len(P.POINTS)} points")
    if len(made) != len(FIGS):
        sys.exit(f"expected {len(FIGS)} figures, made {made}")


if __name__ == "__main__":
    main()
