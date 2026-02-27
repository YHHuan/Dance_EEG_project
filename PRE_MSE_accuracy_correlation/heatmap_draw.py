import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import scipy.io
from matplotlib.colors import LinearSegmentedColormap

# Load the MATLAB files for photo and video differences
mat_file_photo_diff = scipy.io.loadmat(r'C:\Users\micha\Downloads\my_research\dance\PRE_MSE_accuracy_correlation\correlation_photo_diff_permutation.mat')
mat_file_video_diff = scipy.io.loadmat(r'C:\Users\micha\Downloads\my_research\dance\PRE_MSE_accuracy_correlation\correlation_video_diff_permutation.mat')

# Extract the difference data with the shape (20, 32, 3)
correlation_results_photo_diff = mat_file_photo_diff['correlation_photo_diff']
correlation_results_video_diff = mat_file_video_diff['correlation_video_diff']

# EEG channel names
EEG_channels = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9',
                'CP5', 'CP1', 'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8',
                'TP10', 'CP6', 'CP2', 'Cz', 'C4', 'T8', 'FT10', 'FC6', 'FC2',
                'F4', 'F8', 'FP2']

# Updated evaluation names
evaluations = ['Recognized', 'Accuracy', 'Correct_RT']

# Creating a dictionary for the datasets
correlation_datasets = {
    'Photo': correlation_results_photo_diff,
    'Video': correlation_results_video_diff
}

# Define a custom colormap with even lighter grey for zero, and strong contrast for red and blue
cdict = {
    'red':   ((0.0, 0.1, 0.1),   # Darker red at the low end
              (0.5, 0.9, 0.9),   # Lighter grey for zero (even lighter)
              (1.0, 1.0, 1.0)),  # Stronger red at the high end
    'green': ((0.0, 0.1, 0.1),   # Darker for balance
              (0.5, 0.9, 0.9),   # Lighter grey for zero (even lighter)
              (1.0, 0.0, 0.0)),  # Green turns off for red
    'blue':  ((0.0, 1.0, 1.0),   # Stronger blue at the low end
              (0.5, 0.9, 0.9),   # Lighter grey for zero (even lighter)
              (1.0, 0.1, 0.1))   # Darker blue for red contrast at the high end
}

# Create the custom colormap using the above dictionary
custom_cmap = LinearSegmentedColormap('BlueLighterGreyRed', cdict)

# Set NaN values to a very light gray
custom_cmap.set_bad(color='lightgray')  # Set NaN to light gray

# Function to create and save heatmaps with white background and darker grid lines
def create_heatmap(data_slice, filename):
    # Set figure background to white
    plt.figure(figsize=(12, 10), facecolor='white')

    # Keep the original x-tick labels: "1-5", "6-10", ..., "96-100"
    xticklabels = [f"{i}-{i+4}" for i in range(1, 100, 5)]

    # Create a mask for NaN values
    mask = np.isnan(data_slice.T)

    ax = sns.heatmap(
        data_slice.T,
        mask=mask,
        annot=False,
        cmap=custom_cmap,
        center=0,
        vmin=-1,
        vmax=1,
        xticklabels=xticklabels,
        yticklabels=EEG_channels,
        cbar_kws={'label': 'Spearman Rho value', 'shrink': 1.0},
        linewidths=0,          # Remove default grid lines
        linecolor='white'      # Not needed when linewidths=0
    )

    # Set the axes background color to white
    ax.set_facecolor('white')

    # Rotate x-tick labels by 30 degrees for better readability
    plt.xticks(rotation=30)

    # Change y-label to "EEG electrodes"
    plt.ylabel('EEG electrodes', fontsize=14)

    # Change x-label to "Scale factor"
    plt.xlabel('Scale factor', fontsize=14)

    # Minimize whitespace
    plt.tight_layout()

    # Add darker grey grid lines manually
    ylen, xlen = data_slice.T.shape

    # Adjust grid line thickness and color to darker grey
    for edge in range(xlen + 1):
        ax.axvline(edge, color='grey', linewidth=1)  # Darker grey grid lines
    for edge in range(ylen + 1):
        ax.axhline(edge, color='grey', linewidth=1)  # Darker grey grid lines

    # Adjust the colorbar to be the same length as the heatmap
    # Get the positions of the heatmap and colorbar axes
    fig = ax.get_figure()
    cbar = ax.collections[0].colorbar
    cbar_ax = cbar.ax

    # Get the positions
    heatmap_pos = ax.get_position()
    cbar_pos = cbar_ax.get_position()

    # Adjust colorbar position to match the heatmap height
    cbar_ax.set_position([cbar_pos.x0, heatmap_pos.y0, cbar_pos.width, heatmap_pos.height])

    # Save the figure to the specified filename with higher DPI
    plt.savefig(filename, bbox_inches='tight', dpi=300)
    plt.close()

# Iterate through the modes and evaluations to create and save heatmaps
for mode, correlation_results in correlation_datasets.items():
    for k, evaluation in enumerate(evaluations):
        data_slice = correlation_results[:, :, k]  # Extract data for MSE scales, EEG channels, evaluation

        # Define the filename based on mode and evaluation
        filename = f'C:\\Users\\micha\\Downloads\\my_research\\dance\\PRE_MSE_accuracy_correlation\\{mode}_pre_{evaluation}.png'

        # Generate the heatmap and save it with the corresponding filename
        create_heatmap(data_slice, filename)

print("Heatmaps generated and saved successfully.")
