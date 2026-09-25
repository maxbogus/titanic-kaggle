#!/usr/bin/env python3
"""EDA для Titanic (Kaggle Getting Started competition).

Читает:
    data/raw/titanic/train.csv
    data/raw/titanic/test.csv

Пишет:
    docs/EDA_titanic.md                 — структурированный отчёт (markdown)
    docs/reports/figures/titanic_*.png  — графики (5 штук)
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("eda_titanic")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = REPO_ROOT / "data" / "raw" / "titanic"
DEFAULT_DOCS_DIR = REPO_ROOT / "docs"


def load_data(data_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    train = pd.read_csv(data_dir / "train.csv")
    test = pd.read_csv(data_dir / "test.csv")
    logger.info("Loaded train=%d, test=%d", len(train), len(test))
    return train, test


def class_balance(df: pd.DataFrame, fig_dir: Path) -> dict[str, float]:
    counts = df["Survived"].value_counts().sort_index()
    pct = (counts / len(df) * 100).round(2).to_dict()
    fig, ax = plt.subplots(figsize=(5, 4))
    bars = ax.bar(["Died (0)", "Survived (1)"], counts.values, color=["#c0392b", "#27ae60"])
    for bar, n in zip(bars, counts.values, strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 5,
            f"{n}\n({n / len(df) * 100:.1f}%)",
            ha="center",
            va="bottom",
        )
    ax.set_ylabel("Count")
    ax.set_title("Titanic — Class Balance")
    fig.tight_layout()
    fig.savefig(fig_dir / "titanic_class_balance.png", dpi=100)
    plt.close(fig)
    return {str(k): float(v) for k, v in pct.items()}


def missingness(df: pd.DataFrame, fig_dir: Path) -> dict[str, float]:
    pct = (df.isna().mean() * 100).round(2)
    pct = pct[pct > 0].sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 4))
    if len(pct) == 0:
        ax.text(0.5, 0.5, "No missing values", ha="center", va="center")
    else:
        pct.plot(kind="bar", ax=ax, color="#3498db")
        for i, v in enumerate(pct.values):
            ax.text(i, v + 0.3, f"{v:.1f}%", ha="center")
    ax.set_ylabel("Missing, %")
    ax.set_title("Titanic — Missing Values")
    ax.set_ylim(0, max(float(pct.values.max()) * 1.2, 1.0))
    fig.tight_layout()
    fig.savefig(fig_dir / "titanic_missingness.png", dpi=100)
    plt.close(fig)
    return pct.to_dict()


def age_distribution(df: pd.DataFrame, fig_dir: Path) -> dict[str, float]:
    fig, ax = plt.subplots(figsize=(7, 4))
    for survived, color in [(0, "#c0392b"), (1, "#27ae60")]:
        sub = df[df["Survived"] == survived]["Age"].dropna()
        ax.hist(sub, bins=30, alpha=0.6, label=f"Survived={survived}", color=color)
    ax.set_xlabel("Age")
    ax.set_ylabel("Count")
    ax.set_title("Titanic — Age distribution by survival")
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "titanic_age_dist.png", dpi=100)
    plt.close(fig)
    return {"mean_age": float(df["Age"].mean()), "median_age": float(df["Age"].median())}


def survival_by_categorical(df: pd.DataFrame, col: str, fig_dir: Path) -> dict[str, float]:
    rates = df.groupby(col, dropna=False)["Survived"].mean().sort_values(ascending=False) * 100
    fig, ax = plt.subplots(figsize=(6, 4))
    labels = [str(idx) for idx in rates.index]
    bars = ax.bar(labels, rates.values, color="#16a085")
    for bar, v in zip(bars, rates.values, strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{v:.1f}%",
            ha="center",
        )
    ax.set_ylabel("Survival rate, %")
    ax.set_title(f"Titanic — Survival rate by {col}")
    ax.set_ylim(0, max(float(rates.values.max()) * 1.15, 10.0))
    fig.tight_layout()
    fig.savefig(fig_dir / f"titanic_{col.lower()}_survival.png", dpi=100)
    plt.close(fig)
    return {str(k): round(float(v), 2) for k, v in rates.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--docs-dir", type=Path, default=DEFAULT_DOCS_DIR)
    args = parser.parse_args()

    fig_dir = args.docs_dir / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    train, test = load_data(args.data_dir)

    balance = class_balance(train, fig_dir)
    miss = missingness(train, fig_dir)
    age_stats = age_distribution(train, fig_dir)
    sex_rates = survival_by_categorical(train, "Sex", fig_dir)
    pclass_rates = survival_by_categorical(train, "Pclass", fig_dir)
    embarked_rates = survival_by_categorical(train, "Embarked", fig_dir)

    md: list[str] = []
    md.append("# EDA — Titanic (Getting Started)")
    md.append("")
    md.append(
        f"> Train: {len(train)} строк, test: {len(test)} строк, "
        f"фичей: {len(train.columns) - 2}"
    )
    md.append("")
    md.append("## 1. Class balance")
    md.append("")
    for k, v in balance.items():
        label = "Died" if k == "0" else "Survived"
        md.append(f"- Survived={k} ({label}): **{v}%**")
    md.append("")
    md.append("![class balance](reports/figures/titanic_class_balance.png)")
    md.append("")
    md.append("## 2. Пропуски")
    md.append("")
    if miss:
        md.append("| col | missing % |")
        md.append("|---|---|")
        for k, v in miss.items():
            md.append(f"| {k} | {v} |")
    else:
        md.append("Пропусков нет.")
    md.append("")
    md.append("![missing](reports/figures/titanic_missingness.png)")
    md.append("")
    md.append("## 3. Распределение Age")
    md.append("")
    md.append(f"- mean: **{age_stats['mean_age']:.1f}**")
    md.append(f"- median: **{age_stats['median_age']:.1f}**")
    md.append("")
    md.append("![age](reports/figures/titanic_age_dist.png)")
    md.append("")
    md.append("## 4. Survival rate by Sex")
    md.append("")
    md.append("| Sex | survival % |")
    md.append("|---|---|")
    for k, v in sex_rates.items():
        md.append(f"| {k} | {v} |")
    md.append("")
    md.append("![sex](reports/figures/titanic_sex_survival.png)")
    md.append("")
    md.append("## 5. Survival rate by Pclass")
    md.append("")
    md.append("| Pclass | survival % |")
    md.append("|---|---|")
    for k, v in pclass_rates.items():
        md.append(f"| {k} | {v} |")
    md.append("")
    md.append("![pclass](reports/figures/titanic_pclass_survival.png)")
    md.append("")
    md.append("## 6. Survival rate by Embarked")
    md.append("")
    md.append("| Embarked | survival % |")
    md.append("|---|---|")
    for k, v in embarked_rates.items():
        md.append(f"| {k or '(NaN)'} | {v} |")
    md.append("")
    md.append("![embarked](reports/figures/titanic_embarked_survival.png)")
    md.append("")

    out_md = args.docs_dir / "EDA_titanic.md"
    out_md.write_text("\n".join(md), encoding="utf-8")
    logger.info("Wrote %s", out_md)
    logger.info("Figures saved to %s", fig_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
