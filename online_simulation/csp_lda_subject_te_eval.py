import argparse
import csv
from pathlib import Path

import numpy as np

from pilot_filtered_loso_from_classical_consensus import (
    DATA_ROOT_2B,
    csp_features,
    fit_csp,
    load_subject_files,
    set_seed,
)
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis


def parse_args():
    parser = argparse.ArgumentParser(description="Same-subject T->E CSP+LDA evaluation for BCI IV 2b.")
    parser.add_argument("--subject", type=int, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    t_rows, e_rows = load_subject_files(args.subject, DATA_ROOT_2B)
    if not t_rows or not e_rows:
        raise RuntimeError(f"Subject {args.subject} does not have both T and E rows.")

    x_train = np.stack([row["x2d"] for row in t_rows], axis=0)
    y_train = np.asarray([row["label"] for row in t_rows], dtype=np.int64)
    x_test = np.stack([row["x2d"] for row in e_rows], axis=0)
    y_test = np.asarray([row["label"] for row in e_rows], dtype=np.int64)

    filters = fit_csp(x_train, y_train)
    feats_train = csp_features(x_train, filters)
    feats_test = csp_features(x_test, filters)

    clf = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
    clf.fit(feats_train, y_train)
    pred = clf.predict(feats_test)
    acc = float((pred == y_test).mean())

    out_csv = output_dir / f"sub{args.subject}_csp_lda_subject_te_eval.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["subject", "method", "protocol", "train_trials", "test_trials", "test_acc"])
        writer.writerow([args.subject, "csp_lda", "same_subject_T_to_E", len(y_train), len(y_test), f"{acc:.6f}"])

    print(f"SUBJECT={args.subject} ACC={acc:.6f} CSV={out_csv}")


if __name__ == "__main__":
    main()
