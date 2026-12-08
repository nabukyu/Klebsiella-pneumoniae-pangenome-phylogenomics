#!/usr/bin/env python3

"""
Virulence Genes Presence/Absence Heatmap
=========================================

Project:
Genomic analysis of Klebsiella pneumoniae

Description:
Generates a presence/absence heatmap of virulence-associated
genes across K. pneumoniae genomes.

Input:
CSV file containing:
- Genome
- Country
- ST
- Virulence gene presence/absence values (0/1)

Output:
High-resolution PNG heatmap.

Usage:
    python virulence_heatmap.py

    python virulence_heatmap.py \
        --input /path/to/Virulence_genes_presence_absence.csv \
        --output /path/to/figures/virulence_heatmap.png
"""

# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path


# ============================================================
# 2. COMMAND-LINE ARGUMENTS
# ============================================================

parser = argparse.ArgumentParser(
    description="Generate a virulence gene presence/absence heatmap."
)

parser.add_argument(
    "--input",
    default="Virulence_genes_presence_absence.csv",
    help="Path to virulence gene presence/absence CSV file"
)

parser.add_argument(
    "--output",
    default="virulence_heatmap.png",
    help="Output path for heatmap PNG"
)

args = parser.parse_args()

input_file = Path(args.input).expanduser()
output_file = Path(args.output).expanduser()


# ============================================================
# 3. CHECK INPUT FILE
# ============================================================

if not input_file.is_file():
    raise FileNotFoundError(
        f"Input file does not exist: {input_file}"
    )

# Create output directory if necessary
output_file.parent.mkdir(parents=True, exist_ok=True)


# ============================================================
# 4. LOAD DATA
# ============================================================

df = pd.read_csv(input_file)

print("Dataset loaded successfully.")
print("Dataset dimensions:", df.shape)


# ============================================================
# 5. IDENTIFY METADATA AND VIRULENCE FEATURES
# ============================================================

metadata_columns = ["Genome", "Country", "ST"]

missing_columns = [
    col for col in metadata_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required metadata columns: {missing_columns}"
    )

gene_columns = [
    col for col in df.columns
    if col not in metadata_columns
]

if not gene_columns:
    raise ValueError("No virulence gene columns found.")


# ============================================================
# 6. VALIDATE DATA
# ============================================================

if df["Genome"].isna().any():
    raise ValueError("Missing genome identifiers detected.")

if df["Genome"].duplicated().any():
    raise ValueError("Duplicate genome identifiers detected.")

if df[gene_columns].isna().any().any():
    raise ValueError("Missing values detected in virulence matrix.")

df[gene_columns] = df[gene_columns].apply(
    pd.to_numeric,
    errors="raise"
)

if not df[gene_columns].isin([0, 1]).all().all():
    raise ValueError(
        "Virulence matrix must contain only binary values 0 and 1."
    )


# ============================================================
# 7. CREATE GENOME LABELS
# ============================================================

labels = (
    df["Genome"].astype(int).astype(str).str.zfill(4)
)


# ============================================================
# 8. EXTRACT PRESENCE/ABSENCE MATRIX
# ============================================================

matrix = df[gene_columns].values


# ============================================================
# 9. DEFINE LIGHT GREEN COLOUR GRADIENT
# ============================================================

base_cmap = plt.colormaps["Greens"]

light_greens = LinearSegmentedColormap.from_list(
    "light_greens",
    base_cmap(np.linspace(0.05, 0.85, 256))
)


# ============================================================
# 10. GENERATE HEATMAP
# ============================================================

fig, ax = plt.subplots(figsize=(18, 10))

heatmap = ax.imshow(
    matrix,
    aspect="auto",
    interpolation="nearest",
    cmap=light_greens,
    vmin=0,
    vmax=1
)


# ============================================================
# 11. CONFIGURE AXES AND LABELS
# ============================================================

ax.set_xticks(range(len(gene_columns)))

ax.set_xticklabels(
    gene_columns,
    rotation=60,
    ha="right",
    fontsize=9
)

ax.set_yticks(range(len(labels)))

ax.set_yticklabels(
    labels,
    rotation=45,
    ha="right",
    fontsize=9
)

ax.set_xlabel("Virulence-associated genes", fontsize=12)
ax.set_ylabel("Genome", fontsize=12)

ax.set_title(
    "Distribution of Virulence-Associated Genes Across "
    "K. pneumoniae Genomes",
    fontsize=16
)


# ============================================================
# 12. ADD COLORBAR
# ============================================================

cbar = fig.colorbar(heatmap, ax=ax)

cbar.set_ticks([0, 1])

cbar.set_ticklabels([
    "Not detected (0)",
    "Detected (1)"
])


# ============================================================
# 13. SAVE FIGURE
# ============================================================

plt.tight_layout()

plt.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# ============================================================
# 14. REPORT ANALYSIS SUMMARY
# ============================================================

print("\nVirulence heatmap successfully generated!")

print("Number of genomes:", len(df))
print("Number of virulence-associated genes:", len(gene_columns))
print("Output figure:", output_file.resolve())
