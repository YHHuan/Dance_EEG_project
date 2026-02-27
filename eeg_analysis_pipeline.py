"""
Social Dance Intervention — EEG Analysis Pipeline
==================================================
Consolidated Python pipeline for all post-MATLAB analyses.

Data flow:
  MATLAB (Brainstorm + EEGLab)
    → MSE per epoch         → Reshaped_All_msentropy.mat
    → Coherence per epoch   → FFT_Coh_result_EC.mat / FFT_Coh_result_Photo_video.mat

  Python (this script)
    Step 0  Box plots — dance quality Pre vs Post
    Step 1  MSE Pre vs Post (Wilcoxon signed-rank) + heatmaps
    Step 2  Coherence Pre vs Post (Wilcoxon signed-rank) + connectivity plots
    Step 4  MSE × Memory accuracy (Spearman + permutation)
    Step 5  MSE × Dance quality  (Spearman + permutation, baseline + diff + combined)
    Step 6  Coherence × Memory accuracy (Spearman + permutation)
    Step 7  Coherence × Dance quality  (Spearman + permutation)

USAGE
-----
  1. Edit PATHS section below.
  2. python eeg_analysis_pipeline.py          # run everything
     python eeg_analysis_pipeline.py --step 1 # run only one step

VERIFIED DATA SHAPES (confirmed by running against actual files)
-----------------------------------------------------------------
  Reshaped_All_msentropy.mat  → reshaped_data[0,i] shape (12, 100, 32)
    index 0=Photo_pre, 1=Photo_post, 2=Video_pre, 3=Video_post, 4=EC_pre, 5=EC_post
  FFT_Coh_result_EC.mat       → Cxy_pre_all shape (15, 1), each cell (1,5) bands,
                                  each band (32,32) channels, each element (1,40) epochs
  FFT_Coh_result_Photo_video  → same but shape (15, 2): col0=Photo, col1=Video
  Dance_accuracy_median.xlsx  → 12 subjects, 6 metric columns
  Dance_quality_median.xlsx   → 11 subjects, 5 dance-dimension columns (A–E w15-w4)
  pure_data_for_box_plot.xlsx → 11 subjects, W4+W15 scores for 5 dimensions

KNOWN DISCREPANCIES IN ORIGINAL MATLAB CODE
--------------------------------------------
  - MATLAB uses alpha=8–13 Hz; methodology text states 7–13 Hz.
  - MATLAB uses theta=4–8 Hz; methodology text states 4–7 Hz.
  Data is already computed; these cannot be retroactively changed.
  See eeg_coherence_compute.m for a corrected MATLAB script.
"""

import argparse
import os
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')          # non-interactive backend; safe for servers & WSL
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.gridspec as gridspec
from matplotlib import cm
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
import scipy.io as sio
import seaborn as sns
from scipy.stats import rankdata, wilcoxon
from tqdm import tqdm


# ============================================================
# PATHS — edit BASE_DIR and the mat/xlsx paths if needed
# ============================================================

BASE_DIR = Path(r"C:\Users\micha\Downloads\研究\dance")

# MSE mat files (all identical copies; using the folder closest to each step)
MSE_PREPOST_MAT  = BASE_DIR / "pure_MSE_correlation"    / "Reshaped_All_msentropy.mat"
MSE_ACCURACY_MAT = BASE_DIR / "MSE_accuracy_correlation" / "Reshaped_All_msentropy.mat"
MSE_DANCE_MAT    = BASE_DIR / "MSE_dance_correlation"    / "Reshaped_All_msentropy.mat"

# Coherence mat files
COH_EC_MAT  = BASE_DIR / "Coherence_accuracy_correlation" / "FFT_Coh_result_EC.mat"
COH_PV_MAT  = BASE_DIR / "Coherence_accuracy_correlation" / "FFT_Coh_result_Photo_video.mat"

# Background head image for connectivity plots
EEG_HEAD_IMG = BASE_DIR / "coherence" / "EEG_head.png"

# Behavioural spreadsheets
ACCURACY_XLSX    = BASE_DIR / "MSE_accuracy_correlation" / "Dance_accuracy_median.xlsx"
DANCE_QUAL_XLSX  = BASE_DIR / "MSE_dance_correlation"    / "Dance_quality_median.xlsx"
BOX_PLOT_XLSX    = BASE_DIR / "box_plot"                 / "pure_data_for_box_plot.xlsx"

# All outputs go here
OUTPUT_DIR = BASE_DIR / "output"


# ============================================================
# CONSTANTS (do not change unless you truly change the data)
# ============================================================

CHANNELS = [
    'Fp1', 'Fz',  'F3',  'F7',  'FT9', 'FC5', 'FC1', 'C3',
    'T7',  'TP9', 'CP5', 'CP1', 'Pz',  'P3',  'P7',  'O1',
    'Oz',  'O2',  'P4',  'P8',  'TP10','CP6', 'CP2', 'Cz',
    'C4',  'T8',  'FT10','FC6', 'FC2', 'F4',  'F8',  'FP2',
]
N_CH = 32

# Bands in the order stored in MATLAB: delta=0, theta=1, alpha=2, beta=3, gamma=4
BAND_NAMES = ['delta', 'theta', 'alpha', 'beta', 'gamma']
BAND_COLORS = ['royalblue', 'mediumseagreen', 'darkorange', 'firebrick', 'mediumpurple']
N_BANDS = 5

CONDITIONS = ['Photo', 'Video', 'EC']

# 1-indexed IDs of valid subjects (participants 5, 6, 8 excluded for bad EEG)
VALID_SUBJ_IDS = [1, 2, 3, 4, 7, 9, 10, 11, 12, 13, 14, 15]  # → N=12

# Dance quality analysis uses one additional exclusion (subject at index 1)
# → N=11, matching Dance_quality_median.xlsx row count
DANCE_SUBJ_DEL_IDX = 1

ALPHA   = 0.01   # significance level for all EEG tests
N_PERM  = 1000   # permutation iterations for Spearman tests

# Normalised EEG electrode positions (x, y) on head image [0,1]×[0,1]
# Order matches CHANNELS list
CHANNEL_LOC = [
    (0.3896, 0.8545), (0.4943, 0.7296), (0.3465, 0.7368), (0.2088, 0.7655),
    (0.0495, 0.6665), (0.2116, 0.6177), (0.3853, 0.5919), (0.2819, 0.4756),
    (0.0724, 0.4771), (0.0523, 0.2819), (0.1772, 0.3393), (0.3939, 0.3738),
    (0.4943, 0.2503), (0.3379, 0.2303), (0.2059, 0.1929), (0.3824, 0.0997),
    (0.4972, 0.0824), (0.6020, 0.0968), (0.6364, 0.2331), (0.7856, 0.2044),
    (0.9306, 0.2719), (0.8029, 0.3350), (0.6005, 0.3738), (0.4886, 0.4771),
    (0.7125, 0.4728), (0.9148, 0.4756), (0.9392, 0.6694), (0.7555, 0.6206),
    (0.5991, 0.5976), (0.6479, 0.7368), (0.7828, 0.7626), (0.5977, 0.8545),
]


# ============================================================
# UTILITIES
# ============================================================

def makedirs(*paths):
    for p in paths:
        Path(p).mkdir(parents=True, exist_ok=True)


# ---------- Wilcoxon signed-rank with signed W-statistic --------------------

def signed_wilcoxon(pre: np.ndarray, post: np.ndarray):
    """
    Wilcoxon signed-rank test on (post – pre).
    Returns (W, p) where W > 0 means post > pre (increase).
    """
    diff = post - pre
    nonzero = diff[diff != 0]
    if len(nonzero) == 0:
        return 0.0, 1.0
    abs_diff = np.abs(nonzero)
    ranks    = np.argsort(np.argsort(abs_diff)) + 1
    W_pos    = float(np.sum(ranks[nonzero > 0]))
    W_neg    = float(np.sum(ranks[nonzero < 0]))
    W = min(W_pos, W_neg)
    W = -W if W_pos < W_neg else W
    _, p = wilcoxon(nonzero)
    return W, float(p)


# ---------- Vectorised Spearman + permutation --------------------------------

def spearman_perm_batch(X: np.ndarray, y: np.ndarray, n_perm: int = N_PERM):
    """
    Spearman correlation + permutation p-value for many features at once.

    Parameters
    ----------
    X : (n_subj, n_features)  — EEG values; may contain NaN columns
    y : (n_subj,)             — behavioural score

    Returns
    -------
    rho  : (n_features,)   observed Spearman ρ (0 where skipped)
    pval : (n_features,)   permutation p-value (1 where skipped)
    """
    n, m = X.shape
    rho  = np.zeros(m)
    pval = np.ones(m)

    # Rank-transform y once
    yr = rankdata(y).astype(float) - rankdata(y).mean()
    yr_norm = np.linalg.norm(yr)
    if yr_norm == 0:
        return rho, pval

    # Rank-transform each column of X; skip constant/NaN columns
    Xr = np.zeros_like(X, dtype=float)
    valid = np.zeros(m, dtype=bool)
    for j in range(m):
        col = X[:, j]
        if np.isnan(col).any() or np.all(col == col[0]):
            continue
        Xr[:, j] = rankdata(col).astype(float) - rankdata(col).mean()
        valid[j] = True

    if not valid.any():
        return rho, pval

    Xr_v   = Xr[:, valid]
    norms  = np.linalg.norm(Xr_v, axis=0)
    norms[norms == 0] = np.nan
    rho_obs = (Xr_v.T @ yr) / (norms * yr_norm)  # (n_valid,)

    # Permutation
    count = np.zeros(rho_obs.shape)
    for _ in range(n_perm):
        yr_perm  = rankdata(np.random.permutation(y)).astype(float)
        yr_perm -= yr_perm.mean()
        rho_perm = (Xr_v.T @ yr_perm) / (norms * np.linalg.norm(yr_perm))
        count   += (np.abs(rho_perm) >= np.abs(rho_obs))
    pval_v = (count + 1) / (n_perm + 1)

    rho[valid]  = rho_obs
    pval[valid] = pval_v
    return rho, pval


# ---------- Colormaps --------------------------------------------------------

def cmap_bwr_black():
    """Diverging blue–white–red with black at extremes (for Wilcoxon W heatmaps)."""
    return mcolors.LinearSegmentedColormap.from_list(
        'bwr_black',
        [(0.0, 'black'), (0.1, 'blue'), (0.5, 'white'), (0.9, 'red'), (1.0, 'black')],
    )


def cmap_spearman():
    """Lime-green → light-grey → orange (for Spearman ρ heatmaps)."""
    cdict = {
        'red':   ((0.0, 0.196, 0.196), (0.5, 0.827, 0.827), (1.0, 1.0,   1.0)),
        'green': ((0.0, 0.804, 0.804), (0.5, 0.827, 0.827), (1.0, 0.647, 0.647)),
        'blue':  ((0.0, 0.196, 0.196), (0.5, 0.827, 0.827), (1.0, 0.0,   0.0)),
    }
    cmap = LinearSegmentedColormap('LimeGrayOrange', cdict)
    cmap.set_bad(color='lightgray')
    return cmap


def cmap_blue_white_red():
    """Blue → light-grey → red (for MSE-dance heatmaps)."""
    cdict = {
        'red':   ((0.0, 0.1, 0.1), (0.5, 0.9, 0.9), (1.0, 1.0, 1.0)),
        'green': ((0.0, 0.1, 0.1), (0.5, 0.9, 0.9), (1.0, 0.0, 0.0)),
        'blue':  ((0.0, 1.0, 1.0), (0.5, 0.9, 0.9), (1.0, 0.1, 0.1)),
    }
    cmap = LinearSegmentedColormap('BlueWhiteRed', cdict)
    cmap.set_bad(color='lightgray')
    return cmap


# ---------- Plotting helpers -------------------------------------------------

def _heatmap_mse_W(W_vals: np.ndarray, channels, condition: str, out_path):
    """W-value heatmap: channels (rows) × MSE scales 1–100 (columns)."""
    cmap = cmap_bwr_black()
    vmax = 8
    fig  = plt.figure(figsize=(12, 8))
    gs   = gridspec.GridSpec(1, 2, width_ratios=[20, 1], wspace=0.05)
    ax   = fig.add_subplot(gs[0])
    im   = ax.imshow(W_vals, cmap=cmap, aspect='auto', vmin=-vmax, vmax=vmax)

    x_ticks = np.arange(9, 100, 10)
    ax.set_xticks(x_ticks)
    ax.set_xticklabels([str(i) for i in range(10, 101, 10)], fontsize=9)
    ax.set_yticks(range(len(channels)))
    ax.set_yticklabels(channels, fontsize=8)
    ax.set_xlabel('Scale factor', fontsize=11)
    ax.set_ylabel('EEG Electrode', fontsize=11)
    ax.set_title(f'{condition}: Wilcoxon W-value (Post – Pre)', fontsize=13, pad=8)
    ax.hlines(np.arange(len(channels)) - 0.5, 0, 99, color='grey', linewidth=0.3)
    ax.vlines(x_ticks, -0.5, len(channels) - 0.5, color='grey', linewidth=0.3)

    cb_ax = fig.add_subplot(gs[1])
    plt.colorbar(im, cax=cb_ax).set_label('W-value', rotation=270, labelpad=14)
    fig.savefig(str(out_path), bbox_inches='tight', dpi=150)
    plt.close(fig)


def _heatmap_spearman(data_slice, p_slice, title: str, out_path,
                      xtick_labels, y_labels, cmap=None, alpha=ALPHA):
    """Seaborn heatmap of Spearman ρ, masking non-significant cells."""
    if cmap is None:
        cmap = cmap_spearman()
    mask = (p_slice.T >= alpha) | np.isnan(data_slice.T)
    fig, ax = plt.subplots(figsize=(13, 9), facecolor='white')
    sns.heatmap(
        data_slice.T, mask=mask, annot=False, cmap=cmap,
        center=0, vmin=-1, vmax=1,
        xticklabels=xtick_labels[:data_slice.shape[0]],
        yticklabels=y_labels,
        cbar_kws={'label': 'Spearman ρ', 'shrink': 0.9},
        linewidths=0.5, linecolor='grey', ax=ax,
    )
    ax.set_title(title, fontsize=15, pad=10)
    ax.set_xlabel('MSE Scale Factor', fontsize=12)
    ax.set_ylabel('EEG Electrode', fontsize=12)
    plt.xticks(rotation=30, fontsize=10)
    plt.yticks(fontsize=9)
    plt.tight_layout()
    fig.savefig(str(out_path), bbox_inches='tight', dpi=200)
    plt.close(fig)


def _head_connectivity(r_mat: np.ndarray, sig_pairs: set, band: str, cond: str,
                       title: str, out_path, background):
    """
    Draw EEG head connectivity plot coloured by Spearman ρ.
    Only channel pairs in sig_pairs are drawn.
    """
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.imshow(background, extent=[0, 1, 0, 1], aspect='equal')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')

    for i in range(N_CH):
        for j in range(N_CH):
            if i == j:
                continue
            r = r_mat[i, j]
            if np.isnan(r) or r == 0:
                continue
            if (band, cond, CHANNELS[i], CHANNELS[j]) not in sig_pairs:
                continue
            x1, y1 = CHANNEL_LOC[i]
            x2, y2 = CHANNEL_LOC[j]
            color = cm.coolwarm((r + 1) / 2)   # map [-1,1] → coolwarm
            lw    = 1.0 + 4.0 * abs(r)
            ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw, alpha=0.65)

    ax.set_title(title, fontsize=16)
    plt.tight_layout()
    fig.savefig(str(out_path), bbox_inches='tight', dpi=150)
    plt.close(fig)


def _head_W(W_band: np.ndarray, p_band: np.ndarray, band: str, cond: str,
            out_path, background, alpha=ALPHA):
    """
    Draw W-value connectivity on EEG head (coherence Pre vs Post).
    Warm = positive W (Post > Pre), cool = negative W (Post < Pre).
    """
    cmap = mcolors.LinearSegmentedColormap.from_list(
        'bwr_head',
        [(0, 'white'), (0.49, 'blue'), (0.5, 'black'), (0.51, 'red'), (1, 'white')],
    )
    W_max = np.nanmax(np.abs(W_band)) or 1.0

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.imshow(background, extent=[0, 1, 0, 1], aspect='equal')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')

    for i in range(N_CH):
        for j in range(N_CH):
            if i == j or p_band[i, j] >= alpha:
                continue
            W = W_band[i, j]
            if W == 0:
                continue
            color = cmap((W + W_max) / (2 * W_max))
            lw    = 1.0 + 4.0 * abs(W) / W_max
            x1, y1 = CHANNEL_LOC[i]
            x2, y2 = CHANNEL_LOC[j]
            ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw, alpha=0.6)

    ax.set_title(f'{band.capitalize()} – {cond} (W-value)', fontsize=14)
    plt.tight_layout()
    fig.savefig(str(out_path), bbox_inches='tight', dpi=150)
    plt.close(fig)


# ---------- Data loading helpers --------------------------------------------

def _avg_coh_cell(band_cell: np.ndarray) -> np.ndarray:
    """
    Average epochs for one band's 32×32 coherence cell array.
    Each element band_cell[i,j] is shape (1, 40) = 40 epochs.
    Returns float (32, 32) array.
    """
    mat = np.zeros((32, 32))
    for i in range(32):
        for j in range(32):
            val = band_cell[i, j]
            mat[i, j] = float(np.mean(val)) if isinstance(val, np.ndarray) else float(val)
    return mat


def load_coherence_per_subject():
    """
    Load and epoch-average coherence for all VALID_SUBJ_IDS.

    Returns
    -------
    coh : dict with keys 'Photo', 'Video', 'EC'
          each value is (pre, post) tuple of shape (12, 5, 32, 32)
            axis 0 = subjects (12)
            axis 1 = bands (5)
            axis 2,3 = channels (32×32)
    """
    data_pv = sio.loadmat(str(COH_PV_MAT))
    data_ec = sio.loadmat(str(COH_EC_MAT))

    cond_cfg = {
        'Photo': (0, data_pv),
        'Video': (1, data_pv),
        'EC':    (0, data_ec),
    }

    coh = {c: ([], []) for c in CONDITIONS}

    for subj_id in VALID_SUBJ_IDS:
        idx = subj_id - 1   # 0-indexed row

        for cond, (col, mat_data) in cond_cfg.items():
            pre_cell  = mat_data['Cxy_pre_all'][idx, col]
            post_cell = mat_data['Cxy_post_all'][idx, col]

            if (not isinstance(pre_cell, np.ndarray) or pre_cell.shape != (1, 5) or
                    not isinstance(post_cell, np.ndarray) or post_cell.shape != (1, 5)):
                # Empty cell (subject had bad data for this condition) — skip
                # NOTE: This should not happen for VALID_SUBJ_IDS
                print(f"  WARNING: empty coherence cell for subject {subj_id}, {cond}")
                continue

            pre_bands  = np.stack([_avg_coh_cell(pre_cell[0, b])  for b in range(5)])
            post_bands = np.stack([_avg_coh_cell(post_cell[0, b]) for b in range(5)])
            coh[cond][0].append(pre_bands)
            coh[cond][1].append(post_bands)

    return {c: (np.stack(v[0]), np.stack(v[1])) for c, v in coh.items()}
    # shapes: (12, 5, 32, 32)


def load_sig_pairs(xlsx_path) -> set:
    """
    Load significant coherence channel pairs from Excel.
    Returns a set of (band, condition, ch1, ch2) tuples (symmetric).
    """
    df = pd.read_excel(str(xlsx_path))
    pairs = set()
    for _, row in df.iterrows():
        b, c, c1, c2 = row['Band'], row['Condition'], row['Channel_1'], row['Channel_2']
        pairs.add((b, c, c1, c2))
        pairs.add((b, c, c2, c1))
    return pairs


def average_mse_5scales(arr: np.ndarray) -> np.ndarray:
    """
    Average every 5 consecutive MSE scales → 20 bins.
    Input : (N_subj, 100, 32)
    Output: (N_subj,  20, 32)
    """
    N, _, ch = arr.shape
    return arr.reshape(N, 20, 5, ch).mean(axis=2)


# ============================================================
# STEP 0 — Behavioral box plots
# ============================================================

def step0_box_plots():
    """
    Box plots comparing dance quality (5 dimensions) at Week 4 vs Week 15.

    Input : BOX_PLOT_XLSX
    Output: output/box_plots/dance_quality_boxplot.png
    """
    out = OUTPUT_DIR / "box_plots"
    makedirs(out)
    print("\n=== STEP 0: Behavioral Box Plots ===")

    df = pd.read_excel(str(BOX_PLOT_XLSX))
    dims = ['A', 'B', 'C', 'D', 'E']
    dim_labels = [
        'Movement\nSequence Memory', 'Rhythm',
        'Eye Contact', 'Time', 'Space',
    ]

    fig, axes = plt.subplots(1, 5, figsize=(14, 6), sharey=False)
    fig.suptitle('Social Dance Quality: Week 4 vs Week 15', fontsize=14, y=1.01)

    for ax, d, label in zip(axes, dims, dim_labels):
        w4  = df[f'{d}_W4'].values
        w15 = df[f'{d}_W15'].values
        bp  = ax.boxplot(
            [w4, w15],
            labels=['W4', 'W15'],
            patch_artist=True,
            medianprops=dict(color='black', linewidth=2),
        )
        bp['boxes'][0].set_facecolor('#7eb0d4')
        bp['boxes'][1].set_facecolor('#fd7f6f')
        ax.set_title(label, fontsize=10, pad=4)
        ax.set_ylabel('Score (%)', fontsize=9)
        ax.grid(axis='y', linestyle='--', alpha=0.5)

    plt.tight_layout()
    path = out / "dance_quality_boxplot.png"
    fig.savefig(str(path), bbox_inches='tight', dpi=200)
    plt.close(fig)
    print(f"  Saved: {path}")
    print("Step 0 complete.\n")


# ============================================================
# STEP 1 — MSE Pre vs Post (Wilcoxon signed-rank)
# ============================================================

def step1_mse_prepost():
    """
    Wilcoxon signed-rank test: Pre vs Post MSE for each
    scale (1–100) × channel (32) × condition (Photo, Video, EC).

    Input : MSE_PREPOST_MAT
    Output: output/mse_prepost/
              {cond}_results.xlsx       sheets: p_vals, h_vals, W_vals
              {cond}_W_heatmap.png
    """
    out = OUTPUT_DIR / "mse_prepost"
    makedirs(out)
    print("=== STEP 1: MSE Pre vs Post ===")

    data = sio.loadmat(str(MSE_PREPOST_MAT))['reshaped_data']

    for c_idx, cond in enumerate(CONDITIONS):
        pre  = data[0, 2 * c_idx]       # (12, 100, 32)
        post = data[0, 2 * c_idx + 1]

        p_vals = np.ones((N_CH, 100))
        W_vals = np.zeros((N_CH, 100))

        for ch in tqdm(range(N_CH), desc=f'  {cond}'):
            for sc in range(100):
                W, p = signed_wilcoxon(pre[:, sc, ch], post[:, sc, ch])
                p_vals[ch, sc] = p
                W_vals[ch, sc] = W if p <= ALPHA else 0.0

        h_vals = (p_vals <= ALPHA).astype(int)

        xlsx = out / f"{cond}_results.xlsx"
        with pd.ExcelWriter(str(xlsx)) as writer:
            pd.DataFrame(p_vals, index=CHANNELS).to_excel(writer, sheet_name='p_vals')
            pd.DataFrame(h_vals, index=CHANNELS).to_excel(writer, sheet_name='h_vals')
            pd.DataFrame(W_vals, index=CHANNELS).to_excel(writer, sheet_name='W_vals')
        print(f"  Saved: {xlsx}")

        _heatmap_mse_W(W_vals, CHANNELS, cond, out / f"{cond}_W_heatmap.png")
        print(f"  Saved: {out}/{cond}_W_heatmap.png")

    print("Step 1 complete.\n")


# ============================================================
# STEP 2 — Coherence Pre vs Post (Wilcoxon signed-rank)
#          + extract significant pairs
# ============================================================

def step2_coherence_prepost():
    """
    Wilcoxon signed-rank test: Pre vs Post coherence for each
    band × electrode pair × condition.

    Input : COH_EC_MAT, COH_PV_MAT
    Output: output/coherence_prepost/
              Coh_results_{cond}.xlsx
              W_head_{band}_{cond}.png   (W-value connectivity plots)
              Significant_Channel_Pairs.xlsx
              reshaped_coherence.mat
    """
    out = OUTPUT_DIR / "coherence_prepost"
    makedirs(out)
    print("=== STEP 2: Coherence Pre vs Post + Significant Pairs ===")

    coh = load_coherence_per_subject()   # each (12, 5, 32, 32)
    background = plt.imread(str(EEG_HEAD_IMG))

    W_all = {c: np.zeros((N_BANDS, N_CH, N_CH)) for c in CONDITIONS}
    p_all = {c: np.ones( (N_BANDS, N_CH, N_CH)) for c in CONDITIONS}

    for cond in CONDITIONS:
        pre_arr, post_arr = coh[cond]   # (12, 5, 32, 32)
        for b in tqdm(range(N_BANDS), desc=f'  {cond}'):
            for i in range(N_CH):
                for j in range(N_CH):
                    if i == j:
                        continue
                    W, p = signed_wilcoxon(pre_arr[:, b, i, j], post_arr[:, b, i, j])
                    p_all[cond][b, i, j] = p
                    W_all[cond][b, i, j] = W if p <= ALPHA else 0.0

        # Save Excel
        xlsx = out / f"Coh_results_{cond}.xlsx"
        with pd.ExcelWriter(str(xlsx)) as writer:
            for b, bn in enumerate(BAND_NAMES):
                pd.DataFrame(W_all[cond][b],
                             index=CHANNELS, columns=CHANNELS).to_excel(
                    writer, sheet_name=f'{bn}_W')
                pd.DataFrame(p_all[cond][b],
                             index=CHANNELS, columns=CHANNELS).to_excel(
                    writer, sheet_name=f'{bn}_p')
        print(f"  Saved: {xlsx}")

        # W-value head connectivity plots (one per band)
        for b, bn in enumerate(BAND_NAMES):
            _head_W(W_all[cond][b], p_all[cond][b], bn, cond,
                    out / f"W_head_{bn}_{cond}.png", background)
        print(f"  W-value head plots saved for {cond}")

    # Significant channel pairs (p < ALPHA, upper triangle only)
    sig_rows = []
    for cond in CONDITIONS:
        for b, bn in enumerate(BAND_NAMES):
            for i in range(N_CH):
                for j in range(i + 1, N_CH):
                    if p_all[cond][b, i, j] < ALPHA:
                        sig_rows.append({
                            'Condition': cond, 'Band': bn,
                            'Channel_1': CHANNELS[i], 'Channel_2': CHANNELS[j],
                            'W_value':   W_all[cond][b, i, j],
                            'p_value':   p_all[cond][b, i, j],
                        })
    sig_df = pd.DataFrame(sig_rows)
    sig_xlsx = out / "Significant_Channel_Pairs.xlsx"
    sig_df.to_excel(str(sig_xlsx), index=False)
    print(f"  Saved: {sig_xlsx}  ({len(sig_rows)} significant pairs at α={ALPHA})")

    # Save reshaped coherence for steps 6 & 7
    # Move subject axis to last: (12, 5, 32, 32) → (5, 32, 32, 12)
    def _mv(arr): return np.moveaxis(arr, 0, -1)
    sio.savemat(str(out / "reshaped_coherence.mat"), {
        'pre_photo':  _mv(coh['Photo'][0]),  'post_photo': _mv(coh['Photo'][1]),
        'pre_video':  _mv(coh['Video'][0]),  'post_video': _mv(coh['Video'][1]),
        'pre_ec':     _mv(coh['EC'][0]),     'post_ec':    _mv(coh['EC'][1]),
    })
    print(f"  Saved: {out}/reshaped_coherence.mat")
    print("Step 2 complete.\n")


# ============================================================
# STEP 4 — MSE × Memory accuracy
# ============================================================

def step4_mse_accuracy():
    """
    Spearman + permutation: (Post – Pre) MSE × Post memory accuracy.
    Both photo and video cue conditions.

    Input : MSE_ACCURACY_MAT  (12 subjects, no deletion needed)
            ACCURACY_XLSX     (12 subjects)
    Output: output/mse_accuracy/
              correlation_{cue}.mat
              {cue}_{metric}.png   (heatmap: 20 scale bins × 32 channels)
              Significant_MSE_Accuracy.xlsx
    """
    out = OUTPUT_DIR / "mse_accuracy"
    makedirs(out)
    print("=== STEP 4: MSE × Memory Accuracy ===")

    data    = sio.loadmat(str(MSE_ACCURACY_MAT))['reshaped_data']
    acc_df  = pd.read_excel(str(ACCURACY_XLSX))
    cmap    = cmap_spearman()
    xtick   = [f"{i}-{i+4}" for i in range(1, 101, 5)]   # 20 bin labels
    sig_rows = []

    # Post – Pre MSE difference averaged to 20 bins
    diff_photo = average_mse_5scales(data[0, 1] - data[0, 0])   # (12, 20, 32)
    diff_video = average_mse_5scales(data[0, 3] - data[0, 2])

    metric_map = {
        'Photo': [
            ('Recognized', 'Post_Photo_Recognized (Recognized/All)'),
            ('Accuracy',   'Post_Photo_Accuracy (Correct/Recognized)'),
            ('Correct_RT', 'Post_Photo_CorrectRT (ms)'),
        ],
        'Video': [
            ('Recognized', 'Post_Video_Recognized (Recognized/All)'),
            ('Accuracy',   'Post_Video_Accuracy (Correct/Recognized)'),
            ('Correct_RT', 'Post_Video_CorrectRT (ms)'),
        ],
    }

    for cue, diff in [('Photo', diff_photo), ('Video', diff_video)]:
        n_subj, n_bins, n_ch = diff.shape   # 12, 20, 32
        r_arr = np.zeros((n_bins, n_ch, 3))
        p_arr = np.ones( (n_bins, n_ch, 3))

        for m_idx, (m_label, m_col) in enumerate(metric_map[cue]):
            y = acc_df[m_col].values.astype(float)
            if np.isnan(y).any():
                print(f"  WARNING: NaN in {m_col}, skipping")
                continue

            for bi in range(n_bins):
                X = diff[:, bi, :]         # (12, 32)
                rho, pval = spearman_perm_batch(X, y)
                r_arr[bi, :, m_idx] = np.where(pval <= ALPHA, rho, 0.0)
                p_arr[bi, :, m_idx] = pval

            # Heatmap
            _heatmap_spearman(
                r_arr[:, :, m_idx], p_arr[:, :, m_idx],
                title=f'{cue} – {m_label}',
                out_path=out / f"{cue}_{m_label}.png",
                xtick_labels=xtick, y_labels=CHANNELS, cmap=cmap,
            )

            # Collect significant results
            for bi in range(n_bins):
                for ch in range(n_ch):
                    if p_arr[bi, ch, m_idx] < ALPHA and r_arr[bi, ch, m_idx] != 0:
                        sig_rows.append({
                            'Cue': cue, 'Metric': m_label,
                            'Channel': CHANNELS[ch], 'Scale_bin': xtick[bi],
                            'rho': r_arr[bi, ch, m_idx],
                            'p_value': p_arr[bi, ch, m_idx],
                        })

        sio.savemat(str(out / f"correlation_{cue.lower()}.mat"),
                    {f'r_{cue}': r_arr, f'p_{cue}': p_arr})
        print(f"  {cue} done.")

    pd.DataFrame(sig_rows).to_excel(str(out / "Significant_MSE_Accuracy.xlsx"), index=False)
    print("Step 4 complete.\n")


# ============================================================
# STEP 5 — MSE × Dance quality
#   5a: baseline (PRE MSE vs dance improvement)
#   5b: difference (POST–PRE MSE vs dance improvement)
#   5c: combined paired heatmap
# ============================================================

def _run_mse_dance_corr(mse_arr: np.ndarray, dance_scores: np.ndarray):
    """
    Spearman + permutation for (20 bins × 32 channels × 5 dimensions).
    mse_arr    : (N_subj, 20, 32)
    dance_scores: (N_subj, 5)
    Returns r (20, 32, 5), p (20, 32, 5).
    """
    n_subj, n_bins, n_ch = mse_arr.shape
    n_dim = dance_scores.shape[1]
    r_all = np.zeros((n_bins, n_ch, n_dim))
    p_all = np.ones( (n_bins, n_ch, n_dim))

    for d in range(n_dim):
        y = dance_scores[:, d]
        for bi in range(n_bins):
            X = mse_arr[:, bi, :]    # (N_subj, 32)
            rho, pval = spearman_perm_batch(X, y)
            r_all[bi, :, d] = np.where(pval <= ALPHA, rho, 0.0)
            p_all[bi, :, d] = pval

    return r_all, p_all


def step5_mse_dance():
    """
    MSE × Dance quality correlations.

    5a baseline: PRE MSE (averaged 20 bins) × dance improvement (W15-W4)
    5b diff    : (POST–PRE) MSE × dance improvement (W15-W4)
    5c combined: paired heatmap (baseline | diff), grouped into 10 macro-bins

    Input : MSE_DANCE_MAT    (12 subjects; subject idx 1 removed → N=11)
            DANCE_QUAL_XLSX  (11 subjects)
    Output: output/mse_dance/
              MSE_dance_baseline.mat, MSE_dance_diff.mat
              baseline_{cond}_{dim}.png, diff_{cond}_{dim}.png
              combined_{cond}_{dim}_paired.png
              Significant_MSE_Dance_{baseline|diff}.xlsx
    """
    out = OUTPUT_DIR / "mse_dance"
    makedirs(out)
    print("=== STEP 5: MSE × Dance Quality ===")

    data  = sio.loadmat(str(MSE_DANCE_MAT))['reshaped_data']
    dance = pd.read_excel(str(DANCE_QUAL_XLSX))

    diff_cols  = ['A_w15-w4', 'B_w15-w4', 'C_w15-w4', 'D_w15-w4', 'E_w15-w4']
    dim_labels = [
        'Movement_Seq_Memory', 'Rhythm', 'Eye_Contact', 'Time', 'Space',
    ]
    dance_scores = dance[diff_cols].values.astype(float)   # (11, 5)

    cmap_base = cmap_spearman()
    cmap_diff = cmap_blue_white_red()
    xtick20   = [f"{i}-{i+4}" for i in range(1, 101, 5)]

    # Prepare: delete subject at index DANCE_SUBJ_DEL_IDX from each condition
    def _prep(idx):
        arr = np.delete(data[0, idx], DANCE_SUBJ_DEL_IDX, axis=0)  # (11, 100, 32)
        return average_mse_5scales(arr)                               # (11, 20, 32)

    baseline_r = {}   # cond → (20, 32, 5)
    baseline_p = {}
    diff_r     = {}
    diff_p     = {}

    for c_idx, cond in enumerate(CONDITIONS):
        pre_avg  = _prep(2 * c_idx)
        post_avg = _prep(2 * c_idx + 1)
        diff_avg = post_avg - pre_avg   # post – pre difference, then already averaged

        r_b, p_b = _run_mse_dance_corr(pre_avg,  dance_scores)
        r_d, p_d = _run_mse_dance_corr(diff_avg, dance_scores)
        baseline_r[cond] = r_b;  baseline_p[cond] = p_b
        diff_r[cond]     = r_d;  diff_p[cond]     = p_d

        for d_idx, dim in enumerate(dim_labels):
            # 5a heatmap
            _heatmap_spearman(
                r_b[:, :, d_idx], p_b[:, :, d_idx],
                title=f'Baseline – {cond} – {dim.replace("_", " ")}',
                out_path=out / f"baseline_{cond}_{dim}.png",
                xtick_labels=xtick20, y_labels=CHANNELS, cmap=cmap_base,
            )
            # 5b heatmap
            _heatmap_spearman(
                r_d[:, :, d_idx], p_d[:, :, d_idx],
                title=f'Diff (Post–Pre) – {cond} – {dim.replace("_", " ")}',
                out_path=out / f"diff_{cond}_{dim}.png",
                xtick_labels=xtick20, y_labels=CHANNELS, cmap=cmap_diff,
            )

        print(f"  {cond} done.")

    # 5c — Combined paired heatmap (10 macro-bins: each covers 2 of the 20 bins)
    print("  Generating combined paired heatmaps...")
    _combined_mse_dance_heatmap(baseline_r, baseline_p, diff_r, diff_p,
                                dim_labels, out)

    # Save .mat
    sio.savemat(str(out / "MSE_dance_baseline.mat"),
                {f'r_{c}': baseline_r[c] for c in CONDITIONS} |
                {f'p_{c}': baseline_p[c] for c in CONDITIONS})
    sio.savemat(str(out / "MSE_dance_diff.mat"),
                {f'r_{c}': diff_r[c]     for c in CONDITIONS} |
                {f'p_{c}': diff_p[c]     for c in CONDITIONS})

    # Significant results tables
    def _sig_table(r_dict, p_dict, label):
        rows = []
        for cond in CONDITIONS:
            r, p = r_dict[cond], p_dict[cond]
            for bi in range(r.shape[0]):
                for ch in range(r.shape[1]):
                    for d, dim in enumerate(dim_labels):
                        if p[bi, ch, d] < ALPHA and r[bi, ch, d] != 0:
                            rows.append({
                                'Condition': cond, 'Dimension': dim,
                                'Channel': CHANNELS[ch], 'Scale_bin': xtick20[bi],
                                'rho': r[bi, ch, d], 'p_value': p[bi, ch, d],
                            })
        pd.DataFrame(rows).to_excel(str(out / f"Significant_MSE_Dance_{label}.xlsx"), index=False)

    _sig_table(baseline_r, baseline_p, 'baseline')
    _sig_table(diff_r,     diff_p,     'diff')
    print("Step 5 complete.\n")


def _combined_mse_dance_heatmap(r_base, p_base, r_diff, p_diff,
                                dim_labels, out_dir):
    """
    Paired heatmap (10 macro-bins × 32 channels):
      Left cell  = baseline correlation  (red=pos, blue=neg, grey=n.s.)
      Right cell = diff correlation      (orange=pos, green=neg, grey=n.s.)
    """
    conditions_for_combined = ['Photo', 'Video']   # EC usually not shown in paper

    for cond in conditions_for_combined:
        for d_idx, dim in enumerate(dim_labels):
            rb = r_base[cond][:, :, d_idx]   # (20, 32)
            pb = p_base[cond][:, :, d_idx]
            rd = r_diff[cond][:, :, d_idx]
            pd_ = p_diff[cond][:, :, d_idx]

            n_bins   = 20
            n_groups = n_bins // 2   # = 10 macro-bins
            scale_labels = [f"{i*10+1}-{(i+1)*10}" for i in range(n_groups)]

            fig, ax = plt.subplots(figsize=(14, 9), facecolor='white')
            ax.set_facecolor('white')
            ax.set_position([0.1, 0.1, 0.85, 0.85])

            for ch in range(N_CH):
                for g in range(n_groups):
                    # Baseline cell (left)
                    pv_b = pb[2*g : 2*g+2, ch]
                    rv_b = rb[2*g : 2*g+2, ch]
                    col_b = ('lightgray' if not np.any(pv_b < ALPHA)
                             else ('red' if rv_b[np.argmin(pv_b)] > 0 else 'blue'))
                    ax.add_patch(Rectangle((2*g, ch), 1, 1, color=col_b, linewidth=0))

                    # Diff cell (right)
                    pv_d = pd_[2*g : 2*g+2, ch]
                    rv_d = rd[2*g : 2*g+2, ch]
                    col_d = ('lightgray' if not np.any(pv_d < ALPHA)
                             else ('orange' if rv_d[np.argmin(pv_d)] > 0 else 'limegreen'))
                    ax.add_patch(Rectangle((2*g+1, ch), 1, 1, color=col_d, linewidth=0))

            for y in range(N_CH + 1):
                ax.hlines(y, 0, n_groups * 2, color='black', linewidth=0.5)
            for x in range(0, n_groups * 2 + 1, 2):
                ax.vlines(x, 0, N_CH, color='black', linewidth=0.5)

            ax.set_xticks([2*g + 1 for g in range(n_groups)])
            ax.set_xticklabels(scale_labels, fontsize=10)
            ax.set_yticks([i + 0.5 for i in range(N_CH)])
            ax.set_yticklabels(CHANNELS, fontsize=8)
            ax.set_xlim(0, n_groups * 2); ax.set_ylim(N_CH, 0)
            ax.set_xlabel('MSE Scale (grouped)', fontsize=12)
            ax.set_ylabel('EEG Channel', fontsize=12)
            ax.set_title(
                f'{cond} – {dim.replace("_", " ")}\n'
                r'$\bf{Left}$=Baseline(PRE)  '
                r'$\bf{Right}$=Diff(Post–Pre)   '
                'Red/Orange=positive, Blue/Green=negative',
                fontsize=11, pad=8,
            )
            plt.tight_layout()
            fig.savefig(str(out_dir / f"combined_{cond}_{dim}_paired.png"),
                        bbox_inches='tight', dpi=200)
            plt.close(fig)


# ============================================================
# STEP 6 — Coherence × Memory accuracy
# ============================================================

def step6_coherence_accuracy():
    """
    Spearman + permutation: (Post – Pre) coherence × Post memory accuracy.
    Only significant channel pairs (from step 2) are tested and plotted.

    Input : output/coherence_prepost/reshaped_coherence.mat
            output/coherence_prepost/Significant_Channel_Pairs.xlsx
            ACCURACY_XLSX
    Output: output/coherence_accuracy/
              coherence_accuracy_results.mat
              {band}_{metric}_{cue}.png   (head plot, one per band!)
              Significant_Coherence_Accuracy.xlsx
    """
    coh_mat  = OUTPUT_DIR / "coherence_prepost" / "reshaped_coherence.mat"
    sig_xlsx = OUTPUT_DIR / "coherence_prepost" / "Significant_Channel_Pairs.xlsx"
    out      = OUTPUT_DIR / "coherence_accuracy"
    makedirs(out)
    print("=== STEP 6: Coherence × Memory Accuracy ===")

    d        = sio.loadmat(str(coh_mat))
    sig_pairs = load_sig_pairs(sig_xlsx)
    acc_df   = pd.read_excel(str(ACCURACY_XLSX))
    background = plt.imread(str(EEG_HEAD_IMG))

    # Post – Pre coherence differences shape (5, 32, 32, 12)
    diff_photo = d['post_photo'] - d['pre_photo']
    diff_video = d['post_video'] - d['pre_video']

    metric_map = {
        'Photo': [
            ('Recognized', 'Post_Photo_Recognized (Recognized/All)'),
            ('Accuracy',   'Post_Photo_Accuracy (Correct/Recognized)'),
            ('Correct_RT', 'Post_Photo_CorrectRT (ms)'),
        ],
        'Video': [
            ('Recognized', 'Post_Video_Recognized (Recognized/All)'),
            ('Accuracy',   'Post_Video_Accuracy (Correct/Recognized)'),
            ('Correct_RT', 'Post_Video_CorrectRT (ms)'),
        ],
    }

    # results: (3 metrics, 5 bands, 32, 32, 2 cues)
    r_out = np.full((3, N_BANDS, N_CH, N_CH, 2), np.nan)
    p_out = np.full((3, N_BANDS, N_CH, N_CH, 2), np.nan)
    sig_rows = []

    for cue_idx, (cue, diff) in enumerate([('Photo', diff_photo), ('Video', diff_video)]):
        for m_idx, (m_label, m_col) in enumerate(metric_map[cue]):
            y = acc_df[m_col].values.astype(float)
            if np.isnan(y).any():
                continue

            for b in tqdm(range(N_BANDS), desc=f'  {cue} {m_label}'):
                bn = BAND_NAMES[b]
                for i in range(N_CH):
                    for j in range(N_CH):
                        if i == j:
                            continue
                        if (bn, cue, CHANNELS[i], CHANNELS[j]) not in sig_pairs:
                            continue
                        x = diff[b, i, j, :]    # (12,)
                        if np.all(x == x[0]) or np.isnan(x).any():
                            continue
                        rho, pval = spearman_perm_batch(x.reshape(1, -1).T,
                                                        y.reshape(-1, 1))
                        # spearman_perm_batch with 1 feature → scalar results
                        rho  = float(rho[0])
                        pval = float(pval[0])
                        r_out[m_idx, b, i, j, cue_idx] = rho  if pval <= ALPHA else 0.0
                        p_out[m_idx, b, i, j, cue_idx] = pval
                        if pval <= ALPHA:
                            sig_rows.append({
                                'Cue': cue, 'Metric': m_label, 'Band': bn,
                                'Channel_1': CHANNELS[i], 'Channel_2': CHANNELS[j],
                                'rho': rho, 'p_value': pval,
                            })

                # Head plot for this band × metric × cue  (INSIDE the for-b loop)
                r_mat = r_out[m_idx, b, :, :, cue_idx]
                r_mat_plot = np.where(np.isnan(r_mat), 0, r_mat)
                _head_connectivity(
                    r_mat_plot, sig_pairs, bn, cue,
                    title=f'{bn.capitalize()} – {m_label} – {cue}',
                    out_path=out / f"{bn}_{m_label}_{cue}.png",
                    background=background,
                )

    sio.savemat(str(out / "coherence_accuracy_results.mat"),
                {'r_values': r_out, 'p_values': p_out})
    pd.DataFrame(sig_rows).to_excel(str(out / "Significant_Coherence_Accuracy.xlsx"), index=False)
    print(f"  Significant pairs: {len(sig_rows)}")
    print("Step 6 complete.\n")


# ============================================================
# STEP 7 — Coherence × Dance quality
# ============================================================

def step7_coherence_dance():
    """
    Spearman + permutation: (Post – Pre) coherence × dance improvement (W15-W4).
    Subject at index DANCE_SUBJ_DEL_IDX removed → N=11.

    Input : output/coherence_prepost/reshaped_coherence.mat
            output/coherence_prepost/Significant_Channel_Pairs.xlsx
            DANCE_QUAL_XLSX
    Output: output/coherence_dance/
              coherence_dance_results.mat
              {band}_{dim}_{cond}.png   (head plot, one per band!)
              Significant_Coherence_Dance.xlsx
    """
    coh_mat  = OUTPUT_DIR / "coherence_prepost" / "reshaped_coherence.mat"
    sig_xlsx = OUTPUT_DIR / "coherence_prepost" / "Significant_Channel_Pairs.xlsx"
    out      = OUTPUT_DIR / "coherence_dance"
    makedirs(out)
    print("=== STEP 7: Coherence × Dance Quality ===")

    d         = sio.loadmat(str(coh_mat))
    sig_pairs = load_sig_pairs(sig_xlsx)
    dance     = pd.read_excel(str(DANCE_QUAL_XLSX))
    background = plt.imread(str(EEG_HEAD_IMG))

    diff_cols  = ['A_w15-w4', 'B_w15-w4', 'C_w15-w4', 'D_w15-w4', 'E_w15-w4']
    dim_labels = [
        'Movement_Seq_Memory', 'Rhythm', 'Eye_Contact', 'Time', 'Space',
    ]
    dance_scores = dance[diff_cols].values.astype(float)   # (11, 5)

    # Remove subject idx 1 from coherence arrays: (5,32,32,12) → (5,32,32,11)
    cond_data = {
        'Photo': np.delete(d['post_photo'], DANCE_SUBJ_DEL_IDX, axis=3) -
                 np.delete(d['pre_photo'],  DANCE_SUBJ_DEL_IDX, axis=3),
        'Video': np.delete(d['post_video'], DANCE_SUBJ_DEL_IDX, axis=3) -
                 np.delete(d['pre_video'],  DANCE_SUBJ_DEL_IDX, axis=3),
        'EC':    np.delete(d['post_ec'],    DANCE_SUBJ_DEL_IDX, axis=3) -
                 np.delete(d['pre_ec'],     DANCE_SUBJ_DEL_IDX, axis=3),
    }

    # results: (5 dims, 5 bands, 32, 32, 3 conds)
    r_out = np.full((5, N_BANDS, N_CH, N_CH, 3), np.nan)
    p_out = np.full((5, N_BANDS, N_CH, N_CH, 3), np.nan)
    sig_rows = []

    for c_idx, cond in enumerate(CONDITIONS):
        diff = cond_data[cond]   # (5, 32, 32, 11)

        for d_idx, dim in enumerate(dim_labels):
            y = dance_scores[:, d_idx]   # (11,)

            for b in tqdm(range(N_BANDS), desc=f'  {cond} {dim}'):
                bn = BAND_NAMES[b]
                for i in range(N_CH):
                    for j in range(N_CH):
                        if i == j:
                            continue
                        if (bn, cond, CHANNELS[i], CHANNELS[j]) not in sig_pairs:
                            continue
                        x = diff[b, i, j, :]   # (11,)
                        if np.all(x == x[0]) or np.isnan(x).any():
                            continue
                        rho, pval = spearman_perm_batch(x.reshape(-1, 1), y)
                        rho  = float(rho[0])
                        pval = float(pval[0])
                        r_out[d_idx, b, i, j, c_idx] = rho  if pval <= ALPHA else 0.0
                        p_out[d_idx, b, i, j, c_idx] = pval
                        if pval <= ALPHA:
                            sig_rows.append({
                                'Condition': cond, 'Dimension': dim, 'Band': bn,
                                'Channel_1': CHANNELS[i], 'Channel_2': CHANNELS[j],
                                'rho': rho, 'p_value': pval,
                            })

                # Head plot for this band × dim × cond  (INSIDE the for-b loop)
                r_mat = r_out[d_idx, b, :, :, c_idx]
                r_mat_plot = np.where(np.isnan(r_mat), 0, r_mat)
                _head_connectivity(
                    r_mat_plot, sig_pairs, bn, cond,
                    title=f'{bn.capitalize()} – {dim.replace("_"," ")} – {cond}',
                    out_path=out / f"{bn}_{dim}_{cond}.png",
                    background=background,
                )

        print(f"  {cond} done.")

    sio.savemat(str(out / "coherence_dance_results.mat"),
                {'r_values': r_out, 'p_values': p_out})
    pd.DataFrame(sig_rows).to_excel(str(out / "Significant_Coherence_Dance.xlsx"), index=False)
    print(f"  Significant pairs: {len(sig_rows)}")
    print("Step 7 complete.\n")


# ============================================================
# SCATTER PLOT HELPER (for paper figures — call manually)
# ============================================================

def plot_scatter_pair(x_photo, y, x_video, title, xlabel, ylabel, out_path,
                      label_photo='Photo', label_video='Video'):
    """
    Scatter plot with regression lines for two conditions (Photo vs Video).
    Solid line + filled dots = significant; dashed + open dots = not significant.

    Parameters
    ----------
    x_photo, x_video : array-like, shape (N,)  — EEG feature values per subject
    y                : array-like, shape (N,)  — behavioural score
    """
    import seaborn as sns
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.regplot(x=list(x_photo), y=list(y), ax=ax, color='steelblue', label=label_photo,
                scatter_kws={'s': 50},
                line_kws={'linewidth': 2})
    sns.regplot(x=list(x_video), y=list(y), ax=ax, color='tomato', label=label_video,
                scatter_kws={'s': 50, 'facecolors': 'none', 'edgecolors': 'tomato'}, ci=None,
                line_kws={'linewidth': 2, 'linestyle': '--'})
    ax.set_title(title, fontsize=13)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(linestyle='--', alpha=0.4)
    plt.tight_layout()
    fig.savefig(str(out_path), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"  Scatter saved: {out_path}")


# ============================================================
# MAIN
# ============================================================

STEP_FNS = {
    '0': step0_box_plots,
    '1': step1_mse_prepost,
    '2': step2_coherence_prepost,
    '4': step4_mse_accuracy,
    '5': step5_mse_dance,
    '6': step6_coherence_accuracy,
    '7': step7_coherence_dance,
}


def main():
    parser = argparse.ArgumentParser(description='EEG Analysis Pipeline')
    parser.add_argument('--step', type=str, default='all',
                        help='Step to run: 0,1,2,4,5,6,7 or "all"')
    args = parser.parse_args()

    makedirs(OUTPUT_DIR)
    print(f"Output directory: {OUTPUT_DIR}")

    t0 = time.time()

    if args.step == 'all':
        for fn in STEP_FNS.values():
            fn()
    elif args.step in STEP_FNS:
        STEP_FNS[args.step]()
    else:
        print(f"Unknown step '{args.step}'. Choose from: {list(STEP_FNS.keys())} or 'all'")
        sys.exit(1)

    elapsed = time.time() - t0
    print(f"\n{'='*55}")
    print(f"Done in {elapsed/60:.1f} min.  Results → {OUTPUT_DIR}")


if __name__ == '__main__':
    main()
