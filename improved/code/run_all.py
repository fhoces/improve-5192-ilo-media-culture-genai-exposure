"""Figure 3 of "Generative AI and the media and culture industry" (ILO Research Brief, 2025) from the authors' posted task scores.

Usage: python3 code/run_all.py <inputs folder> <test folder> <out folder> [--score-col score_2023] [--ddof 1] [--recode CODE=NEW] [--drop-task CODE]

Reads the posted task-score file (one row per task), computes each occupation's mean task score and the SD of its task
scores, compares them with the authors' posted occupation columns (an intermediate check over all occupations), then with
our reading of Figure 3 (test/figure3_reading.tsv) under the frozen match rule, and applies the two class rules of ILO
Working Paper 96 as a side check. Writes out/results.tsv, out/all_occupations.tsv and out/checks.txt.
The --score-col, --ddof, --recode and --drop-task switches exist so that planted errors can be run; the defaults are the frozen choices.
"""
import argparse
import csv
import itertools
import os
import sys

import numpy as np
import pandas as pd

XLSX = "Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx"
REL_BAND = 0.04       # 4 percent band (values read off a figure: band alone)
READ_RES = 0.006      # reading resolution: two-decimal rounding of plotted values (0.005) plus one pixel
TOL_POSTED = 1e-9     # our occupation values against the authors' posted ones


def stop(msg):
    print("STOP: " + msg, file=sys.stderr)
    sys.exit(2)


def tol(read):
    return max(REL_BAND * abs(read), READ_RES)


def coord_ok(ours, read):
    return abs(ours - read) <= tol(read)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("test")
    ap.add_argument("out")
    ap.add_argument("--score-col", default="score_2023")
    ap.add_argument("--ddof", type=int, default=1, help="1 = sample SD (frozen), 0 = population SD (named variant)")
    ap.add_argument("--recode", action="append", default=[], help="CODE=NEW: use another ISCO code for one label (planted error)")
    ap.add_argument("--drop-task", action="append", default=[], help="CODE: drop the last task row of this occupation (planted error)")
    a = ap.parse_args()

    path = os.path.join(a.inputs, XLSX)
    if not os.path.exists(path):
        stop(f"missing input {XLSX}; get it from github.com/pgmyrek/2025_GenAI_scores_ISCO08 (see README)")
    reading_path = os.path.join(a.test, "figure3_reading.tsv")
    if not os.path.exists(reading_path):
        stop("missing test/figure3_reading.tsv")
    os.makedirs(a.out, exist_ok=True)

    df = pd.read_excel(path, sheet_name=0, dtype={"ISCO_08": str})
    for c in ["ISCO_08", "Title", a.score_col, "mean_score_2023", "SD_2023", "potential23"]:
        if c not in df.columns:
            stop(f"column {c} not in the file")
    df["ISCO_08"] = df["ISCO_08"].str.strip().str.zfill(4)
    for code in a.drop_task:
        idx = df.index[df["ISCO_08"] == code.zfill(4)]
        if len(idx) == 0:
            stop(f"--drop-task: ISCO code {code} not in the file")
        df = df.drop(index=idx[-1])
    n_rows = len(df)
    n_blank = int(df[a.score_col].isna().sum())
    d = df[df[a.score_col].notna()].copy()
    d[a.score_col] = d[a.score_col].astype(float)

    g = d.groupby("ISCO_08")
    occ = pd.DataFrame({
        "title": g["Title"].first(),
        "n_tasks": g[a.score_col].size(),
        "mean": g[a.score_col].mean(),
        "sd": g[a.score_col].std(ddof=a.ddof),
        "sd_pop": g[a.score_col].std(ddof=0),
        "sd_sample": g[a.score_col].std(ddof=1),
        "posted_mean": g["mean_score_2023"].first(),
        "posted_sd": g["SD_2023"].first(),
        "posted_class": g["potential23"].first(),
        "posted_mean_unique": g["mean_score_2023"].nunique(),
    })
    occ["aug"] = (occ["mean"] < 0.4) & (occ["mean"] + occ["sd"] > 0.5)
    occ["auto"] = (occ["mean"] > 0.6) & (occ["mean"] - occ["sd"] > 0.5)
    occ["class_wp96"] = np.where(occ["aug"], "Augmentation Potential", np.where(occ["auto"], "Automation Potential", "other"))
    occ.round(6).to_csv(os.path.join(a.out, "all_occupations.tsv"), sep="\t")

    checks = []

    def check(name, ok, detail):
        checks.append((name, "passed" if ok else "FAILED", detail))

    counts_path = os.path.join(a.test, "input_counts.tsv")
    if not os.path.exists(counts_path):
        stop("missing test/input_counts.tsv")
    want = pd.read_csv(counts_path, sep="\t").set_index("item")["count"]
    n_occ_all = df["ISCO_08"].nunique()
    check("input rows: task rows and occupations equal the counts in the authors' data dictionary (added at the second check)",
          n_rows == int(want["task_rows"]) and n_occ_all == int(want["occupations"]),
          f"{n_rows} task rows (stated {int(want['task_rows'])}), {n_occ_all} occupations (stated {int(want['occupations'])}); "
          f"{n_blank} tasks with blank {a.score_col} dropped")
    check("posted occupation mean is constant within occupation", bool((occ["posted_mean_unique"] == 1).all()),
          f"{int((occ['posted_mean_unique'] != 1).sum())} occupations with more than one value")
    two_dec = bool(((occ["posted_mean"] * 100 - (occ["posted_mean"] * 100).round()).abs().max() < 1e-6) and
                   ((occ["posted_sd"] * 100 - (occ["posted_sd"] * 100).round()).abs().max() < 1e-6))
    checks.append(("posted mean_score_2023 and SD_2023 are two-decimal values", "info", "yes" if two_dec else "no"))
    dm = (occ["mean"] - occ["posted_mean"]).abs()
    ds = (occ["sd"] - occ["posted_sd"]).abs()
    checks.append(("frozen form (tolerance 1e-9): our mean and SD = posted, all occupations", "info",
                   f"{int((dm > TOL_POSTED).sum())} means and {int((ds > TOL_POSTED).sum())} SDs differ (posted values are rounded)"))
    half = 0.005 + 1e-9
    check("our mean within 0.005 of posted two-decimal mean_score_2023, all occupations (restated after the run)",
          bool(dm.max() <= half), f"max gap {dm.max():.4f} over {occ.shape[0]} occupations; {int((dm > half).sum())} outside")
    check(f"our SD (ddof={a.ddof}) within 0.005 of posted two-decimal SD_2023, all occupations (restated after the run)",
          bool(ds.max() <= half), f"max gap {ds.max():.4f}; {int((ds > half).sum())} outside")
    for form, col in [("sample", "sd_sample"), ("population", "sd_pop")]:
        gap = (occ[col] - occ["posted_sd"]).abs().max()
        checks.append((f"diagnostic: posted SD_2023 against {form} SD", "info", f"max gap {gap:.4f}"))
    # side check: WP96 classes against posted potential23, for the two classes with a formula
    rm, rs = occ["posted_mean"], occ["posted_sd"]
    rounded_rule = {"aug": (rm < 0.4) & (rm + rs > 0.5), "auto": (rm > 0.6) & (rm - rs > 0.5)}
    for cls, flag in [("Augmentation Potential", "aug"), ("Automation Potential", "auto")]:
        posted = occ["posted_class"].astype(str).str.strip().str.lower() == cls.lower()
        ours = occ[flag]
        dis = int((posted != ours).sum())
        checks.append((f"side check (frozen form, unrounded values): WP96 rule for {cls} = posted potential23",
                       "agrees" if dis == 0 else "side miss",
                       f"ours {int(ours.sum())}, posted {int(posted.sum())}, disagree {dis}: "
                       + ", ".join(occ.index[posted != ours])))
        dis2 = int((posted != rounded_rule[flag]).sum())
        checks.append((f"diagnostic found after the run: rule on two-decimal values for {cls}", "info", f"disagree {dis2}"))

    # Figure 3 points
    rd = pd.read_csv(reading_path, sep="\t", dtype={"isco08": str}).fillna({"cluster": ""})
    recode = dict(x.split("=") for x in a.recode)
    rows = []
    for _, r in rd.iterrows():
        code = recode.get(r["isco08"], r["isco08"])
        if code not in occ.index:
            stop(f"ISCO code {code} ({r['label']}) not in the file")
        o = occ.loc[code]
        head = r["label"].split(",")[0].split(" and ")[0].lower().rstrip("s")[:8]
        title_ok = head in str(o["title"]).lower()
        m_ok, s_ok = coord_ok(o["mean"], r["read_mean"]), coord_ok(o["sd"], r["read_sd"])
        rows.append(dict(label=r["label"], isco08=code, file_title=o["title"], n_tasks=int(o["n_tasks"]),
                         our_mean=o["mean"], read_mean=r["read_mean"], gap_mean=o["mean"] - r["read_mean"], tol_mean=tol(r["read_mean"]),
                         our_sd=o["sd"], read_sd=r["read_sd"], gap_sd=o["sd"] - r["read_sd"], tol_sd=tol(r["read_sd"]),
                         our_sd_population=o["sd_pop"], title_ok=title_ok, matched=bool(m_ok and s_ok), how="label",
                         cluster=r["cluster"], class_wp96=o["class_wp96"], posted_class=o["posted_class"]))
    res = pd.DataFrame(rows)
    # pre-named clusters: judged as a set only when a point of the cluster misses under its label
    for cl in sorted(c for c in res["cluster"].unique() if c):
        idx = res.index[res["cluster"] == cl].tolist()
        if res.loc[idx, "matched"].all():
            continue
        dots = [(res.loc[i, "read_mean"], res.loc[i, "read_sd"]) for i in idx]
        for perm in itertools.permutations(range(len(idx))):
            if all(coord_ok(res.loc[i, "our_mean"], dots[p][0]) and coord_ok(res.loc[i, "our_sd"], dots[p][1]) for i, p in zip(idx, perm)):
                res.loc[idx, "matched"] = True
                res.loc[idx, "how"] = "set (label placement)"
                break
    res.round(4).to_csv(os.path.join(a.out, "results.tsv"), sep="\t", index=False)

    n_match = int(res["matched"].sum())
    check("every label's ISCO code has the label's head word in the file's title", bool(res["title_ok"].all()),
          "; ".join(f"{r.label} -> {r.isco08} {r.file_title}" for r in res.itertuples() if not r.title_ok) or "19 of 19")
    for r in res.itertuples():
        checks.append((f"Figure 3 point: {r.label}", "passed" if r.matched else "FAILED",
                       f"mean ours {r.our_mean:.4f} read {r.read_mean:.2f} (tol {r.tol_mean:.4f}); "
                       f"SD ours {r.our_sd:.4f} read {r.read_sd:.2f} (tol {r.tol_sd:.4f}); {r.how}"))
    check("MAIN: Figure 3 points matched (all 19 required)", n_match == len(res), f"{n_match} of {len(res)}")
    pop_match = sum(coord_ok(r.our_mean, r.read_mean) and coord_ok(r.our_sd_population, r.read_sd) for r in res.itertuples())
    checks.append(("named variant: population SD, points matched (label assignment)", "info", f"{pop_match} of {len(res)}"))
    checks.append(("Table 1 code 3435 (not in Figure 3) in the file", "info",
                   f"{'yes' if '3435' in occ.index else 'no'}"))
    checks.append(("settings", "info", f"score column {a.score_col}; ddof {a.ddof}; recode {recode or 'none'}; dropped tasks {a.drop_task or 'none'}"))

    with open(os.path.join(a.out, "checks.txt"), "w") as f:
        for c in checks:
            f.write("\t".join(c) + "\n")
    failed = [c for c in checks if c[1] == "FAILED"]
    print(f"{n_match} of {len(res)} Figure 3 points matched; {len(failed)} checks failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
