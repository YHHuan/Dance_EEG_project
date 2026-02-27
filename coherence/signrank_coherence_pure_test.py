import os
import numpy as np
import scipy.io as sio
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

# File paths and loading data
file_path = r'C:\Users\micha\Downloads\research\dance\coherence'
data_pre = sio.loadmat(f'{file_path}\\FFT_Coh_result_pre.mat')
data_ec = sio.loadmat(f'{file_path}\\FFT_Coh_result_EC.mat')

# Parameters
conditions = {"Photo": 0, "Video": 1, "EC": "EC"}
no_range = [1, 2, 3, 4, 7, 9, 10, 11, 12, 13, 14, 15]
band_names = ["delta", "theta", "alpha", "beta", "gamma"]
channel_count = 32
total_epochs = 40
alpha = 0.05  # Significance level
n_permutations = 5000  # Number of permutations, not used here

# Initialize storage for p-values and z-statistics
p_total = {cond: np.zeros((5, channel_count, channel_count)) for cond in conditions}
zstats_total = {cond: np.zeros((5, channel_count, channel_count)) for cond in conditions}


def wilcoxon_signed_rank_test(differences):
    """Perform a manual Wilcoxon signed-rank test with W statistic and p-value."""
    
    # Ignore differences of 0 (no change)
    nonzero_differences = differences[differences != 0]
    
    # Get the absolute values and their ranks
    abs_diff = np.abs(nonzero_differences)
    ranks = np.argsort(np.argsort(abs_diff)) + 1  # Compute ranks
    
    # Assign signs to the ranks
    signed_ranks = ranks * np.sign(nonzero_differences)
    
    # Calculate the sum of positive and negative ranks
    W_pos = np.sum(signed_ranks[signed_ranks > 0])
    W_neg = np.sum(np.abs(signed_ranks[signed_ranks < 0]))
    
    # Test statistic is the smaller of the positive or negative rank sums
    W = min(W_pos, W_neg)
    
    # Assign the sign to W based on which rank sum is larger
    if W_pos < W_neg:
        W *= -1

    # Calculate the p-value using scipy's wilcoxon function for consistency
    _, p_value= wilcoxon(nonzero_differences)

    return W, p_value

def sign_rank_permutation_test(x, y, num_permutations=None, seed=42):
    """Perform a Wilcoxon signed-rank test and output the W statistic and p-value."""
    
    # Set the seed for reproducibility, though it isn't used in this version
    np.random.seed(seed)
    
    # Calculate the difference between paired observations
    diff = y - x  # Assuming y is post and x is pre
    
    # Perform the Wilcoxon signed-rank test
    z_value, p_value = wilcoxon_signed_rank_test(diff)
    
    # Return the W statistic and p-value
    return p_value, z_value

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
zstats_lim = 3.5  # Define z-stats color range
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
        plt.savefig(f'{file_path}\\coherence_{cond_name}_{band_names[band]}.png')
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
