import os
import numpy as np
import pandas as pd
import scipy.io as sio
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib import gridspec
from tqdm import tqdm  # For progress tracking
from scipy.stats import wilcoxon
from itertools import combinations

# Define paths
mse_folder = r'C:\Users\micha\Downloads\my_research\dance\pure_MSE_correlation'
stat_folder = r'C:\Users\micha\Downloads\my_research\dance\pure_MSE_correlation'
os.chdir(mse_folder)

# Load the .mat file containing MSE data
data = sio.loadmat('All_mean_median_mse.mat')
all_median = data['All_median']

# Define channels and conditions
channels = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
            'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
            'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2']
conditions = ['Photo', 'Video', 'EC']
titles = ['Pre_Photo vs Post_Photo', 'Pre_Video vs Post_Video', 'Pre_EC vs Post_EC']

# Modifiable parameters
alpha = 0.05
num_permutations = 4096

def wilcoxon_signed_rank_test(x, y):
    # Ensure the inputs are NumPy arrays
    x = np.array(x)
    y = np.array(y)
    
    # Calculate the differences between the pairs
    differences = y - x

    # Ignore differences of 0 (no change)
    nonzero_differences = differences[differences != 0]
    
    # Get the absolute values and their ranks
    abs_diff = np.abs(nonzero_differences)
    ranks = np.argsort(np.argsort(abs_diff)) + 1  # Compute ranks
    
    # Assign signs to the ranks
    signed_ranks = ranks * np.sign(nonzero_differences)

    #print(differences)
    #print(nonzero_differences)
    #print(abs_diff)
    #print(ranks)
    #print(signed_ranks)
    #print('\n')
    
    # Calculate the sum of positive and negative ranks
    W_pos = np.sum(signed_ranks[signed_ranks > 0])
    W_neg = np.sum(np.abs(signed_ranks[signed_ranks < 0]))
    
    # Test statistic is the smaller of the positive or negative rank sums
    W = min(W_pos, W_neg)

    return W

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
        perm_diff *= 10000

        #print(x)
        #print(y)
        #print(switch_mask)

        #print(permuted_x)
        #print(permuted_y)
        #print('\n') 
        
        #print(perm_diff)

        #plt.hist(perm_diff, bins=30)
        #plt.title("Differences")
        #plt.show()

        # Compute the W statistic for the permuted data
        comb_W_stats[i] = wilcoxon_signed_rank_test(permuted_x, permuted_y)


    # print(len(comb_W_stats))

    num_permutations = len(comb_W_stats)

    #plt.hist(comb_W_stats, bins=30)
    #plt.xlim(0, 78)
    #plt.title("permutated_W")
    #plt.show()

    # Calculate the empirical p-value
    empirical_p = (np.sum(comb_W_stats >= original_W) + 1) / (num_permutations + 1)

    #print(original_W)

    # Compute the z-value using the W distribution from combinations
    mean_comb_W = np.mean(comb_W_stats)
    std_comb_W = np.std(comb_W_stats)
    z_value = (original_W - mean_comb_W) / std_comb_W if std_comb_W != 0 else np.nan

    return empirical_p, z_value

def perform_tests_with_direction(pre_data, post_data):
    p_vals = np.zeros((len(channels), 100))
    stats_vals = np.zeros((len(channels), 100))
    for ch in tqdm(range(len(channels)), desc='Processing channels'):
        for scale in range(100):
            signal_1 = pre_data[:, scale, ch]
            signal_2 = post_data[:, scale, ch] 
            #print(diff)
            #plt.hist(diff, bins=30)
            #plt.title("Differences")
            #plt.show()
            p_value, z_value = sign_rank_permutation_test(signal_1, signal_2, num_permutations)
            p_vals[ch, scale] = p_value
            stats_vals[ch, scale] = z_value if p_value <= alpha else 0
    h_vals = (p_vals <= alpha).astype(int)
    return p_vals, h_vals, stats_vals

def plot_heatmap(data, channels, condition, output_path):
    # Adjust data to 32x100 by padding or truncating if necessary
    padded_data = np.zeros((32, 100))  # Shape: 32 (channels) x 100 (time points)
    min_rows = min(data.shape[0], 32)
    min_cols = min(data.shape[1], 100)
    padded_data[:min_rows, :min_cols] = data[:min_rows, :min_cols]

    # Define colormap limits
    vmin, vmax = -3, 3

    # Create a custom colormap, setting values between ±1.96 to black
    cmap = plt.get_cmap('seismic')
    cmap_colors = cmap(np.linspace(0, 1, cmap.N))
    cmap_colors[cmap.N//2] = np.array([0, 0, 0, 1])  # Black color

    # Create new colormap with modified colors
    new_cmap = ListedColormap(cmap_colors)

    # Create the heatmap figure and colorbar layout
    fig = plt.figure(figsize=(10, 8))
    gs = gridspec.GridSpec(1, 2, width_ratios=[20, 1], wspace=0.05)

    # Heatmap axis
    ax = plt.subplot(gs[0])
    heatmap = ax.imshow(
        padded_data, cmap=new_cmap, aspect='auto',
        vmin=vmin, vmax=vmax  # Set color scale limits
    )

    # Set x-axis ticks and labels (10, 20, ..., 100)
    x_ticks = np.arange(9, 100, 10)  # Zero-indexed positions for 10, 20, ..., 100
    x_labels = [str(i) for i in range(10, 101, 10)]  # Labels from 10 to 100
    ax.set_xticks(x_ticks)
    ax.set_xticklabels(x_labels)

    # Set y-axis ticks for each EEG channel
    ax.set_yticks(np.arange(len(channels)))
    ax.set_yticklabels(channels)

    # Add axis labels and title
    ax.set_xlabel('Scale factor')
    ax.set_ylabel('EEG Electrodes')
    ax.set_title(f'{condition}: Z-value Heatmap')

    # Add thin white grid lines
    ax.grid(visible=True, color='white', linewidth=0.1)

    # Colorbar with matching height
    cbar_ax = plt.subplot(gs[1])
    cbar = plt.colorbar(heatmap, cax=cbar_ax)
    cbar.set_label('Z-value', rotation=270, labelpad=15)

    # Save the figure
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()

# Loop through conditions
for i, condition in enumerate(conditions):
    pre_idx, post_idx = 2 * i, 2 * i + 1

    pre_data = all_median[2, pre_idx]
    post_data = all_median[2, post_idx]

    # Perform tests
    p_vals, h_vals, stats_vals = perform_tests_with_direction(pre_data, post_data)

    # Save results to Excel
    excel_path = os.path.join(stat_folder, f'{condition}_results_with_direction.xlsx')
    with pd.ExcelWriter(excel_path) as writer:
        pd.DataFrame(p_vals).to_excel(writer, sheet_name='p_vals')
        pd.DataFrame(h_vals).to_excel(writer, sheet_name='h_vals')
        pd.DataFrame(stats_vals).to_excel(writer, sheet_name='z_vals_with_direction')

    # Plot the heatmap
    plot_path = os.path.join(stat_folder, f'{condition}_z_value_heatmap.png')
    plot_heatmap(stats_vals, channels, condition, plot_path)
