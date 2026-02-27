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
import matplotlib.colors as mcolors

# Define paths
mse_folder = r'C:\Users\micha\Downloads\研究\dance\pure_MSE_correlation'
stat_folder = r'C:\Users\micha\Downloads\研究\dance\pure_MSE_correlation'
os.chdir(mse_folder)

# Load the .mat file containing MSE data
data = sio.loadmat('Reshaped_All_msentropy.mat')
all_median = data['reshaped_data']

# Define channels and conditions
channels = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
            'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
            'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2']
conditions = ['Photo', 'Video', 'EC']
titles = ['Pre_Photo vs Post_Photo', 'Pre_Video vs Post_Video', 'Pre_EC vs Post_EC']

# Modifiable parameters
alpha = 0.01
num_permutations = 4096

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

    #print(W_pos)
    #print(W_neg)
    #print(W)
    #print('\n')
    
    # Assign the sign to W based on which rank sum is larger
    if W_pos < W_neg:
        W *= -1

    #print(W)

    # Calculate the p-value using scipy's wilcoxon function for consistency
    _, p_value = wilcoxon(differences)

    return W, p_value

def sign_rank_permutation_test(x, y, num_permutations=None, seed=42):
    """Perform a Wilcoxon signed-rank test and output the W statistic and p-value."""
    
    # Set the seed for reproducibility, though it isn't used in this version
    np.random.seed(seed)
    
    # Calculate the difference between paired observations
    diff = y - x  # Assuming y is post and x is pre
    
    # Perform the Wilcoxon signed-rank test
    W, p_value = wilcoxon_signed_rank_test(diff)

    # Return the W statistic and p-value
    return p_value,  W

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
            # print(stats_vals[ch, scale])

    h_vals = (p_vals <= alpha).astype(int)
    return p_vals, h_vals, stats_vals

def plot_heatmap(data, channels, condition, output_path):
    # Adjust data to 32x100 by padding or truncating if necessary
    padded_data = np.zeros((32, 100))  # Shape: 32 (channels) x 100 (time points)
    min_rows = min(data.shape[0], 32)
    min_cols = min(data.shape[1], 100)
    padded_data[:min_rows, :min_cols] = data[:min_rows, :min_cols]

    # Define colormap limits
    vmin, vmax = -8 ,8 

    # Create a custom diverging colormap
    new_cmap = mcolors.LinearSegmentedColormap.from_list(
        'reverse_intensity_cmap', [
            (0.00, 'black'),      # 淺藍 -> 鮮豔的天空藍
            (0.50 - 0.4, 'blue'),
            (0.50 , 'white'),
            (0.50 + 0.4, 'red'),
            (1.00, 'black'),      # 淺紅 -> 明亮的珊瑚紅
            ]
    )

    # Create the heatmap figure and colorbar layout
    fig = plt.figure(figsize=(10, 8))
    gs = gridspec.GridSpec(1, 2, width_ratios=[20, 1], wspace=0.05)  # Increased spacing

    # Main heatmap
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
    y_ticks = np.arange(len(channels))  # Y-tick positions
    ax.set_yticks(y_ticks)
    ax.set_yticklabels(channels)

    # Calculate the midpoints for grid lines
    y_grid_positions = y_ticks - 0.5  # Shift grid lines half a block above y-ticks

    # Add axis labels and title
    ax.set_xlabel('Scale factor')
    ax.set_ylabel('EEG Electrodes')
    ax.set_title(f'{condition}: W-value Heatmap', pad=10)

    # Add thin white horizontal grid lines (offset)
    ax.hlines(y_grid_positions, xmin=0, xmax=99, color='grey', linewidth=0.5)

    # Add vertical grid lines
    ax.vlines(x_ticks, ymin=-0.5, ymax=len(channels)-0.5, color='grey', linewidth=0.5)

    # Colorbar with matching height
    cbar_ax = plt.subplot(gs[1])
    cbar = plt.colorbar(heatmap, cax=cbar_ax)
    cbar.set_label('W-value', rotation=270, labelpad=15)

    # Save the figure
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()


# Loop through conditions
for i, condition in enumerate(conditions):
    pre_idx, post_idx = 2 * i, 2 * i + 1

    pre_data = all_median[0, pre_idx]
    post_data = all_median[0, post_idx]

    # Perform tests
    p_vals, h_vals, stats_vals = perform_tests_with_direction(pre_data, post_data)
    # print(p_vals)

    # Save results to Excel
    excel_path = os.path.join(stat_folder, f'{condition}_results_with_direction.xlsx')
    with pd.ExcelWriter(excel_path) as writer:
        pd.DataFrame(p_vals).to_excel(writer, sheet_name='p_vals')
        pd.DataFrame(h_vals).to_excel(writer, sheet_name='h_vals')
        pd.DataFrame(stats_vals).to_excel(writer, sheet_name='W_vals_with_direction')

    # Plot the heatmap
    plot_path = os.path.join(stat_folder, f'{condition}_W_value_heatmap.png')
    plot_heatmap(stats_vals, channels, condition, plot_path)




