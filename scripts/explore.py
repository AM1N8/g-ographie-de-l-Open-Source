#!/usr/bin/env python3
"""Contrôle les tables préparées et trace les comptes américains par trimestre."""

import argparse
import json
import platform
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def read_tables(folder):
    paths = sorted(folder.glob("*.csv"))
    if not paths:
        raise SystemExit(f"Aucun CSV dans {folder}. Lancer d'abord scripts/prepare_data.py")
    # NA est le code GitHub de la Namibie, pas une valeur manquante.
    return {p.stem: pd.read_csv(p, keep_default_na=False, na_values=[""]) for p in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "outputs/prepared")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/exploration")
    args = parser.parse_args()
    data_dir = args.data.resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    tables = read_tables(data_dir)

    summary_rows = []
    missing_rows = []
    for name, df in tables.items():
        missing = int(df.isna().sum().sum())
        summary_rows.append({
            "dataset": name,
            "rows": len(df),
            "columns": len(df.columns),
            "missing_cells": missing,
            "missing_cell_pct": round(100 * missing / df.size, 6) if df.size else 0,
        })
        for column in df.columns:
            count = int(df[column].isna().sum())
            missing_rows.append({
                "dataset": name, "column": column, "missing_cells": count,
                "missing_pct": round(100 * count / len(df), 6) if len(df) else 0,
            })
    pd.DataFrame(summary_rows).to_csv(out / "dataset_summary.csv", index=False)
    pd.DataFrame(missing_rows).to_csv(out / "missing_by_column.csv", index=False)

    dev = tables["developers"]
    dev.head().to_csv(out / "developers_head.csv", index=False)
    tables["git_pushes"].head().to_csv(out / "git_pushes_head.csv", index=False)
    dev.describe().transpose().rename_axis("variable").reset_index().to_csv(
        out / "developers_describe.csv", index=False)
    dev.nunique().rename("distinct_values").rename_axis("variable").reset_index().to_csv(
        out / "developers_nunique.csv", index=False)

    economies = (dev.groupby(["year", "quarter"])["wb_iso3"].nunique()
                 .reset_index(name="economies_with_wb_code"))
    economies.to_csv(out / "economies_per_quarter.csv", index=False)

    usa = dev[dev["wb_iso3"] == "USA"].sort_values(["year", "quarter"]).copy()
    usa["period"] = usa["year"] + (usa["quarter"] - 1) / 4
    usa.to_csv(out / "usa_developers.csv", index=False)
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(usa["period"], usa["developer_accounts"], marker="o")
    ax.set(title="USA : comptes développeurs par trimestre",
           xlabel="Année (position du trimestre)", ylabel="Comptes développeurs")
    ax.ticklabel_format(style="plain", axis="y")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(out / "usa_developers.png", dpi=100)
    plt.close(fig)

    coverage = (tables["github_coverage"].groupby(["table", "status"]).size()
                .rename("rows").reset_index())
    coverage.to_csv(out / "coverage_by_status.csv", index=False)
    unmatched = (tables["unmatched_github_codes"].groupby(["target", "reason"]).size()
                 .rename("codes").reset_index())
    unmatched.to_csv(out / "unmatched_summary.csv", index=False)

    metadata = json.loads((ROOT / "data/metadata/preparation.json").read_text())
    first = int(usa.iloc[0]["developer_accounts"])
    last = int(usa.iloc[-1]["developer_accounts"])
    notes = f"""Exploration des données GitHub 2020-2025

Tables lues : {len(tables)}
Comptes développeurs : {len(dev)} lignes, {dev['github_code'].nunique()} codes GitHub
Pushes : {len(tables['git_pushes'])} lignes
Correspondances absentes ou ambiguës : {len(tables['unmatched_github_codes'])} lignes
USA : {first:,} comptes au T1 2020, {last:,} au T4 2025

Attention : developer_accounts est un stock de comptes (actifs ou non), pas un nombre
de nouveaux développeurs. Les cellules vides restent des observations absentes, pas des zéros.
Le pourcentage missing_cell_pct est calculé sur toutes les cellules de chaque table.
"""
    (out / "summary.txt").write_text(notes, encoding="utf-8")
    provenance = {
        "snapshot": metadata["snapshot"],
        "reference_preparation": metadata["preparation_id"],
        "data_directory": str(data_dir),
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "matplotlib": matplotlib.__version__,
    }
    (out / "run_info.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(notes)
    print("Résultats :", out)


if __name__ == "__main__":
    main()
