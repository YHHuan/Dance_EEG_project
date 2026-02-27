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

# Function to calculate spearman correlation and return correlation
def calculate_spearman_full(x, y):
    try:
        corr, p_value = spearmanr(x, y)
        if p_value < 0.05:
            return corr
        else:
            return 0
    except Exception as e:
        print(f"Error: {e}")
        return np.nan

# Channel indices
channels = ['Fp1','Fz','F3','F7','FT9','FC5','FC1','C3','T7','TP9','CP5','CP1','Pz','P3','P7','O1', 
            'Oz','O2','P4','P8','TP10','CP6','CP2','Cz','C4','T8','FT10','FC6','FC2','F4','F8','Fp2']
channel_indices = {ch: idx for idx, ch in enumerate(channels)}

# Define the brain network models and their corresponding BA regions and channels
networks = {
    'Dorsal Attention Network (DAN)': {
        'Superior Frontal Gyrus (BA 9)': ['Fp1', 'F3', 'Fz', 'F4'],
        'Superior Parietal Lobule (BA 7)': ['CP1', 'CP2', 'Pz']
    },
    'Default Mode Network (DMN)': {
        'Medial Prefrontal Cortex (BA 10)': ['Fp1', 'Fpz', 'Fp2'],
        'Posterior Cingulate Cortex (BA 23)': ['CP1','CP2']
    },
    'Visual Network (VN)': {
        'Middle Occipital Gyrus (BA 18)': ['O1', 'O2', 'Oz'],
        'Cuneus (BA 19)': ['Pz']
    },
    'Somatomotor Network (SMN)': {
        'Precentral Gyrus (BA 4)': ['C3', 'Cz', 'C4'],
        'Superior Frontal Gyrus (BA 6)': ['FC5', 'FC1', 'FC2', 'FC6']
    },
    'Ventral Attention Network (VAN)': {
        'Inferior Temporal Gyrus (BA 20)': ['FT9', 'FT10'],
        'Middle Temporal Gyrus (BA 21)': ['T7', 'T8']
    },
    'Frontoparietal Network (FPN)': {
        'Middle Frontal Gyrus (BA 9, 46)': ['F3', 'Fz', 'F4'],
        'Precuneus (BA 7)': ['Pz']
    }
}

# Create a new colormap based on jet with black at the 0 position
jet = plt.cm.jet
new_colors = jet(np.linspace(0, 1, 256))
new_colors[128] = [0, 0, 0, 1]  # Set the middle value (corresponding to 0) to black
new_cmap = ListedColormap(new_colors)

# Plot and save heatmaps for each network
for network, regions in networks.items():
    for region1, channels1 in regions.items():
        for region2, channels2 in regions.items():
            if region1 != region2:
                # Initialize matrices to store correlation values
                corr_matrix = np.zeros((len(channels1), len(channels2)))

                # Perform correlation calculations
                for i, channel1 in enumerate(channels1):
                    for j, channel2 in enumerate(channels2):
                        corr = calculate_spearman_full(
                            post_pre_photo_avg[:, :, channel_indices[channel1]],
                            post_pre_photo_avg[:, :, channel_indices[channel2]]
                        )
                        corr_matrix[i, j] = corr

                # Plot the heatmap
                plt.figure(figsize=(8, 6))
                heatmap = sns.heatmap(corr_matrix, cmap=new_cmap, vmin=-1, vmax=1, cbar_kws={'ticks': [-1, -0.5, 0, 0.5, 1]})
                plt.title(f'Spearman Correlation Heatmap for {network}\n{region1} vs {region2}')
                plt.xlabel(f'{region2} Channels')
                plt.ylabel(f'{region1} Channels')
                plt.xticks(ticks=np.arange(len(channels2)), labels=channels2, rotation=45)
                plt.yticks(ticks=np.arange(len(channels1)), labels=channels1, rotation=0)
                plt.gca().invert_yaxis()  # Ensure y-axis starts from 1 at the bottom
                cbar = heatmap.collections[0].colorbar
                cbar.set_label('Spearman Correlation')

                # Save the figure
                output_path = os.path.join(output_dir, f'{network.replace(" ", "_")}_{region1.replace(" ", "_")}_vs_{region2.replace(" ", "_")}_heatmap.png')
                plt.savefig(output_path)
                plt.close()

print("Heatmaps generated and saved successfully.")
