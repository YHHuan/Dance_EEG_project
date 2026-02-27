import scipy.io
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from matplotlib.colors import ListedColormap
import os

# Load the MAT file
file_path = r'C:\Users\micha\Downloads\my_research\dance\pure_MSE_correlation\All_median_6_cond.mat'
output_dir = r'C:\Users\micha\Downloads\my_research\dance\pure_MSE_correlation'

data = scipy.io.loadmat(file_path)

# Extract the required conditions
pre_photo = data['a'][0][0]
post_photo = data['a'][0][1]

# Calculate Post - Pre for Photo condition
post_pre_photo = post_photo - pre_photo

# Reshape and average every 5 MSE scales
post_pre_photo_avg = np.mean(post_pre_photo.reshape(12, 20, 5, 32), axis=2)

# Function to calculate spearman correlation and return correlation and p-value
def calculate_spearman_full(x, y):
    try:
        corr, p_value = spearmanr(x, y)
        if p_value < 0.05:
            return corr, p_value
        else:
            return 0, p_value
    except Exception as e:
        print(f"Error: {e}")
        return np.nan, np.nan

# Get the required channels
channel_indices = {'O2': 17, 'C4': 24, 'F7': 3, 'CP1': 11, 'CP5': 10}

# Initialize matrices to store correlation values
O2_C4_corr = np.zeros((20, 20))
F7_CP1_corr = np.zeros((20, 20))
F7_CP5_corr = np.zeros((20, 20))

# Perform correlation calculations for each MSE scale
for i in range(20):
    for j in range(20):
        # O2-C4
        corr, _ = calculate_spearman_full(
            post_pre_photo_avg[:, i, channel_indices['O2']], 
            post_pre_photo_avg[:, j, channel_indices['C4']]
        )
        O2_C4_corr[i, j] = corr

        # F7-CP1
        corr, _ = calculate_spearman_full(
            post_pre_photo_avg[:, i, channel_indices['F7']], 
            post_pre_photo_avg[:, j, channel_indices['CP1']]
        )
        F7_CP1_corr[i, j] = corr

        # F7-CP5
        corr, _ = calculate_spearman_full(
            post_pre_photo_avg[:, i, channel_indices['F7']], 
            post_pre_photo_avg[:, j, channel_indices['CP5']]
        )
        F7_CP5_corr[i, j] = corr

# Create a new colormap based on jet with black at the 0 position
jet = plt.cm.jet
new_colors = jet(np.linspace(0, 1, 256))
new_colors[128] = [0, 0, 0, 1]  # Set the middle value (corresponding to 0) to black
new_cmap = ListedColormap(new_colors)

# Plot and save heatmaps
pairs = ['O2-C4', 'F7-CP1', 'F7-CP5']
correlation_matrices = [O2_C4_corr, F7_CP1_corr, F7_CP5_corr]
channel_pairs = [['O2', 'C4'], ['F7', 'CP1'], ['F7', 'CP5']]

for (corr_matrix, pair, channels) in zip(correlation_matrices, pairs, channel_pairs):
    plt.figure(figsize=(8, 6))
    heatmap = sns.heatmap(corr_matrix, cmap=new_cmap, vmin=-1, vmax=1, cbar_kws={'ticks': [-1, -0.5, 0, 0.5, 1]})
    plt.title(f'Spearman Correlation Heatmap for {pair}')
    plt.xlabel(f'{channels[1]} MSE Scale')
    plt.ylabel(f'{channels[0]} MSE Scale')
    plt.xticks(ticks=np.arange(20), labels=np.arange(1, 21))
    plt.yticks(ticks=np.arange(20), labels=np.arange(1, 21))
    plt.gca().invert_yaxis()  # Ensure y-axis starts from 1 at the bottom
    cbar = heatmap.collections[0].colorbar
    cbar.set_label('Spearman Correlation')
    
    # Save the figure
    output_path = os.path.join(output_dir, f'{pair}_heatmap.png')
    plt.savefig(output_path)
    plt.close()
