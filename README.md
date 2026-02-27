# Social Dance Intervention — EEG Analysis Pipeline

This project analyses EEG data from a 16-week social dance intervention study (N=12 older adults).
The goal is to quantify how folk dance training changes neural complexity (MSE) and functional
connectivity (coherence), and how those neural changes relate to memory retrieval performance and
dance movement quality.

---

## Experiment Overview

| Phase | Content |
|---|---|
| **Intervention** | 16-week social folk dance program (12 dances, weekly sessions) |
| **EEG sessions** | Pre-intervention (Week 1) and Post-intervention (Week 16) |
| **Resting state** | Eyes-closed (EC), 3 minutes |
| **Event-related** | Photo-cue trials (40) and Video-cue trials (40), 6-second retrieval epochs |
| **EEG system** | 32-channel actiCAP (Brain Products), 10-20 layout, 1000 Hz → downsampled 500 Hz |
| **Reference** | Average of left + right mastoids |

### Memory Retrieval Trial Structure
```
[2 s fixation] → [6 s cue (Photo or Video)] → [5 s recognition response] → [5 s identification]
```
Analysis epoch = **the 6-second memory retrieval period**.

### Participants
- 15 participant slots in raw data; 12 valid subjects used.
- Excluded: participants **5, 6, 8** (bad EEG data).
- For **dance quality correlations only**: participant **2** is additionally excluded (N=11), because their dance scoring data is missing.

---

## Data Pipeline Overview

```
MATLAB (Brainstorm + EEGLab)
 ├─ Raw .eeg → re-reference, downsample 500 Hz, bandpass 1–50 Hz, ASR artifact removal
 ├─ Segment: 6-second epochs (40 per condition) for MSE; 2-second epochs for coherence
 ├─ ICA artifact removal
 ├─ MSE computation → All_mse.mat / Reshaped_All_msentropy.mat   ← NOT in Python
 └─ FFT + mscohere → FFT_Coh_result_EC.mat / FFT_Coh_result_Photo_video.mat  ← NOT in Python

Python (this repo — eeg_analysis_pipeline.py)
 ├─ Step 0:  Box plots — dance quality Pre vs Post (behavioral data)
 ├─ Step 1:  MSE Pre vs Post  (Wilcoxon signed-rank + W-heatmaps)
 ├─ Step 2:  Coherence Pre vs Post  (Wilcoxon signed-rank + W-head plots
 │           + extract significant channel pairs → reshaped_coherence.mat)
 ├─ Step 4:  MSE × Memory accuracy  (Spearman + permutation)
 ├─ Step 5a: MSE × Dance quality — baseline (PRE MSE, N=11)
 ├─ Step 5b: MSE × Dance quality — difference (POST−PRE MSE, N=11)
 ├─ Step 5c: Combined paired heatmap (baseline + diff side-by-side)
 ├─ Step 6:  Coherence × Memory accuracy  (Spearman + permutation)
 └─ Step 7:  Coherence × Dance quality  (Spearman + permutation)
```

---

## Key Input Files

| File | Content | Created by |
|---|---|---|
| `pure_MSE_correlation/Reshaped_All_msentropy.mat` | MSE data, shape `(1,6)`, each cell `(N_subj, 100_scales, 32_ch)`. Index order: Photo_pre, Photo_post, Video_pre, Video_post, EC_pre, EC_post | MATLAB |
| `Coherence_accuracy_correlation/FFT_Coh_result_EC.mat` | Eyes-closed coherence, `Cxy_pre_all`/`Cxy_post_all` shape `(15,1)` | MATLAB |
| `Coherence_accuracy_correlation/FFT_Coh_result_Photo_video.mat` | Photo/Video coherence, shape `(15,2)` (col 0=Photo, col 1=Video) | MATLAB |
| `MSE_accuracy_correlation/Dance_accuracy_median.xlsx` | Memory retrieval performance: Recognized%, Accuracy%, Correct RT (ms) × Photo/Video × 12 subjects | Manual |
| `MSE_dance_correlation/Dance_quality_median.xlsx` | Dance quality: 5 dimensions (A–E) at W4 and W15 × 11 subjects | Manual |
| `coherence/EEG_head.png` | EEG head background image for connectivity plots | External |

### Coherence .mat structure (nested MATLAB cell arrays)
```
data['Cxy_pre_all']  →  shape (15, 1 or 2)   # subjects × conditions
  └─ cell[subj, cond]  →  shape (1, 5)        # 5 frequency bands
       └─ band[0, b]   →  shape (32, 32)      # channel × channel, each element is 1D array of length 40 (epochs)
```

---

## EEG Analysis Parameters

| Parameter | Value |
|---|---|
| **Frequency bands** | Delta 1–4 Hz, Theta 4–7 Hz, Alpha 7–13 Hz, Beta 13–30 Hz, Gamma 30–50 Hz |
| **MSE parameters** | τ = 1–100, m = 2, r = 0.2, N = 3000 points (6 s × 500 Hz) |
| **Coherence window** | Welch, 3500 points, overlap 128, Hamming window |
| **Significance threshold** | α = 0.01 (two-tailed, Wilcoxon and Spearman) |
| **Permutation tests** | 1000 permutations for correlation tests |
| **MSE scale averaging** | Every 5 consecutive scales averaged → 20 scale bins for correlation |

### Electrode Networks
| Network | Channels |
|---|---|
| Frontal (Executive) | Fp1, Fp2, F7, F3, Fz, F4, F8 |
| Motor & Premotor | FC5, FC1, FC2, FC6, C3, Cz, C4 |
| Temporal-Parietal (Multi-sensory) | FT9, FT10, T7, T8, TP9, TP10, CP5, CP6 |
| Parietal (Somatosensory) | CP1, CP2, P7, P3, Pz, P4, P8 |
| Occipital (Visual) | O1, Oz, O2 |

---

## How to Run

### Python analysis pipeline

#### 1. Install dependencies
```bash
pip install numpy scipy pandas matplotlib seaborn tqdm openpyxl
```

#### 2. Configure paths
Open `eeg_analysis_pipeline.py` and set `BASE_DIR` (line ~71) to the root of this project folder.

#### 3. Run the full pipeline
```bash
python eeg_analysis_pipeline.py
```

To run a single step (useful for re-running one analysis without waiting for all):
```bash
python eeg_analysis_pipeline.py --step 1   # Step 1 only
python eeg_analysis_pipeline.py --step 5   # Step 5 only
# Valid step numbers: 0, 1, 2, 4, 5, 6, 7
```

All outputs go to `<BASE_DIR>/output/`.

#### 4. Outputs
```
output/
 ├─ box_plots/
 │    └─ Dance_quality_W4_vs_W15.png      # Step 0: pre/post dance quality box plots
 ├─ mse_prepost/                          # Step 1
 │    ├─ Photo_results.xlsx               # W-values, p-values per scale×channel
 │    ├─ Video_results.xlsx
 │    ├─ EC_results.xlsx
 │    ├─ Photo_W_heatmap.png
 │    ├─ Video_W_heatmap.png
 │    └─ EC_W_heatmap.png
 ├─ coherence_prepost/                    # Step 2
 │    ├─ Coh_results_Photo.xlsx           # W-stats and p-values per band×ch-pair
 │    ├─ Coh_results_Video.xlsx
 │    ├─ Coh_results_EC.xlsx
 │    ├─ W_head_Photo_<band>.png          # W-value connectivity head plots
 │    ├─ Significant_Channel_Pairs.xlsx
 │    └─ reshaped_coherence.mat           # averaged, filtered, stacked for Steps 6/7
 ├─ mse_accuracy/                         # Step 4
 │    ├─ correlation_photo.mat
 │    ├─ correlation_video.mat
 │    ├─ Photo_Recognized_heatmap.png     # 6 heatmaps: 2 cues × 3 accuracy metrics
 │    └─ Significant_MSE_Accuracy.xlsx
 ├─ mse_dance/                            # Step 5
 │    ├─ correlation_dance_baseline.mat   # Step 5a: PRE MSE × dance quality (N=11)
 │    ├─ correlation_dance_diff.mat       # Step 5b: (POST−PRE) MSE × dance quality
 │    ├─ <Cond>_<Aspect>_baseline_heatmap.png   # 15 heatmaps per sub-step
 │    ├─ <Cond>_<Aspect>_diff_heatmap.png
 │    ├─ <Cond>_<Aspect>_paired_heatmap.png     # Step 5c: combined baseline+diff
 │    └─ Significant_MSE_Dance.xlsx
 ├─ coherence_accuracy/                   # Step 6
 │    ├─ coherence_accuracy_results.mat
 │    ├─ <Cond>_<Band>_<Metric>_head.png  # connectivity head plots per band
 │    └─ Significant_Coherence_Accuracy.xlsx
 └─ coherence_dance/                      # Step 7
      ├─ coherence_dance_results.mat
      ├─ <Cond>_<Band>_<Aspect>_head.png  # connectivity head plots per band
      └─ Significant_Coherence_Dance.xlsx
```

---

### MATLAB coherence computation (one-time setup)

The two coherence `.mat` files consumed by the Python pipeline were originally produced
by MATLAB scripts in `Old_bad_code(code_for_FFT_and_coherence)/`.  A cleaned-up,
documented replacement is provided at the project root:

```
eeg_coherence_compute.m   ← clean replacement for main_code_for_coheremce.m
                                                  + coherence_20220522.m
```

**To re-run coherence computation from raw EEG data:**
1. Open `eeg_coherence_compute.m` in MATLAB.
2. Edit the three paths in the `CONFIGURATION` section (`EEGLAB_PATH`, `DATA_ROOT`, `OUTPUT_DIR`).
3. Run the script (`F5` or `run('eeg_coherence_compute.m')`).
4. Two files are written to `OUTPUT_DIR`:
   - `FFT_Coh_result_EC.mat`
   - `FFT_Coh_result_Photo_video.mat`

You only need to do this if you change preprocessing or add subjects.
The `.mat` files already in the repository are the ones used for all published analyses.

---

## Original File Structure (Legacy)

The original messy workspace — kept intact, **do not modify**:

```
dance/
 ├─ README.md                          ← this file
 ├─ eeg_analysis_pipeline.py           ← NEW consolidated Python pipeline
 ├─ eeg_coherence_compute.m            ← NEW clean MATLAB coherence script
 │
 ├─ All_mse.mat / All-mse.mat          ← raw MSE from MATLAB (input)
 ├─ pure_MSE_correlation/              ← MSE Wilcoxon test + heatmap (old scripts)
 ├─ MSE_accuracy_correlation/          ← MSE × memory accuracy (old scripts)
 ├─ MSE_dance_correlation/             ← MSE × dance quality (old scripts)
 │
 ├─ coherence/                         ← Coherence Wilcoxon test + W-value head plots
 ├─ Coherence_accuracy_correlation/    ← Coherence × memory accuracy (old scripts)
 ├─ Coherence_dance_correlation/       ← Coherence × dance quality (old scripts)
 ├─ PRE_Coherence_accuracy_correlation/  ← Baseline (PRE only) coherence-accuracy
 ├─ PRE_MSE_accuracy_correlation/      ← Baseline (PRE only) MSE-accuracy
 │
 ├─ Old_bad_code(code_for_FFT_and_coherence)/  ← Archived old MATLAB scripts
 └─ final version of all stuff/        ← Old visualization helpers
```

---

## Statistical Methods

### Pre vs Post comparison: Wilcoxon Signed-Rank Test
- Used for all Pre vs Post comparisons (MSE and coherence) given small N.
- Reports W-statistic (signed, indicating direction) and p-value.
- Zero is set in the output matrix for non-significant results.

### Correlation: Spearman + Permutation Test
- Spearman ρ used (non-parametric, robust to small N).
- Significance confirmed by permutation test (1000 permutations, shuffle dependent variable).
- p-value = (number of |ρ_perm| ≥ |ρ_obs| + 1) / (1001).
- Only pairs with p < 0.01 are plotted/exported.

### MSE Analysis
- **Fine scales (1–40)**: local neural processing, information capacity.
- **Coarse scales (>40)**: long-range functional integration.
- For correlation: scales 1–100 averaged in groups of 5 → 20 bins.
- Outlier removal (per-epoch): exclude trials where SE exceeds 1.5×IQR at more than 5% of scales.

### Coherence Analysis
- Magnitude-squared coherence (MSC) per frequency band, per electrode pair.
- Averaged across epochs per subject.
- For correlations: only channel pairs that showed significant Pre vs Post change (p<0.01) are used.

---

## Known Issues in Original Code

1. **Participant exclusion inconsistency**: Coherence tests use N=12; dance quality correlations use N=11 (an additional participant excluded). This is intentional but not documented in the original scripts.
2. **Duplicate data files**: `FFT_Coh_result_pre.mat` in `coherence/` and `FFT_Coh_result_Photo_video.mat` in subdirectories contain the same coherence data under different filenames.
3. **Hard-coded Windows paths**: All original scripts use `C:\Users\micha\...` absolute paths. The new `eeg_analysis_pipeline.py` fixes this with a configurable `BASE_DIR`.
4. **Missing import**: `signrank_based_coherence_permutation_test.py` references `combinations` from itertools without importing it.
5. **Alpha inconsistency**: Some scripts use α=0.05 for filtering while reporting α=0.01 threshold; the methodology specifies α=0.01. The new script uses α=0.01 throughout.
