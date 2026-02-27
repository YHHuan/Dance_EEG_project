import os
import numpy as np
import scipy.io as sio
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

# File paths and loading data
file_path = r'C:\Users\micha\Downloads\my_research\dance\coherence'
data_pre = sio.loadmat(f'{file_path}\\FFT_Coh_result_pre.mat')
data_ec = sio.loadmat(f'{file_path}\\FFT_Coh_result_EC.mat')

# Parameters
conditions = {"Photo": 0, "Video": 1, "EC": "EC"}
no_range = [1, 2, 3, 4, 7, 9, 10, 11, 12, 13, 14, 15]
band_names = ["delta", "theta", "alpha", "beta", "gamma"]
channel_count = 32
total_epochs = 40
alpha = 0.05  # Significance level
n_permutations = 5000  # Number of permutations

# Initialize storage for p-values and z-statistics
p_total = {cond: np.zeros((5, channel_count, channel_count)) for cond in conditions}
zstats_total = {cond: np.zeros((5, channel_count, channel_count)) for cond in conditions}

def sign_rank_permutation_test(x, y, num_permutations, seed=42):
    """Generate combinations-based signed-rank test with pre/post data switching."""

    np.random.seed(seed)  # Set seed for reproducibility

    # Calculate the original difference
    diff = y - x  # Assuming y is post and x is pre

    # Compute the original W statistic using the Wilcoxon signed-rank test
    original_W, _ = wilcoxon(diff)

    # Initialize an array to store W statistics for each combination
    comb_W_stats = np.zeros(num_permutations)

    n = len(x)  # Number of participants

    # Generate 2^12 combinations by switching 0 to 12 participants
    all_combinations = []
    for k in range(13):  # Switch 0 to 12 participants
        all_combinations += list(combinations(range(n), k))

    # Iterate over all generated combinations
    for i, comb in enumerate(all_combinations):
        switch_mask = np.zeros(n, dtype=bool)
        switch_mask[list(comb)] = True  # Mark the participants to switch

        # Apply the switch: where True, swap x and y
        permuted_x = np.where(switch_mask, y, x)
        permuted_y = np.where(switch_mask, x, y)

        # Calculate the difference for the permuted data
        perm_diff = permuted_y - permuted_x

        # Compute the W statistic for the permuted data
        perm_W, _ = wilcoxon(perm_diff)
        comb_W_stats[i] = perm_W

    # Calculate the empirical p-value
    empirical_p = (np.sum(comb_W_stats >= original_W) + 1) / (num_permutations + 1)

    # Compute the z-value using the W distribution from combinations
    mean_comb_W = np.mean(comb_W_stats)
    std_comb_W = np.std(comb_W_stats)
    z_value = (original_W - mean_comb_W) / std_comb_W if std_comb_W != 0 else np.nan

    return empirical_p, z_value

# Aggregate coherence and run permutation tests
for cond_name, cond in conditions.items():
    for band in range(5):
        for cha in range(channel_count):
            for chb in range(channel_count):
                if cha == chb:
                    continue  # Skip same-channel comparisons

                signal1 = np.zeros(len(no_range))
                signal2 = np.zeros(len(no_range))

                # Aggregate coherence values across epochs
                for idx, no in enumerate(no_range):
                    for epoch in range(total_epochs):
                        if cond_name != "EC":
                            signal1[idx] += data_pre['Cxy_pre_all'][no - 1, cond][0][band][cha, chb][0, epoch]
                            signal2[idx] += data_pre['Cxy_post_all'][no - 1, cond][0][band][cha, chb][0, epoch]
                        else:
                            signal1[idx] += data_ec['Cxy_pre_all'][no - 1, 0][0][band][cha, chb][0, epoch]
                            signal2[idx] += data_ec['Cxy_post_all'][no - 1, 0][0][band][cha, chb][0, epoch]

                signal1 /= total_epochs  # Compute average coherence
                signal2 /= total_epochs

                # Perform Wilcoxon signed-rank permutation test
                p_value, z_value = sign_rank_permutation_test(signal1, signal2, n_permutations)
                p_total[cond_name][band, cha, chb] = p_value
                zstats_total[cond_name][band, cha, chb] = z_value if p_value < alpha else 0

# Define a custom colormap with black assigned to zero
colors = [(0, 0, 0)] + plt.cm.jet(np.linspace(0, 1, 255)).tolist()
custom_cmap = LinearSegmentedColormap.from_list('custom_jet', colors, N=256)

# Plot coherence z-stats for all conditions and bands
zstats_lim = 3  # Define z-stats color range
for cond_name in conditions:
    for band in range(5):
        plt.figure(figsize=(8, 6))
        plt.imshow(
            zstats_total[cond_name][band], cmap=custom_cmap, vmin=-zstats_lim, vmax=zstats_lim
        )
        plt.colorbar(label=f'Coherence Z-stats (Band: {band_names[band]})')
        plt.xticks(range(channel_count), labels=[f'Ch{i + 1}' for i in range(channel_count)], rotation=90)
        plt.yticks(range(channel_count), labels=[f'Ch{i + 1}' for i in range(channel_count)])
        plt.xlabel('Channel A')
        plt.ylabel('Channel B')
        plt.title(f'Coherence Permutation ({cond_name} - {band_names[band]})')

        # Save the plot for each band and condition
        plt.savefig(f'{file_path}\\coherence_permutation_{cond_name}_{band_names[band]}.png')
        plt.close()

# Save results to .mat and .xlsx
for cond_name in conditions:
    with pd.ExcelWriter(f'{file_path}\\Coh_ttest_results_{cond_name}.xlsx') as writer:
        for band in range(5):
            df_zstats = pd.DataFrame(
                zstats_total[cond_name][band], columns=[f'Ch{i + 1}' for i in range(channel_count)]
            )
            df_pvals = pd.DataFrame(
                p_total[cond_name][band], columns=[f'Ch{i + 1}' for i in range(channel_count)]
            )
            df_zstats.to_excel(writer, sheet_name=f'{band_names[band]}_zstats', index=False)
            df_pvals.to_excel(writer, sheet_name=f'{band_names[band]}_pvals', index=False)
