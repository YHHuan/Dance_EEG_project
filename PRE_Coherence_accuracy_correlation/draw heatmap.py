import scipy.io
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import os

# Function to create a custom colormap
def create_custom_colormap():
    cmap = plt.get_cmap('jet', 256)
    cmap = cmap(np.linspace(0, 1, 256))
    cmap[127] = [0, 0, 0, 1]  # Set the middle value (corresponding to 0) to black
    cmap[128] = [0, 0, 0, 1]  # Set the middle value (corresponding to 0) to black
    custom_cmap = LinearSegmentedColormap.from_list('custom_cmap', cmap)
    return custom_cmap

# Create the custom colormap
custom_cmap = create_custom_colormap()

# Band names
band_names = ['theta', 'delta', 'alpha', 'beta', 'gamma']

# Function to plot heatmaps and output specific r values
def plot_heatmaps_and_output_r_values(r_values_corrected, p_values_corrected, bands_of_interest):
    # Mask r-values where p-values > 0.05
    masked_r_values = np.where(p_values_corrected > 0.05, 0, r_values_corrected)

    heatmap_dir = r'C:\Users\micha\Downloads\my_research\dance\Coherence_dance_correlation\heatmaps'
    os.makedirs(heatmap_dir, exist_ok=True)
    heatmap_files = []
    vmax_value = 1

    eeg_channels = ['Fp1','Fz','F3','F7','FT9','FC5','FC1','C3','T7','TP9','CP5','CP1','Pz','P3','P7','O1', 
                    'Oz','O2','P4','P8','TP10','CP6','CP2','Cz','C4','T8','FT10','FC6','FC2','F4','F8','FP2']

    evaluations = ['Dance_move_order', 'sense_of_rhythm', 'gazing', 'Timing', 'Spacing']
    conditions = ['Photo', 'Video', 'EC']
    performance_conditions = ['W4', 'W15', 'W15-W4']

    for eval_idx, eval_name in enumerate(evaluations):
        for band_idx in bands_of_interest:
            band_name = band_names[band_idx]
            for performance_idx, performance_name in enumerate(performance_conditions):
                for cond_idx, cond_name in enumerate(conditions):
                    r_values_band = masked_r_values[eval_idx, band_idx, :, :, performance_idx, cond_idx]
                    
                    
                    plt.figure(figsize=(8, 6))
                    plt.imshow(r_values_band, cmap=custom_cmap, vmin=-1, vmax=vmax_value)
                    plt.colorbar()
                    plt.title(f'{eval_name} - {performance_name} - {cond_name} - {band_name}')
                    plt.xticks(ticks=np.arange(32), labels=eeg_channels, rotation=90)
                    plt.yticks(ticks=np.arange(32), labels=eeg_channels)
                    plt.xlabel('EEG channels')
                    plt.ylabel('EEG channels')
                    plt.axis('on')
                    filename = f'heatmap_{eval_name}_{performance_name}_{cond_name}_{band_name}.png'
                    filepath = os.path.join(heatmap_dir, filename)
                    plt.savefig(filepath)
                    plt.close()
                    heatmap_files.append(filepath)
    return heatmap_files

# Example usage
if __name__ == "__main__":
    # Load r_values_corrected and p_values_corrected from .mat file
    mat_file_path = r'C:\Users\micha\Downloads\my_research\dance\Coherence_dance_correlation\spearman_results_corrected.mat'
    mat_data = scipy.io.loadmat(mat_file_path)

    r_values_corrected = mat_data['r_values_corrected']
    p_values_corrected = mat_data['p_values_corrected']

    bands_of_interest = [2, 4]  # For alpha and gamma

    heatmap_files = plot_heatmaps_and_output_r_values(r_values_corrected, p_values_corrected, bands_of_interest)

    print("Heat maps generated successfully and saved in the 'heatmaps' directory.")
