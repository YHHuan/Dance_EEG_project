import scipy.io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
from matplotlib import cm

# Define EEG channel names
channel_names = [
    'Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
    'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
    'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2'
]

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

# Normalize absolute t-values to a specific range for linewidth
def normalize_linewidth(t_value, min_r=-1, max_r=1, min_width=1, max_width=5):
    abs_t = abs(t_value)
    return min_width + (abs_t - min_r) * (max_width - min_width) / (max_r - min_r)

# Normalize t-values for colormap (0 to 1 range)
def normalize_t_value_for_color(t_value, min_r=-1, max_r=1):
    abs_t = t_value
    norm = (abs_t - min_r) / (max_r - min_r)
    return norm

# Function to load significant pairs from Excel based on p-value threshold
def load_significant_pairs(file_path, p_threshold):
    significant_pairs = pd.read_excel(file_path)
    filtered_pairs = significant_pairs[significant_pairs["p_value"] <= p_threshold]
    pairs_dict = {}
    for _, row in filtered_pairs.iterrows():
        condition = row["Condition"]
        band = row["Band"]
        ch1, ch2 = row["Channel_1"], row["Channel_2"]
        if band not in pairs_dict:
            pairs_dict[band] = {}
        if condition not in pairs_dict[band]:
            pairs_dict[band][condition] = []
        pairs_dict[band][condition].append((ch1, ch2))
    return pairs_dict

# Load the .mat file
mat_file_path = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\coherence_results_corrected_permutation.mat'
mat_data = scipy.io.loadmat(mat_file_path)

# Extract r and p values
r_values = mat_data['r_values_corrected']
p_values = mat_data['p_values_corrected']

# Path to significant pairs file
significant_pairs_file = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\coherence\\Significant_Channel_Pairs.xlsx'
p_threshold = 0.01
channel_filter = load_significant_pairs(significant_pairs_file, p_threshold)

# Function to filter r values based on p-value threshold
def filter_r_values(r_values, p_values, p_threshold):
    return np.where(p_values > p_threshold, 0, r_values)

# Function to plot coherence with EEG head background and color mapping
def plot_coherence(r_values, channels, background, title, filename, band, condition):
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(background, extent=[0, 1, 0, 1], aspect='equal')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    for i in range(32):
        for j in range(32):
            if i != j:
                x1, y1 = channels[i]
                x2, y2 = channels[j]
                r_value = r_values[i, j]
                if not np.isnan(r_value) and r_value != 0:
                    channel_pair = (channel_names[i], channel_names[j])
                    if channel_pair not in channel_filter.get(band, {}).get(condition, []):
                        continue  # Skip drawing if pair not in list

                    norm_value = normalize_t_value_for_color(r_value)
                    color = cm.coolwarm(norm_value)  # Use the 'coolwarm' colormap
                    linewidth = normalize_linewidth(r_value)

                    ax.plot([x1, x2], [y1, y2], color=color, linewidth=linewidth, alpha=0.6)

    ax.set_title(title, fontsize=24)
    plt.tight_layout()
    plt.savefig(filename, bbox_inches='tight')
    plt.close()

# Load the background image
background_img = plt.imread('C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\EEG_head.png')

# Output directory for plots
output_dir = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\plots'
os.makedirs(output_dir, exist_ok=True)

# Collect significant pairs for output to Excel
significant_pairs = []

# Generate plots for alpha and gamma bands, W15-W4 only
evaluations = ['Dance_move_order', 'sense_of_rhythm', 'gazing', 'Timing', 'Spacing']
conditions = ['Photo', 'Video', 'EC']
bands = ['theta', 'alpha', 'beta', 'gamma']

for evaluation in evaluations:
    for band in bands:
        for condition in conditions:
            eval_idx = evaluations.index(evaluation)
            band_idx = ['theta', 'delta', 'alpha', 'beta', 'gamma'].index(band)
            cond_idx = conditions.index(condition)

            r_band_values = filter_r_values(
                r_values[eval_idx, band_idx, :, :, 2, cond_idx],  # Index 2 for W15-W4
                p_values[eval_idx, band_idx, :, :, 2, cond_idx],
                p_threshold
            )

            # Collect significant channel pairs
            for i in range(r_band_values.shape[0]):
                for j in range(r_band_values.shape[1]):
                    if (
                        i != j and
                        r_band_values[i, j] != 0 and
                        not np.isnan(p_values[eval_idx, band_idx, i, j, 2, cond_idx])
                    ):
                        channel_pair = (channel_names[i], channel_names[j])
                        if channel_pair not in channel_filter.get(band, {}).get(condition, []):
                            continue  # Skip if pair not in loaded significant pairs

                        significant_pairs.append({
                            'Condition': condition,
                            'Evaluation': evaluation,
                            'Band': band,
                            'Channel_Pair': f"{channel_names[i]}-{channel_names[j]}",
                            'p_value': p_values[eval_idx, band_idx, i, j, 2, cond_idx],
                            'r_value': r_band_values[i, j]
                        })

            # Plot coherence if significant pairs exist
            title = f"{band.capitalize()} Band Coherence: {evaluation}, W15-W4, {condition}"
            filename = os.path.join(output_dir, f"{band}_{evaluation}_W15-W4_{condition}.png")
            plot_coherence(r_band_values, channel_locations, background_img, title, filename, band, condition)

# Convert significant pairs to DataFrame and save to Excel
significant_pairs_df = pd.DataFrame(significant_pairs)
output_excel_path = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\Coh_dance_correlation_Significant_Channel_Pairs_Output.xlsx'
significant_pairs_df.to_excel(output_excel_path, index=False)

print("Plots generated and saved successfully.")
print("Excel file with only significant channel pairs created successfully.")
