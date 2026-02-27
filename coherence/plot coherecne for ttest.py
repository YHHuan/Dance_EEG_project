import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import cm  # Import colormap

# File paths
base_path = r'C:\Users\micha\Downloads\my_research\dance\coherence'
p_threshold = 0.05

# Load Excel files generated from Code 1
conditions = ['Photo', 'Video', 'EC']
band_names = ['delta', 'theta', 'alpha', 'beta', 'gamma']
channel_count = 32

# Load t-stats and p-values from Excel
def load_data_from_excel(condition):
    tstats = []
    pvals = []
    file_path = f'{base_path}\\Coh_ttest_results_{condition}.xlsx'
    
    for band in band_names:
        tstats_df = pd.read_excel(file_path, sheet_name=f'{band}_zstats')
        pvals_df = pd.read_excel(file_path, sheet_name=f'{band}_pvals')
        tstats.append(tstats_df.values)
        pvals.append(pvals_df.values)

    return np.array(tstats), np.array(pvals)

# Prepare data by filtering based on p-value
def prepare_data(t_values, p_values):
    return np.where(p_values < p_threshold, t_values, np.nan)

# Load data for all conditions
data = {}
for condition in conditions:
    t_values, p_values = load_data_from_excel(condition)
    data[condition] = {
        band: prepare_data(t_values[i], p_values[i]) 
        for i, band in enumerate(band_names)
    }

# Normalize absolute t-values to a specific range for linewidth
def normalize_linewidth(t_value, min_t=-3, max_t=3, min_width=1, max_width=5):
    abs_t = abs(t_value)
    return min_width + (abs_t - min_t) * (max_width - min_width) / (max_t - min_t)

# Normalize t-values for colormap (0 to 1 range)
def normalize_t_value_for_color(t_value, min_t=-3, max_t=3):
    abs_t = t_value
    norm = (abs_t - min_t) / (max_t - min_t)
    # norm *= np.sign(t_value)
    return norm

# EEG channel locations
channel_locations = [
    (0.3896, 0.8545), (0.4943, 0.7296), (0.3465, 0.7368), (0.2088, 0.7655),
    (0.0495, 0.6665), (0.2116, 0.6177), (0.3853, 0.5919), (0.2819, 0.4756),
    (0.0724, 0.4771), (0.0523, 0.2819), (0.1772, 0.3393), (0.3939, 0.3738),
    (0.4943, 0.2503), (0.3379, 0.2303), (0.2059, 0.1929), (0.3824, 0.0997),
    (0.4972, 0.0824), (0.6020, 0.0968), (0.6364, 0.2331), (0.7856, 0.2044),
    (0.9306, 0.2719), (0.8029, 0.3350), (0.6005, 0.3738), (0.4886, 0.4771),
    (0.7125, 0.4728), (0.9148, 0.4756), (0.9392, 0.6694), (0.7555, 0.6206),
    (0.5991, 0.5976), (0.6479, 0.7368), (0.7828, 0.7626), (0.5977, 0.8545)
]

# Plot coherence t-values with EEG head background
def plot_coherence(data, channels, background):
    colormap = cm.coolwarm  # Define the colormap

    for condition, bands in data.items():
        for band_name, t_values in bands.items():
                
            fig, ax = plt.subplots(figsize=(6, 6))
            ax.imshow(background, extent=[0, 1, 0, 1], aspect='equal')
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis('off')

            # Plot coherence lines based on t-values
            for i in range(channel_count):
                for j in range(channel_count):
                    if i != j:
                        x1, y1 = channels[i]
                        x2, y2 = channels[j]
                        t_value = t_values[i, j]

                        if not np.isnan(t_value):
                            # Normalize t-value for color and linewidth
                            normalized_color_value = normalize_t_value_for_color(t_value) #NOOOOOO normalization!
                            color = colormap(normalized_color_value)  # Get color from colormap
                            linewidth = normalize_linewidth(t_value)  # Adjust linewidth dynamically

                            ax.plot([x1, x2], [y1, y2], linewidth=linewidth, color=color, alpha=0.6)

            ax.set_title(f'{band_name.capitalize()} Band - {condition} Condition', fontsize=16)
            plt.savefig(f'{band_name}_{condition}_coherence_plot.png', bbox_inches='tight')
            plt.close()

# Load background image
background_img = plt.imread(f'{base_path}\\EEG_head.png')

# Generate plots for all conditions and bands
plot_coherence(data, channel_locations, background_img)
