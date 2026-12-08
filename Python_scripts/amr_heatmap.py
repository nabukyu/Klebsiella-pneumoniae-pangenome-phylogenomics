#!/usr/bin/env python3

"""
Acquired AMR Genes Presence/Absence Heatmap
============================================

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
    description="Generate an acquired AMR gene presence/absence heatmap."
)

parser.add_argument(
    "--input",
    default="AMR_acquired_genes_presence_absence.csv",
    help="Path to acquired AMR presence/absence CSV file"
)

parser.add_argument(
    "--output",
    default="AMR_acquired_genes_heatmap.png",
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
# 5. IDENTIFY METADATA AND AMR FEATURES
# ============================================================

metadata_columns = ["Strain", "ST", "Country"]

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
    raise ValueError("No AMR gene columns found.")

# ============================================================
# 6. VALIDATE DATA
# ============================================================

if df["Strain"].isna().any():
    raise ValueError("Missing genome identifiers detected.")

if df["Strain"].duplicated().any():
    raise ValueError("Duplicate genome identifiers detected.")

if df[gene_columns].isna().any().any():
    raise ValueError("Missing values detected in AMR matrix.")

df[gene_columns] = df[gene_columns].apply(
    pd.to_numeric,
    errors="raise"
)

if not df[gene_columns].isin([0, 1]).all().all():
    raise ValueError(
        "AMR matrix must contain only binary values 0 and 1."
    )

# ============================================================
# 7. CREATE GENOME LABELS
# ============================================================

labels = (
    df["Strain"].astype(int).astype(str).str.zfill(4)
)

# ============================================================
# 8. EXTRACT PRESENCE/ABSENCE MATRIX
# ============================================================

matrix = df[gene_columns].values

# ============================================================
# 9. DEFINE LIGHT BLUE COLOUR GRADIENT
# ============================================================

base_cmap = plt.colormaps["Blues"]

light_blues = LinearSegmentedColormap.from_list(
    "light_blues",
    base_cmap(np.linspace(0.05, 0.65, 256))
)

# ============================================================
# 10. GENERATE HEATMAP
# ============================================================

fig, ax = plt.subplots(figsize=(18, 10))

heatmap = ax.imshow(
    matrix,
    aspect="auto",
    interpolation="nearest",
    cmap=light_blues,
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

ax.set_xlabel("Acquired AMR genes", fontsize=12)
ax.set_ylabel("Genome", fontsize=12)

ax.set_title(
    "Distribution of Acquired AMR Genes Across "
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

